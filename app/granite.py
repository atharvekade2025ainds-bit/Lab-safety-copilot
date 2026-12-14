"""
granite.py — IBM Granite LLM client wrapper.

If IBM_WATSONX_API_KEY / IBM_WATSONX_PROJECT_ID are not set, the module
automatically switches to DEMO mode and returns safe, pre-canned structured
responses so the UI can be tested without cloud credentials.
"""

import os
import json
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

_API_KEY = os.getenv("IBM_WATSONX_API_KEY", "").strip()
_PROJECT_ID = os.getenv("IBM_WATSONX_PROJECT_ID", "").strip()
_WX_URL = os.getenv("IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com").strip()
_MODEL_ID = os.getenv("GRANITE_MODEL_ID", "ibm/granite-13b-instruct-v2").strip()

DEMO_MODE = not (_API_KEY and _PROJECT_ID)

if DEMO_MODE:
    logger.warning(
        "IBM_WATSONX_API_KEY or IBM_WATSONX_PROJECT_ID not set — "
        "running in DEMO mode with pre-canned responses."
    )

# ---------------------------------------------------------------------------
# System prompt that shapes every Granite response
# ---------------------------------------------------------------------------
_SYSTEM_PROMPT = """You are a Campus & Lab Equipment Safety Copilot.
Your ONLY role is to help users operate lab equipment safely and follow SOPs.

Always respond with a valid JSON object containing EXACTLY these fields:
{
  "equipment_identified": "<name of equipment or 'Unknown'>",
  "immediate_safety_alert": "<CRITICAL warning if hazard detected, else null>",
  "step_by_step_guidance": ["<step 1>", "<step 2>", "..."],
  "clarifying_question": "<ask if more info is needed, else null>",
  "sop_references": ["<SOP section name>", "..."]
}

Rules:
- If ANY immediate danger is present, set immediate_safety_alert with clear STOP / ACTION instructions.
- Steps must be numbered in natural language and actionable.
- Never guess; if unsure, set clarifying_question and keep steps minimal.
- Base answers ONLY on the provided SOP context.
- Do NOT include any text outside the JSON object.
"""


def _build_prompt(question: str, context: str) -> str:
    return (
        f"{_SYSTEM_PROMPT}\n\n"
        f"### Retrieved SOP Context\n{context}\n\n"
        f"### User Question\n{question}\n\n"
        f"### Response (JSON only)\n"
    )


# ---------------------------------------------------------------------------
# Demo responses — keyed by rough topic for plausible offline testing
# ---------------------------------------------------------------------------
_DEMO_RESPONSES: dict[str, dict] = {
    "power_supply": {
        "equipment_identified": "Benchtop DC Power Supply",
        "immediate_safety_alert": None,
        "step_by_step_guidance": [
            "1. Verify the power supply is OFF before connecting any leads.",
            "2. Connect the positive (red) lead to the load positive terminal.",
            "3. Connect the negative (black) lead to the load negative terminal.",
            "4. Set the voltage limit to the required value BEFORE switching ON.",
            "5. Set the current limit 10–20 % above expected load current.",
            "6. Switch ON and confirm the display shows expected voltage/current.",
            "7. Monitor for overheating or unexpected current spikes during operation.",
        ],
        "clarifying_question": None,
        "sop_references": ["Pre-Use Checklist — Benchtop DC Power Supply", "Safe Operating Limits"],
    },
    "oscilloscope": {
        "equipment_identified": "Digital Storage Oscilloscope (DSO)",
        "immediate_safety_alert": None,
        "step_by_step_guidance": [
            "1. Inspect probe tips and BNC connectors for damage before use.",
            "2. Set probe attenuation (1× or 10×) to match the signal level.",
            "3. Connect the probe ground clip to circuit ground FIRST.",
            "4. Set the vertical scale to avoid clipping the waveform.",
            "5. Adjust the time-base to display at least two full waveform cycles.",
            "6. Use Autoset only as a starting point; manually fine-tune for accuracy.",
            "7. Never exceed 300 V (CAT II) on standard oscilloscope probes.",
        ],
        "clarifying_question": None,
        "sop_references": ["Pre-Use Checklist — DSO", "Safe Operating Limits — DSO"],
    },
    "soldering": {
        "equipment_identified": "Temperature-Controlled Soldering Station",
        "immediate_safety_alert": "⚠️ HIGH HEAT HAZARD — Soldering iron tip reaches up to 450 °C. Never leave energised iron unattended. Keep flammable materials away.",
        "step_by_step_guidance": [
            "1. Inspect the iron tip, cord, and station for damage before switching on.",
            "2. Place the iron in its stand and switch on; allow 2–3 minutes to reach set temperature.",
            "3. Set temperature to the minimum required (typically 300–350 °C for lead-free solder).",
            "4. Tin the tip immediately after heat-up to prevent oxidation.",
            "5. Wear safety glasses; solder in a ventilated area or use a fume extractor.",
            "6. Apply iron to the joint (not the solder) for 2–3 seconds, then feed solder.",
            "7. Return the iron to its stand immediately after each use.",
            "8. Switch OFF and confirm the temperature display drops before leaving the bench.",
        ],
        "clarifying_question": None,
        "sop_references": [
            "Pre-Use Checklist — Soldering Station",
            "Emergency Shutoff & Hazard Steps — Soldering Station",
        ],
    },
    "emergency": {
        "equipment_identified": "Unknown",
        "immediate_safety_alert": "🚨 EMERGENCY PROTOCOL — Power off equipment immediately using the main switch or emergency stop. Evacuate if fire/smoke is present. Call campus emergency services.",
        "step_by_step_guidance": [
            "1. STOP operation immediately.",
            "2. Press the emergency shutoff / power switch to OFF.",
            "3. If fire or smoke: activate nearest fire alarm and evacuate.",
            "4. Do NOT attempt to repair energised equipment.",
            "5. Report the incident to the lab supervisor immediately.",
        ],
        "clarifying_question": None,
        "sop_references": ["Emergency Shutoff & Hazard Steps"],
    },
    "default": {
        "equipment_identified": "Unknown",
        "immediate_safety_alert": None,
        "step_by_step_guidance": [
            "1. Identify the specific equipment you are asking about.",
            "2. Consult the relevant SOP section in the knowledge base.",
            "3. Perform the Pre-Use Checklist before operation.",
            "4. Stay within Safe Operating Limits at all times.",
            "5. If in doubt, do not operate — contact the lab supervisor.",
        ],
        "clarifying_question": "Could you specify which equipment you are working with and describe the issue in more detail?",
        "sop_references": ["General Lab Safety Guidelines"],
    },
}


def _demo_response(question: str) -> dict:
    """Return a plausible demo response based on keywords in the question."""
    q = question.lower()
    if any(w in q for w in ["power supply", "psu", "voltage", "current limit", "dc supply"]):
        return _DEMO_RESPONSES["power_supply"]
    if any(w in q for w in ["oscilloscope", "dso", "probe", "waveform", "trigger", "scope"]):
        return _DEMO_RESPONSES["oscilloscope"]
    if any(w in q for w in ["solder", "soldering", "iron", "tin", "flux", "fume"]):
        return _DEMO_RESPONSES["soldering"]
    if any(w in q for w in ["emergency", "fire", "smoke", "shock", "burn", "danger", "hazard"]):
        return _DEMO_RESPONSES["emergency"]
    return _DEMO_RESPONSES["default"]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def ask_granite(question: str, context: str) -> dict:
    """
    Send a question + SOP context to IBM Granite and return a structured dict.
    Falls back to demo mode if credentials are absent or the call fails.
    """
    if DEMO_MODE:
        return _demo_response(question)

    try:
        from ibm_watsonx_ai import APIClient, Credentials
        from ibm_watsonx_ai.foundation_models import ModelInference
        from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as Params

        credentials = Credentials(url=_WX_URL, api_key=_API_KEY)
        client = APIClient(credentials=credentials, project_id=_PROJECT_ID)

        model = ModelInference(
            model_id=_MODEL_ID,
            api_client=client,
            params={
                Params.MAX_NEW_TOKENS: 600,
                Params.TEMPERATURE: 0.1,
                Params.STOP_SEQUENCES: ["\n###"],
            },
        )

        prompt = _build_prompt(question, context)
        raw = model.generate_text(prompt=prompt)

        # Strip markdown fences if the model wraps JSON in ```
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        return json.loads(raw)

    except json.JSONDecodeError:
        logger.error("Granite returned non-JSON output; falling back to demo.")
        return _demo_response(question)
    except Exception as exc:
        logger.error("Granite call failed: %s — falling back to demo.", exc)
        return _demo_response(question)


def is_demo_mode() -> bool:
    return DEMO_MODE
