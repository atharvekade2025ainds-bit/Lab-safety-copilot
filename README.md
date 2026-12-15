# Lab Safety Copilot

An interactive laboratory equipment safety and SOP assistant built with **FastAPI** and **IBM Granite (`watsonx.ai`)**, featuring a deep slate/indigo enterprise console, persistent quick-action prompts, multi-mode login (Email, Phone, and Guest), and live CRUD management for lab SOPs.

## Key Features
- **IBM Granite (`watsonx.ai`) Integration:** Delivers structured safety guidance, pre-use checks, emergency steps, and troubleshooting grounded in lab SOPs, with an automatic `DEMO` mode fallback when credentials are not configured.
- **Persistent Quick-Action Bar:** Keeps common lab scenarios (**Power Supply Setup**, **Oscilloscope Probing**, **Soldering Station Use**, **Soldering Emergency**) pinned right above the chat input box.
- **SOP Knowledge Base with Live CRUD:** Browse, search, add, edit, and delete lab rules and instrument SOPs directly from the sidebar, backed by `data/lab_sops.md` with immediate in-memory retrieval updates.
- **Multi-Mode Access & Personalized Hero Banner:** Supports signing in via **Email**, **Phone Number**, or **Continue as Guest**, paired with a unified hero welcome banner and session persistence.

## Live Demo

**[Launch Lab Safety Copilot on Vercel](https://labsafetycopilot.vercel.app/)**

> *Hosted on Vercel with FastAPI + IBM Granite (`watsonx.ai`). Supports Email, Phone, and Guest access modes.*
## Project Structure
```text
Lab-safety-copilot/
├── .env.example          # Environment variable template
├── .gitignore            # Excludes .env, virtualenvs, cache, and temp files
├── requirements.txt      # Python dependencies
├── main.py               # FastAPI application entrypoint
├── app/
│   ├── __init__.py
│   ├── granite.py        # IBM watsonx.ai Granite client + demo fallback
│   ├── rag.py            # Retrieval logic + SOP CRUD (create/update/delete)
│   └── routes.py         # API endpoints (/api/health, /api/sops, chat, etc.)
├── data/
│   └── lab_sops.md       # Markdown SOP knowledge base
└── frontend/
    └── index.html        # Enterprise UI, login gate, hero banner, and SOP modal
## Setup & Run Locally

```bash
git clone https://github.com/atharvekade2025ainds-bit/Lab-safety-copilot.git
cd Lab-safety-copilot
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
# Windows PowerShell:
copy .env.example .env
# macOS / Linux:
cp .env.example .env
uvicorn main:app --reload
```
## Short Project Walkthrough (2–3 Minutes)

1. **Login & Welcome Hero (0:00 – 0:30):**
   Open http://127.0.0.1:8000 to show the login screen supporting **Email**, **Phone Number**, and **Continue as Guest**. Enter the workspace and highlight the unified dark-slate hero welcome card and live **IBM Granite** status indicator.
2. **Live Safety Query & Persistent Actions (0:30 – 1:15):**
   Click a quick-action pill such as **Power Supply Setup** or **Soldering Emergency**, showing that the action bar stays pinned above the input box while Granite returns structured steps and SOP citations.
3. **SOP Knowledge Base & CRUD Persistence (1:15 – 2:00):**
   Use the right-hand **SOP Knowledge Base** sidebar to search and open an SOP with formatted Markdown rendering, then add, edit, or delete a rule/instrument to demonstrate instant updates to `data/lab_sops.md` and retrieval context.
4. **Architecture & Safe Config (2:00 – 2:30):**
   Wrap up with the clean `FastAPI` + `watsonx.ai` backend split and note that `.env` stays local while `.env.example` is tracked in GitHub.

 ## Security Note
Never commit `.env` or real API keys to version control. Use `.env.example` for configuration templates and manage production secrets through Vercel Environment Variables.
