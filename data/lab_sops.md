## General Lab Safety Guidelines

- Always wear appropriate Personal Protective Equipment (PPE): safety glasses, anti-static wrist strap, and closed-toe shoes.
- Never operate lab equipment without first reading its SOP.
- Keep the workbench clear of food, drinks, and flammable materials.
- Know the location of the fire extinguisher, first-aid kit, and emergency exits before starting work.
- Never work alone on live circuits above 50 V.
- Report any damaged equipment, cables, or connectors to the lab supervisor immediately.
- Label all test setups clearly with your name, date, and circuit voltage.

---

## Benchtop DC Power Supply — Pre-Use Checklist

**Equipment:** Benchtop DC Power Supply (e.g., Keysight E36xx, Rigol DP8xx series)

Before powering on, verify ALL of the following:

1. **Physical inspection:** No cracks, exposed wires, or burn marks on the chassis or cables.
2. **Output terminals:** Confirm binding posts are clean and free of corrosion.
3. **Lead condition:** Test leads/cables are undamaged; insulation is intact; banana plugs are secure.
4. **Polarity labels:** Red = positive (+), Black = negative (−), Green = chassis ground.
5. **Voltage/current knobs:** Turn fully counter-clockwise (minimum) before connecting the load.
6. **Load disconnected:** Ensure nothing is connected to the output terminals before powering on.
7. **Output switch:** Confirm the output is set to OFF on the front panel.
8. **Ventilation:** At least 10 cm clearance on all sides for cooling.
9. **Power inlet:** Verify the correct mains voltage (110 V or 230 V) for your region.

> ✅ Only proceed once all nine points are confirmed.

---

## Benchtop DC Power Supply — Safe Operating Limits

| Parameter | Limit | Notes |
|---|---|---|
| Output Voltage | ≤ rated max (e.g., 30 V) | Never exceed the DUT's rated input voltage |
| Output Current | ≤ rated max (e.g., 3 A) | Set CC limit 10–20 % above expected load current |
| Ambient Temperature | 10 °C – 40 °C | Derate output above 35 °C |
| Relative Humidity | ≤ 80 % (non-condensing) | |
| Continuous Operation | ≤ 8 h without break | Allow 30-min cooldown for heavy loads |

**Current limiting (CC mode):**
- Always set the current limit BEFORE enabling the output.
- Use CC mode as a protective fuse — not as a substitute for proper load calculation.
- If the display shows "CC" unexpectedly, switch output OFF and check the load for a short circuit.

**Overvoltage protection (OVP):**
- Set OVP to rated supply voltage + 5 % for sensitive devices.

---

## Benchtop DC Power Supply — Emergency Shutoff & Hazard Steps

### Signs of hazard
- Acrid burning smell, smoke, or discolouration on terminals/chassis.
- Current reading much higher than expected (possible short circuit).
- Output voltage drifting uncontrollably.
- Electric shock or tingling sensation when touching the chassis.

### Immediate actions
1. **PRESS the OUTPUT OFF button** on the front panel immediately.
2. If smoke or fire: **switch off the mains isolator** for the bench.
3. Do NOT touch live terminals or the DUT until the supply is confirmed OFF.
4. If a person receives electric shock: **do NOT touch them** — switch off mains, then call emergency services.
5. Evacuate the area if fire spreads; use a CO₂ fire extinguisher — never water on electrical equipment.
6. Report the incident to the lab supervisor and complete an incident log.

---

## Benchtop DC Power Supply — Common Issues & Safe Troubleshooting

| Symptom | Likely Cause | Safe Action |
|---|---|---|
| Output voltage lower than set | Load drawing excessive current; CC mode active | Reduce load; check for short; increase CC limit cautiously |
| "OVP" error on display | Overvoltage protection tripped | Turn output OFF, reduce set voltage, check DUT rating, reset OVP |
| Fan not spinning at startup | Fan fault or clogged vents | Switch OFF, clean vents; if fan still fails, do not operate — tag for repair |
| Output stuck at 0 V with no load | Output disabled in software or key-lock engaged | Check LOCK button; verify remote-sense wiring |
| Intermittent output | Loose binding post or lead | Switch OFF output; re-seat connectors; replace damaged leads |
| Chassis feels warm | Insufficient clearance or high ambient temp | Increase ventilation space; reduce duty cycle |

> ⚠️ Never open the PSU enclosure. Internal capacitors retain lethal charge even when unplugged.

---

## Digital Storage Oscilloscope (DSO) — Pre-Use Checklist

**Equipment:** Digital Storage Oscilloscope (e.g., Rigol DS1054Z, Siglent SDS1104X)

Before use, verify ALL of the following:

1. **Probe inspection:** Probe body, BNC connector, hook tip, and ground clip lead are undamaged.
2. **Probe calibration:** Use the built-in CAL output (typically 1 kHz, 3 V square wave) to compensate the probe.
3. **Attenuation setting:** Set the probe attenuation switch (1×/10×) AND the channel input impedance to match.
4. **Grounding:** Ground clip is connected to circuit ground BEFORE the probe tip touches any node.
5. **Input coupling:** Select AC or DC coupling based on signal type.
6. **Vertical scale:** Set so the expected signal amplitude fits within the display (avoid clipping).
7. **Bandwidth limit:** Enable 20 MHz bandwidth limit to reduce noise on low-frequency signals.
8. **Screen:** No dead pixels or display artefacts that may mask waveform features.
9. **Mains earth:** Oscilloscope chassis must be connected to a protective earth (3-pin mains).

> ✅ Only proceed once all nine points are confirmed.

---

## Digital Storage Oscilloscope (DSO) — Safe Operating Limits

| Parameter | Limit | Notes |
|---|---|---|
| Max input voltage (1× probe) | 300 V peak (CAT II) | Use high-voltage probes for mains measurements |
| Max input voltage (10× probe) | 300 V peak (CAT II) | |
| Input impedance | 1 MΩ ∥ 20 pF (typical) | Use 50 Ω mode ONLY for RF signals ≤ 5 V |
| Ambient Temperature | 0 °C – 50 °C | |
| Max common-mode voltage | 300 V rms (CAT II) | Differential probes required for floating measurements |

**Measuring mains or high-voltage circuits:**
- Always use isolated differential probes rated for the voltage category.
- Never use a standard probe with ground clip on floating circuit nodes — ground loop currents can damage the oscilloscope and create a shock hazard.

---

## Digital Storage Oscilloscope (DSO) — Emergency Shutoff & Hazard Steps

### Signs of hazard
- Sparks, smoke, or burning smell from the oscilloscope or probe.
- Display goes blank unexpectedly during operation.
- Probe or BNC connector feels hot.
- Electric shock on probe handle or oscilloscope chassis.

### Immediate actions
1. **Switch the oscilloscope OFF** using the front-panel power button.
2. **Disconnect the probe from the circuit** by removing the BNC connector from the channel input — do NOT touch the probe tip if it was connected to a live circuit.
3. If shock received: switch off bench mains, call emergency services.
4. Do NOT reconnect until the oscilloscope has been tested by a qualified technician.
5. Report the incident to the lab supervisor.

---

## Digital Storage Oscilloscope (DSO) — Common Issues & Safe Troubleshooting

| Symptom | Likely Cause | Safe Action |
|---|---|---|
| Flat line / no waveform | Probe not connected; wrong channel selected | Re-seat probe BNC; press CH button for active channel |
| Waveform clipping (top/bottom cut off) | Vertical scale too small | Increase V/div; check probe attenuation matches channel setting |
| Noisy waveform | Ground loop or uncompensated probe | Connect probe ground at circuit ground; run probe compensation |
| Trigger not stable | Wrong trigger level or source | Set trigger level to ~50 % of waveform amplitude; use Autoset as a starting point |
| Measured frequency wrong by 10× | Probe attenuation mismatch | Set channel probe attenuation to 10× to match 10× probe |
| Screen freezes | Firmware issue | Power cycle; if persistent, update firmware from vendor site |

---

## Temperature-Controlled Soldering Station — Pre-Use Checklist

**Equipment:** Temperature-Controlled Soldering Station (e.g., Hakko FX-888D, Weller WE1010)

Before powering on, verify ALL of the following:

1. **Tip condition:** Soldering tip is properly seated, not cracked, and free of excessive oxidation.
2. **Tip type:** Correct tip profile selected for the task (chisel for drag soldering, conical for precision).
3. **Power cord:** Cord is undamaged; no exposed conductors; plug is secure.
4. **Station body:** No cracks, loose components, or burn marks on the station.
5. **Iron holder/stand:** Stand is in position and stable; sponge is damp or brass wool cleaner is in place.
6. **Workbench clearance:** At least 30 cm radius free of flammable materials (paper, foam, plastic).
7. **Ventilation:** Fume extractor in position or windows open; do not solder without airflow.
8. **ESD precautions:** Anti-static wrist strap connected if soldering ESD-sensitive components.
9. **Solder and flux:** Use only designated solder (leaded or lead-free as specified); flux is lab-approved type.

> ✅ Only proceed once all nine points are confirmed.
> ⚠️ Soldering iron tips reach up to 450 °C — treat the tip as always hot when station is energised.

---

## Temperature-Controlled Soldering Station — Safe Operating Limits

| Parameter | Limit | Notes |
|---|---|---|
| Tip temperature | 250 °C – 450 °C | Standard lead-free: 330–370 °C; leaded: 300–350 °C |
| Maximum continuous use | 4 h | Allow tip to cool and re-tin after extended sessions |
| Minimum set temperature | 250 °C | Below 250 °C solder may not wet properly; risk of cold joints |
| Ambient Temperature | 15 °C – 35 °C | |
| Solder wire diameter | 0.3 mm – 1.6 mm | Use finer wire for SMD; thicker for through-hole |

**Tip temperature selection guidance:**
- Start at the minimum effective temperature to extend tip life.
- Increase temperature only if solder does not flow within 3 seconds of contact.
- Never set temperature above 400 °C without specific need — excessive heat oxidises the tip and damages PCB pads.

---

## Temperature-Controlled Soldering Station — Emergency Shutoff & Hazard Steps

### Signs of hazard
- Smoke or flames from workpiece or soldering station.
- Fumes causing dizziness, eye irritation, or respiratory discomfort.
- Sparks during soldering (possible solder splatter).
- Accidental contact of hot tip with skin, clothing, or flammable material.

### Immediate actions
1. **SWITCH THE STATION OFF** using the front power switch immediately.
2. **Place the iron in its stand** — never set it down on the bench freehand.
3. For burns to skin: immediately run cool (not cold) water over the burn for at least 10 minutes; seek first aid.
4. If clothing ignites: STOP, DROP, and ROLL; use the fire blanket if available.
5. If a fire starts on the bench: use a CO₂ or dry-powder extinguisher; evacuate if fire grows beyond initial stage.
6. For fume exposure: move to fresh air immediately; seek medical attention if symptoms persist.
7. Report all incidents, including near-misses, to the lab supervisor.

---

## Temperature-Controlled Soldering Station — Common Issues & Safe Troubleshooting

| Symptom | Likely Cause | Safe Action |
|---|---|---|
| Solder not flowing / cold joint | Temperature too low; oxidised tip | Increase temp by 10 °C increments; clean and re-tin the tip |
| Tip oxidising rapidly | Temperature too high; long idle time | Reduce temperature; use sleep/auto-off feature; tin tip before storing |
| Solder bridges between pads | Excessive solder; wrong tip size | Use solder wick or desoldering pump; switch to smaller tip |
| PCB pad lifting | Too much heat dwell time | Reduce dwell to < 3 s per joint; use appropriate flux |
| Intermittent temperature (display fluctuating) | Worn heating element or thermocouple | Switch off; tag for repair; do not continue use |
| Station not reaching set temperature | Poor thermal contact between tip and heater | Re-seat tip firmly; replace tip if worn |
| Strong acrid fumes | Flux burning or wrong flux type | Verify flux type; increase ventilation; use a fume extractor |

> ⚠️ Never attempt to disassemble or repair the soldering station yourself. Return it to the lab technician.
> ⚠️ Always store the iron in its holder, never resting on the bench, even during brief pauses.
