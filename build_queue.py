#!/usr/bin/env python3
"""Rebuild workout-guide index.html — 7-session pairs split with a shiftable queue.
   Back+Biceps / Chest+Triceps / Legs+Shoulders twice each + shoulders/arms/core. Dark theme.
"""
import re, pathlib

SRC = pathlib.Path("/opt/data/workout-guide/index.html")
OUT = SRC
original = SRC.read_text()
style_block = re.search(r"<style>.*?</style>", original, re.S).group(0)
# strip CSS injected by a previous run so rebuilds never stack duplicates
style_block = re.sub(r"\n  /\* ═══ INJECTED:BUILD ═══ \*/.*?(?=</style>)", "\n", style_block, flags=re.S)

EXTRA_CSS = """
  /* ═══ INJECTED:BUILD ═══ */
  /* ═══ DARK PALETTE ═══ */
  :root {
    --bg: #0a0b0e;
    --surface: #14171d;
    --surface-hover: #1b1f27;
    --border: #262b34;
    --border-light: #1d222a;
    --text: #eceff3;
    --text-secondary: #a8b1be;
    --text-tertiary: #8590a0;
    --accent: #4dabf7;
    --accent-hover: #74c0fc;
    --accent-light: rgba(77, 171, 247, 0.14);
    --green: #51cf66;
    --green-light: rgba(81, 207, 102, 0.14);
    --orange: #ff922b;
    --orange-light: rgba(255, 146, 43, 0.14);
    --red: #ff6b6b;
    --red-light: rgba(255, 107, 107, 0.14);
    --teal: #20c997;
    --teal-light: rgba(32, 201, 151, 0.14);
    --pink: #f06595;
    --pink-light: rgba(240, 101, 149, 0.14);
    --yellow: #ffc078;
    --yellow-light: rgba(255, 192, 120, 0.14);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.50);
    --shadow-md: 0 2px 10px rgba(0, 0, 0, 0.55);
    --shadow-lg: 0 8px 28px rgba(0, 0, 0, 0.60);
  }
  body { background-image: radial-gradient(900px 420px at 50% -12%, rgba(77, 171, 247, 0.10), transparent 70%);
         background-repeat: no-repeat; }
  .hero h1 { background: linear-gradient(180deg, #ffffff 0%, #b9c2ce 100%); -webkit-background-clip: text;
             background-clip: text; -webkit-text-fill-color: transparent; }
  .day-number { border: 1px solid var(--border); }
  .exercise-table thead th { background: #0e1116; }
  .day-header { background: linear-gradient(180deg, #171b22, #12151a); }
  .day-card { background: var(--surface); }
  .ex-check.checked::after, .ab-check.checked::after { color: #05230d; }
  .footer { color: var(--text-tertiary); }
  .day-complete-banner { background: rgba(81, 207, 102, 0.12); }
  ::selection { background: rgba(77, 171, 247, 0.28); }

  /* ═══ SPLIT-SPECIFIC ═══ */
  .day-badge.hv { background: var(--red-light); color: var(--red); }
  .day-badge.md { background: var(--accent-light); color: var(--accent); }
  .day-badge.lt { background: var(--green-light); color: var(--green); }
  .day-banner-note { padding: 12px 20px; font-size: 12px; color: var(--text-secondary);
                     background: var(--accent-light); border-top: 1px solid var(--border); }
  .day-banner-note b { color: var(--accent); }
  .split-strip { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 18px 0 2px; }
  .split-cell { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
                padding: 10px 12px; text-align: center; box-shadow: var(--shadow-sm); }
  .split-cell .pair { font-size: 12px; font-weight: 700; color: var(--text); }
  .split-cell .when { font-size: 10px; color: var(--text-tertiary); letter-spacing: .4px; margin-top: 2px; }
  @media (max-width: 480px) { .split-strip { grid-template-columns: 1fr; } }
  .strip-note { font-size: 11px; color: var(--text-tertiary); margin: 12px 0 0; text-align: center; letter-spacing: .2px; }
  .strip-note strong { color: var(--accent); }
  .day-badge { flex-shrink: 0; }
  .day-header-left { min-width: 0; }
  @media (max-width: 480px) {
    .day-header { gap: 10px; }
    .day-header h3 { font-size: 15px; line-height: 1.25; }
    .day-badge { font-size: 9px; padding: 3px 7px; letter-spacing: .5px; }
  }

  /* ═══ SHIFTABLE QUEUE ═══ */
  .queue-bar { display:flex; align-items:center; justify-content:space-between; gap:14px;
               background:var(--surface); border:1px solid var(--border); border-left:2px solid var(--accent);
               border-radius:var(--radius); padding:14px 16px; margin:16px 0 10px; box-shadow:var(--shadow-sm); }
  .q-left { min-width:0; }
  .q-kicker { font-size:9px; letter-spacing:1.4px; text-transform:uppercase; color:var(--accent); font-weight:700; }
  .q-title { font-size:15px; font-weight:700; margin-top:2px; }
  .q-sub { font-size:11px; color:var(--text-tertiary); margin-top:2px; }
  .q-actions { display:flex; gap:8px; flex-shrink:0; }
  .q-btn { border:1px solid var(--border); background:var(--surface-hover); color:var(--text-secondary);
           border-radius:8px; padding:8px 12px; font-size:11px; font-weight:600; cursor:pointer;
           transition:border-color .15s, color .15s; white-space:nowrap; }
  .q-btn:hover { border-color:var(--accent); color:var(--text); }
  .q-btn.primary { background:rgba(81,207,102,.14); border-color:rgba(81,207,102,.40); color:var(--green); }
  .q-btn.ghost { background:transparent; }
  .queue-strip { display:grid; grid-template-columns:repeat(7,1fr); gap:6px; margin:0 0 18px; }
  .q-day { background:var(--surface); border:1px solid var(--border); border-radius:8px; padding:8px 6px; text-align:center; }
  .q-day .d { font-size:9px; color:var(--text-tertiary); text-transform:uppercase; letter-spacing:.6px; }
  .q-day .s { font-size:10px; font-weight:700; margin-top:3px; line-height:1.2; }
  .q-day.rest .s { color:var(--text-tertiary); font-weight:500; }
  .q-day.today { border-color:var(--accent); }
  .q-day.today .d { color:var(--accent); }
  .day-btn { position:relative; }
  .day-btn.due::after { content:''; position:absolute; top:4px; right:4px; width:5px; height:5px;
                        border-radius:50%; background:var(--green); }
  @media (max-width: 700px) { .queue-strip { grid-template-columns:repeat(4,1fr); } }
  @media (max-width: 480px) {
    .queue-bar { flex-direction:column; align-items:stretch; gap:10px; }
    .q-actions { justify-content:space-between; }
    .q-btn { flex:1; text-align:center; }
  }

  @media print {
    :root { --bg: #fff; --surface: #fff; --surface-hover: #fff; --border: #ccc; --border-light: #ddd;
            --text: #000; --text-secondary: #333; --text-tertiary: #666; --accent: #1c7ed6; }
    body { background-image: none; }
    .hero h1 { background: none; -webkit-text-fill-color: #000; color: #000; }
    .day-header, .exercise-table thead th { background: #f4f4f4; }
    .split-strip { display: none; }
  }
"""

# (num, cls, title, weekday, badge, badge_cls, focus, exercises, abs, strap, done)
DAYS = [
 (1, "day-push", "Shoulders, Arms & Core", "Monday", "Volume", "md",
  "The seventh day: no rest, but nothing maximal. Shoulder and arm volume plus core — this is what turns the extra day into results instead of fatigue.",
  [("DB Shoulder Press", 3, "10–12", "90 sec", "Seated, controlled — moderate load only"),
   ("Cable Lateral Raises", 4, "15–20", "60 sec", "Side delt volume is what widens the frame"),
   ("Rear Delt Fly (Machine)", 3, "15", "60 sec", "Pull wide, 1 sec squeeze — posture insurance"),
   ("EZ-Bar Curl", 3, "10–12", "60 sec", "Elbows pinned, full stretch at the bottom"),
   ("Hammer Curls", 3, "12–15", "60 sec", "Brachialis = arm width"),
   ("Wrist Curl (DB)", 2, "15–20", "45 sec", "Forearm flexors — cheap, never skipped")],
  ("🔥 Core Finisher", [("Hanging Leg Raises", "3 × 12"), ("Cable Crunches", "3 × 15"), ("Pallof Press", "2 × 12/side")]),
  "Keep everything 2 reps shy of failure — shoulders already work on Thursday and Sunday.",
  "Day 1 Complete — shoulders, arms and core topped up"),

 (2, "day-pull", "Back + Biceps — A", "Tuesday", "Strength", "hv",
  "First heavy pull of the cycle: rows and pull-ups while you are freshest. Big rows first, arms last.",
  [("Weighted Pull-Ups (Wide Grip)", 4, "6–8", "90 sec", "Lat width — V-taper"),
   ("Barbell Rows", 4, "6–8", "2 min", "Back thickness base, bar to lower ribs"),
   ("Cable Rows (Wide Grip)", 3, "10–12", "90 sec", "Squeeze mid-back, no shrug"),
   ("Straight-Arm Pulldown", 3, "12–15", "60 sec", "Lat isolation finisher"),
   ("Incline DB Curl", 3, "10–12", "60 sec", "Long head stretch — arms behind body"),
   ("EZ-Bar Curl", 3, "8–10", "60 sec", "Elbows pinned, no swing"),
   ("Behind-the-Back Wrist Curl", 3, "15–20", "45 sec", "Forearm flexors")],
  ("🔥 Core Finisher", [("Hanging Leg Raises", "3 × 12"), ("Cable Crunches", "3 × 15")]),
  "⚠️ Straps on pull-ups and rows so the back fails before grip. Forearms last.",
  "Day 2 Complete — Back and biceps loaded"),

 (3, "day-push", "Chest + Triceps — A", "Wednesday", "Strength", "hv",
  "Heavy pressing day. Bench first, triceps after — never the other way round.",
  [("Barbell Bench Press (Wide Grip)", 4, "5–6", "3 min", "Elbows ~75°, deep stretch"),
   ("Incline Barbell Press", 3, "6–8", "2 min", "30–45°, upper chest width"),
   ("Weighted Dips", 2, "6–8", "2 min", "Lean forward — chest + triceps compound"),
   ("Cable Fly (Low to High)", 3, "12–15", "60 sec", "Outer + upper chest squeeze"),
   ("EZ-Bar Skullcrusher", 3, "8–12", "60 sec", "Lower behind the forehead, elbows still"),
   ("Rope Pushdown", 3, "12–15", "60 sec", "Spread at the bottom, squeeze"),
   ("Overhead Triceps Extension", 2, "12–15", "60 sec", "Long head = arm thickness")],
  ("🔥 Core Finisher", [("Ab Wheel Rollout", "3 × 10"), ("Reverse Crunches", "3 × 15")]),
  None, "Day 3 Complete — Chest and triceps smashed"),

 (4, "day-legs", "Legs + Shoulders — A", "Thursday", "Strength", "hv",
  "The long day: squats heavy, then overhead work. Superset laterals with calf raises if you're short on time.",
  [("Barbell Back Squat", 5, "5–6", "3 min", "Main leg mass builder, full depth"),
   ("Romanian Deadlift", 4, "6–8", "2 min", "Hamstring + glute thickness"),
   ("Leg Press (Wide & Low Feet)", 4, "8–10", "90 sec", "Wide stance hits inner quads"),
   ("Lying Leg Curl", 3, "10–12", "60 sec", "Hamstring fullness, slow negative"),
   ("Standing Calf Raises", 4, "15–20", "60 sec", "Heavy, full ROM"),
   ("Overhead Press", 4, "6–8", "2 min", "Standing, ribs down, no leg drive"),
   ("Lateral Raises", 4, "15–20", "60 sec", "Key for broad shoulders")],
  ("🔥 Core Finisher", [("Weighted Crunches", "3 × 15"), ("Dead Bug", "3 × 10")]),
  "Cap this session at 75 min — if it runs long, keep the squats and laterals, drop the leg press.",
  "Day 4 Complete — Legs and shoulders done"),

 (5, "day-pull", "Back + Biceps — B", "Friday", "Hypertrophy", "md",
  "Volume day: lighter loads, more reps, chase the pump. Straps off for the grip work.",
  [("Lat Pulldown (Wide Grip)", 4, "10–12", "90 sec", "Drive elbows down, slight lean back"),
   ("Chest-Supported Row", 4, "10–12", "90 sec", "Chest glued to the pad, no momentum"),
   ("Single Arm DB Row", 3, "10–12/arm", "90 sec", "Full ROM stretch at the bottom"),
   ("Face Pulls", 4, "15–20", "60 sec", "Rear delt + posture insurance"),
   ("Barbell Shrugs", 3, "12–15", "60 sec", "Straight up, 1 sec hold at the top"),
   ("Hammer Curls", 3, "12–15", "60 sec", "Brachialis = arm width"),
   ("Preacher Curl (EZ Bar)", 3, "10–12", "60 sec", "Full stretch, no swing"),
   ("Reverse Wrist Curl (DB)", 2, "15–20", "45 sec", "Extensors — don't skip")],
  ("🔥 Core Finisher", [("Cable Crunches", "3 × 15"), ("Plank", "3 × 45 sec")]),
  "Superset the last two curl movements if the gym is busy.",
  "Day 5 Complete — Back and biceps pumped"),

 (6, "day-push", "Chest + Triceps — B", "Saturday", "Hypertrophy", "md",
  "Second chest hit, four days after the heavy one. Higher reps, stricter form, less load.",
  [("Incline DB Press", 4, "8–10", "90 sec", "Primary chest width builder"),
   ("Machine Chest Press", 3, "10–12", "90 sec", "Constant tension, controlled negative"),
   ("Cable Crossover (High to Low)", 2, "12–15", "60 sec", "Stretches outer chest fibres"),
   ("Pec Deck", 2, "12–15", "60 sec", "2 sec squeeze at peak contraction"),
   ("DB Overhead Extension", 3, "10–12", "60 sec", "Long head, deep stretch"),
   ("Close-Grip Bench Press", 3, "8–10", "90 sec", "Shoulder-width grip, elbows tucked"),
   ("Triceps Pushdown (Bar)", 2, "12–15", "60 sec", "Lock elbows in place")],
  ("🔥 Core Finisher", [("Decline Crunches", "3 × 15"), ("Pallof Press", "3 × 12/side")]),
  None, "Day 6 Complete — Chest and triceps pumped"),

 (7, "day-legs", "Legs + Shoulders — B", "Sunday", "Hypertrophy", "md",
  "Last session of the cycle — volume legs, then shoulders. Finish it and the queue wraps to shoulders, arms & core.",
  [("Hack Squat", 4, "10–12", "2 min", "Best quad mass builder"),
   ("Bulgarian Split Squat", 3, "10–12/leg", "90 sec", "Fixes imbalance, quad sweep"),
   ("Hip Thrusts", 3, "12–15", "60 sec", "Glute size, 1 sec lockout"),
   ("Lying Leg Curl", 4, "12–15", "60 sec", "Hamstring fullness"),
   ("Seated Calf Raises", 5, "15–20", "60 sec", "High volume + full stretch"),
   ("DB Shoulder Press", 4, "10–12", "90 sec", "Shoulder cap size"),
   ("Cable Lateral Raises", 4, "15–20", "60 sec", "Cable = constant tension"),
   ("Cable Rear Delt Fly", 3, "15", "60 sec", "Rear delt roundness — cables crossed")],
  ("🔥 Core Finisher", [("Hanging Knee Raises", "3 × 12"), ("Plank w/ Shoulder Taps", "3 × 20")]),
  "Optional finisher: farmer's walk 3 × 40 sec if grip and forearms are still fresh.",
  "Day 7 Complete — seven for seven! 🔥"),
]


def table(exs):
    rows = "\n".join(
        f'        <tr><td class="check-cell"><div class="ex-check" onclick="toggleCheck(event,this)"></div></td>'
        f'<td>{n}</td><td class="sets-cell">{s}</td><td class="reps-cell">{r}</td>'
        f'<td class="rest-cell">{rest}</td><td class="notes-cell">{note}</td></tr>'
        for n, s, r, rest, note in exs)
    return ('    <table class="exercise-table">\n'
            '      <thead><tr><th></th><th>Exercise</th><th>Sets</th><th>Reps</th><th>Rest</th><th>Notes</th></tr></thead>\n'
            f'      <tbody>\n{rows}\n      </tbody>\n    </table>')


def abs_block(spec):
    if not spec:
        return ""
    title, items = spec
    cells = "\n".join(
        f'      <div class="ab-exercise" onclick="toggleAb(this)"><div class="ab-check"></div>'
        f'<span class="name">{n}</span><span class="detail">{d}</span></div>' for n, d in items)
    return (f'    <div class="ab-finisher"><div class="ab-finisher-title">{title}</div>'
            f'<div class="ab-exercises">\n{cells}\n    </div></div>')


cards = []
for num, cls, title, wd, badge, bcls, focus, exs, abspec, strap, done in DAYS:
    set_total = sum(e[1] for e in exs)
    meta = f"{len(exs)} exercises · {set_total} sets" if exs else "off — walk, mobility, sleep"
    parts = [f'''  <!-- ═══ DAY {num} — {title.upper()} ═══ -->
  <div class="day-card {cls}" data-day="{num}">
    <div class="day-header">
      <div class="day-header-left"><div class="day-number">{num}</div><div class="day-info"><h3>{title}</h3><span class="day-label">{meta}</span></div></div>
      <span class="day-badge {bcls}">{badge}</span>
    </div>
    <div class="day-banner-note">{focus}</div>''']
    if exs:
        parts.append(table(exs))
    parts.append(abs_block(abspec))
    if strap:
        parts.append(f'    <div class="strap-note">{strap}</div>')
    parts.append(f'    <div class="day-complete-banner">✅ {done}!</div>\n  </div>')
    cards.append("\n".join(p for p in parts if p))

GOALS = """
    <table class="goal-table">
      <thead><tr><th>Goal</th><th>How It's Trained</th><th>Frequency</th></tr></thead>
      <tbody>
        <tr><td>Wider Chest</td><td>Press + fly on both chest days (Wed heavy, Sat volume)</td><td>2× / week</td></tr>
        <tr><td>Bigger Arms</td><td>Biceps on both back days, triceps on both chest days</td><td>2× / week each</td></tr>
        <tr><td>Big Legs</td><td>Squat/RDL day (Thu) + hack/BSS volume day (Sun)</td><td>2× / week</td></tr>
        <tr><td>Broad Shoulders</td><td>Press on both leg days + lateral raises on Mon, Thu, Sun</td><td>3× / week</td></tr>
        <tr><td>Abs</td><td>Core finisher on all seven training days</td><td>7× / week</td></tr>
      </tbody>
    </table>"""

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>Workout Plan — Back/Biceps · Chest/Triceps · Legs/Shoulders</title>
{style_block.replace('</style>', EXTRA_CSS + '</style>')}
</head>
<body>

<div class="confetti-container" id="confettiContainer"></div>

<div class="container">

  <div class="hero">
    <div class="hero-icon">🏋️</div>
    <h1>Train Every Day</h1>
    <p class="subtitle">Back+Biceps · Chest+Triceps · Legs+Shoulders <strong>each 2× · 7 sessions · shiftable queue</strong></p>
    <div class="split-strip">
      <div class="split-cell"><div class="pair">Back + Biceps</div><div class="when">A heavy · B volume</div></div>
      <div class="split-cell"><div class="pair">Chest + Triceps</div><div class="when">A heavy · B volume</div></div>
      <div class="split-cell"><div class="pair">Legs + Shoulders</div><div class="when">A heavy · B volume</div></div>
    </div>
    <p class="strip-note">7th session · <strong>shoulders, arms &amp; core</strong> · moderate, never maximal</p>
  </div>

  <div class="day-switcher" id="daySwitcher"></div>

  <div class="queue-bar">
    <div class="q-left">
      <span class="q-kicker" id="qKick">Next session</span>
      <div class="q-title" id="qTitle">—</div>
      <div class="q-sub" id="qSub">—</div>
    </div>
    <div class="q-actions">
      <button class="q-btn primary" id="btnDone" onclick="qDone()">✓ Done — next</button>
      <button class="q-btn" id="btnOff" onclick="qOff()">Take today off</button>
      <button class="q-btn primary" id="btnTrain" onclick="qTrainNow()">Train today</button>
      <button class="q-btn ghost" id="btnUndo" onclick="qUndo()" title="Undo last change">↶</button>
    </div>
  </div>
  <div class="queue-strip" id="queueStrip"></div>

  <div class="progress-section">
    <span class="progress-label">Session Progress</span>
    <div class="progress-bar-track"><div class="progress-bar-fill" id="progressFill"></div></div>
    <span class="progress-pct" id="progressPct">0%</span>
  </div>

{chr(10).join(cards)}

  <div class="extras-toggle">
    <button class="extras-btn" onclick="toggleExtras(this)">📋 Rules, Recovery, Supplements & Nutrition <span class="chevron">▼</span></button>
  </div>
  <div class="extras-content" id="extrasContent">
    <div class="section-title"><span class="icon">📈</span> Progressive Overload</div>
    <div class="rules-grid">
      <div class="rule-card"><span class="rule-icon">⬆️</span><div><h4>Add Weight</h4><p>+2.5–5 kg on compounds every 1–2 weeks, only when the top of the rep range is clean</p></div></div>
      <div class="rule-card"><span class="rule-icon">🎯</span><div><h4>A Days vs B Days</h4><p>A = 5–8 reps, 2–3 min rests, heavy. B = 10–15 reps, 60–90 sec, pump. Don't blur them</p></div></div>
      <div class="rule-card"><span class="rule-icon">📓</span><div><h4>Track Everything</h4><p>Logbook or app — non-negotiable. No numbers, no progression</p></div></div>
      <div class="rule-card"><span class="rule-icon">😴</span><div><h4>Sleep</h4><p>7–9 hours. With no rest day, sleep is the only recovery mechanism left — treat it as part of the program</p></div></div>
    </div>

    <div class="section-title"><span class="icon">⚙️</span> How This Split Works</div>
    <div class="rules-grid">
      <div class="rule-card"><span class="rule-icon">🔁</span><div><h4>2× Per Muscle Group</h4><p>Every pair repeats after 3 days: back Tue/Fri, chest Wed/Sat, legs + shoulders Thu/Sun</p></div></div>
      <div class="rule-card"><span class="rule-icon">🥇</span><div><h4>Big Lift First</h4><p>Compound for the main muscle first, paired smaller muscle after. Arms never precede rows or bench</p></div></div>
      <div class="rule-card"><span class="rule-icon">🪫</span><div><h4>Deload Is Mandatory</h4><p>Seven sessions a week means week 5 deload is not optional: −40% sets, ~70% load. That week is what makes the other four work</p></div></div>
      <div class="rule-card"><span class="rule-icon">📉</span><div><h4>Autoregulate</h4><p>Resting HR +7 bpm, or under 6 h sleep → drop the top set and take 20% off the bar</p></div></div>
      <div class="rule-card"><span class="rule-icon">⏱️</span><div><h4>Cap the Session</h4><p>75 min ceiling — the legs + shoulders days will test this. Superset isolation work instead of adding sets</p></div></div>
      <div class="rule-card"><span class="rule-icon">🔀</span><div><h4>Shift, Don't Skip</h4><p>A day off never deletes a session — it moves the whole queue forward one day. The cycle order and its 3-day spacing survive intact</p></div></div>
    </div>

    <div class="section-title"><span class="icon">💊</span> Supplement Protocol</div>
    <div class="supplement-grid">
      <div class="supp-card supp-morning"><div class="supp-icon">🌅</div><div><h4>Morning</h4><p>Take with breakfast</p><div class="dose">Creatine — ½ scoop (3g)</div></div></div>
      <div class="supp-card supp-workout"><div class="supp-icon">🏋️</div><div><h4>Post-Workout</h4><p>With 400ml milk</p><div class="dose">Mass Gainer — 2 scoops</div></div></div>
      <div class="supp-card supp-bed"><div class="supp-icon">🌙</div><div><h4>Before Bed (Optional)</h4><p>Extra calories for surplus</p><div class="dose">1 scoop Mass Gainer or whole food</div></div></div>
    </div>

    <div class="section-title"><span class="icon">🍽️</span> Nutrition Targets</div>
    <div class="nutrition-grid">
      <div class="nutri-card nutri-cal"><div class="icon">🔥</div><div class="label">Daily Calories</div><div class="value">3,000 – 3,300</div><div class="unit">kcal · keep it flat on a day off too</div></div>
      <div class="nutri-card nutri-pro"><div class="icon">🥩</div><div class="label">Protein</div><div class="value">150 – 165g</div><div class="unit">per day</div></div>
      <div class="nutri-card"><div class="icon">🍗</div><div class="label">Pre-Workout</div><div class="value">Rice + Chicken</div><div class="unit">90 min before</div></div>
      <div class="nutri-card"><div class="icon">🥤</div><div class="label">Post-Workout</div><div class="value">~430–500</div><div class="unit">kcal · 35–40g protein</div></div>
    </div>

    <div class="section-title"><span class="icon">🎯</span> Goal Tracker</div>
{GOALS}
  </div>

  <div class="footer">Generated by Hermes ⚡ · pairs 2× weekly + a 7th shoulder/arm day · no rest day</div>
</div>

<script>
const jsDay = new Date().getDay();
const today = jsDay === 0 ? 7 : jsDay;

const dayNames = ['', 'Shoulders', 'Back A', 'Chest A', 'Legs A', 'Back B', 'Chest B', 'Legs B'];
const switcher = document.getElementById('daySwitcher');
for (let i = 1; i <= 7; i++) {{
  const btn = document.createElement('div');
  btn.className = 'day-btn';
  btn.dataset.day = i;
  btn.innerHTML = `${{i}}<span class="day-name">${{dayNames[i]}}</span>`;
  btn.onclick = () => switchDay(i);
  switcher.appendChild(btn);
}}

let currentDay = today;
function switchDay(day) {{
  currentDay = day;
  document.querySelectorAll('.day-btn').forEach(b => b.classList.toggle('active', parseInt(b.dataset.day) === day));
  document.querySelectorAll('.day-card').forEach(c => c.classList.toggle('visible', parseInt(c.dataset.day) === day));
  updateProgress();
}}
switchDay(today);

function toggleCheck(event, el) {{
  event.stopPropagation();
  el.classList.toggle('checked');
  const row = el.closest('tr');
  row.classList.toggle('row-done', el.classList.contains('checked'));
  updateProgress();
  checkDayComplete(row.closest('.day-card'));
  saveState();
}}

function toggleAb(el) {{
  const check = el.querySelector('.ab-check');
  check.classList.toggle('checked');
  el.classList.toggle('done', check.classList.contains('checked'));
  updateProgress();
  checkDayComplete(el.closest('.day-card'));
  saveState();
}}

function checkDayComplete(dayCard) {{
  const allChecks = dayCard.querySelectorAll('.ex-check, .ab-check');
  if (allChecks.length === 0) return;
  const checked = dayCard.querySelectorAll('.ex-check.checked, .ab-check.checked');
  const banner = dayCard.querySelector('.day-complete-banner');
  const navBtn = document.querySelector(`.day-btn[data-day="${{dayCard.dataset.day}}"]`);
  if (checked.length === allChecks.length) {{
    banner.classList.add('show');
    dayCard.classList.add('completed-day');
    if (navBtn) navBtn.classList.add('completed');
    fireConfetti();
  }} else {{
    banner.classList.remove('show');
    dayCard.classList.remove('completed-day');
    if (navBtn) navBtn.classList.remove('completed');
  }}
}}

function updateProgress() {{
  const card = document.querySelector(`.day-card[data-day="${{currentDay}}"]`);
  if (!card) return;
  const allChecks = card.querySelectorAll('.ex-check, .ab-check');
  const checked = card.querySelectorAll('.ex-check.checked, .ab-check.checked');
  const pct = allChecks.length > 0 ? Math.round((checked.length / allChecks.length) * 100) : 0;
  document.getElementById('progressFill').style.width = pct + '%';
  document.getElementById('progressPct').textContent = pct + '%';
}}

function toggleExtras(btn) {{
  btn.classList.toggle('open');
  document.getElementById('extrasContent').classList.toggle('open');
}}

function fireConfetti() {{
  const container = document.getElementById('confettiContainer');
  const colors = ['#4dabf7', '#51cf66', '#ff922b', '#ff6b6b', '#20c997', '#ffc078'];
  for (let i = 0; i < 30; i++) {{
    const piece = document.createElement('div');
    piece.className = 'confetti-piece';
    piece.style.left = Math.random() * 100 + '%';
    piece.style.top = '-10px';
    piece.style.background = colors[Math.floor(Math.random() * colors.length)];
    piece.style.animationDelay = Math.random() * 0.4 + 's';
    piece.style.animationDuration = (1 + Math.random()) + 's';
    container.appendChild(piece);
    setTimeout(() => piece.remove(), 2000);
  }}
}}

function saveState() {{
  const state = {{}};
  document.querySelectorAll('.day-card').forEach(card => {{
    const day = card.dataset.day;
    state[day] = {{
      exChecks: [...card.querySelectorAll('.ex-check')].map(c => c.classList.contains('checked')),
      abChecks: [...card.querySelectorAll('.ab-check')].map(c => c.classList.contains('checked'))
    }};
  }});
  try {{ localStorage.setItem('workout-daily7-v5', JSON.stringify(state)); }} catch (e) {{}}
}}

function loadState() {{
  try {{
    const state = JSON.parse(localStorage.getItem('workout-daily7-v5'));
    if (!state) return;
    Object.entries(state).forEach(([day, data]) => {{
      const card = document.querySelector(`.day-card[data-day="${{day}}"]`);
      if (!card) return;
      data.exChecks.forEach((checked, i) => {{
        if (checked) {{ const el = card.querySelectorAll('.ex-check')[i]; if (el) {{ el.classList.add('checked'); el.closest('tr').classList.add('row-done'); }} }}
      }});
      data.abChecks.forEach((checked, i) => {{
        if (checked) {{ const el = card.querySelectorAll('.ab-check')[i]; if (el) {{ el.classList.add('checked'); el.closest('.ab-exercise').classList.add('done'); }} }}
      }});
      checkDayComplete(card);
    }});
    updateProgress();
  }} catch(e) {{}}
}}

document.addEventListener('click', () => setTimeout(saveState, 100));
window.addEventListener('pagehide', saveState);
document.addEventListener('visibilitychange', () => {{ if (document.visibilityState === 'hidden') saveState(); }});
loadState();

/* ═══ SHIFTABLE QUEUE — a cursor over the 7-session cycle ═══ */
const QKEY = 'workout-queue-v1';
const pad2 = n => String(n).padStart(2, '0');
const isoOf = d => d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
const parseISO = s => {{ const p = s.split('-').map(Number); return new Date(p[0], p[1] - 1, p[2]); }};
const addDays = (s, n) => {{ const d = parseISO(s); d.setDate(d.getDate() + n); return isoOf(d); }};
const diffDays = (a, b) => Math.round((parseISO(b) - parseISO(a)) / 86400000);
const prettyDate = s => parseISO(s).toLocaleDateString(undefined, {{ weekday: 'short', day: 'numeric', month: 'short' }});
const todayISO = () => isoOf(new Date());

let Q = null;

function defaultQueue() {{
  const wd = new Date().getDay();
  return {{ card: wd === 0 ? 7 : wd, anchor: todayISO(), history: [] }};
}}

function loadQueue() {{
  try {{
    const raw = localStorage.getItem(QKEY);
    Q = raw ? JSON.parse(raw) : null;
  }} catch (e) {{ Q = null; }}
  if (!Q || !Q.card || !Q.anchor) Q = defaultQueue();
  if (!Array.isArray(Q.history)) Q.history = [];
}}

function saveQueue() {{
  try {{ localStorage.setItem(QKEY, JSON.stringify(Q)); }} catch (e) {{}}
}}

function sessionTitles() {{
  const map = {{}};
  document.querySelectorAll('.day-card').forEach(c => {{ map[c.dataset.day] = c.querySelector('h3').textContent; }});
  return map;
}}

function renderQueue() {{
  const t = todayISO();
  const due = t >= Q.anchor;
  const titles = sessionTitles();
  const kick = document.getElementById('qKick');
  const title = document.getElementById('qTitle');
  const sub = document.getElementById('qSub');
  const btnDone = document.getElementById('btnDone');
  const btnOff = document.getElementById('btnOff');
  const btnTrain = document.getElementById('btnTrain');
  const btnUndo = document.getElementById('btnUndo');

  if (due) {{
    kick.textContent = t === Q.anchor ? 'Next session · due today' : 'Overdue';
    title.textContent = titles[Q.card];
    sub.textContent = t === Q.anchor
      ? 'Finish it, or take the day off — the queue shifts and nothing is skipped'
      : 'Was due ' + prettyDate(Q.anchor) + ' — do it now, or push the queue forward';
  }} else {{
    kick.textContent = 'Rest day';
    title.textContent = 'Nothing due today';
    sub.textContent = 'Next: ' + titles[Q.card] + ' · ' + prettyDate(Q.anchor);
  }}

  btnDone.hidden = !due;
  btnOff.hidden = false;
  btnOff.textContent = due ? 'Take today off' : 'Push +1 day';
  btnTrain.hidden = due;
  btnUndo.hidden = Q.history.length === 0;

  const strip = document.getElementById('queueStrip');
  strip.innerHTML = '';
  /* When overdue, anchor the strip on today (the pending session is done today),
     not on the missed date — otherwise the preview would silently skip sessions. */
  const eff = Q.anchor > t ? Q.anchor : t;
  for (let i = 0; i < 7; i++) {{
    const date = addDays(t, i);
    const cell = document.createElement('div');
    cell.className = 'q-day' + (i === 0 ? ' today' : '') + (date < eff ? ' rest' : '');
    const label = i === 0 ? 'Today' : prettyDate(date).replace(',', '');
    const sess = date < eff
      ? 'Rest'
      : dayNames[((Q.card - 1 + diffDays(eff, date)) % 7) + 1];
    cell.innerHTML = '<div class="d">' + label + '</div><div class="s">' + sess + '</div>';
    strip.appendChild(cell);
  }}
}}

function syncView() {{
  document.querySelectorAll('.day-btn').forEach(b => b.classList.toggle('due', parseInt(b.dataset.day) === Q.card));
  switchDay(Q.card);
}}

function clearCardTicks(cardNum) {{
  const cardEl = document.querySelector('.day-card[data-day="' + cardNum + '"]');
  if (!cardEl) return;
  cardEl.querySelectorAll('.ex-check.checked, .ab-check.checked').forEach(function(el) {{ el.classList.remove('checked'); }});
  cardEl.querySelectorAll('.row-done').forEach(function(el) {{ el.classList.remove('row-done'); }});
  cardEl.querySelectorAll('.ab-exercise.done').forEach(function(el) {{ el.classList.remove('done'); }});
  cardEl.querySelectorAll('.day-complete-banner').forEach(function(el) {{ el.classList.remove('show'); }});
  cardEl.classList.remove('completed-day');
  const nav = document.querySelector('.day-btn[data-day="' + cardNum + '"]');
  if (nav) nav.classList.remove('completed');
}}

function qDone() {{
  const t = todayISO();
  const base = t >= Q.anchor ? t : Q.anchor;
  Q.history.push({{ card: Q.card, anchor: Q.anchor }});
  clearCardTicks(Q.card);
  Q.card = Q.card % 7 + 1;
  Q.anchor = addDays(base, 1);
  saveQueue(); renderQueue(); syncView();
}}

function qOff() {{
  const t = todayISO();
  const base = t >= Q.anchor ? t : Q.anchor;
  Q.history.push({{ card: Q.card, anchor: Q.anchor }});
  Q.anchor = addDays(base, 1);
  saveQueue(); renderQueue(); syncView();
}}

function qTrainNow() {{
  const t = todayISO();
  if (Q.anchor <= t) return;
  Q.history.push({{ card: Q.card, anchor: Q.anchor }});
  Q.anchor = t;
  saveQueue(); renderQueue(); syncView();
}}

function qUndo() {{
  const prev = Q.history.pop();
  if (!prev) return;
  Q.card = prev.card;
  Q.anchor = prev.anchor;
  saveQueue(); renderQueue(); syncView();
}}

function initQueue() {{
  loadQueue();
  renderQueue();
  syncView();
}}
initQueue();
</script>

</body>
</html>
"""

OUT.write_text(HTML)

total = sum(sum(e[1] for e in d[7]) for d in DAYS)
print(f"wrote {OUT}  {len(HTML)//1024} KB · lifting days={sum(1 for d in DAYS if d[7])} · sets/week={total}")
for d in DAYS:
    print(f"  {d[3]:9s} {d[2][:32]:34s} {d[4]:12s} ex={len(d[7])} sets={sum(e[1] for e in d[7])}")

# per-muscle weekly set audit
def ds(daynum, names=None):
    return sum(e[1] for e in DAYS[daynum - 1][7] if names is None or e[0] in names)

print("\nper-muscle weekly sets (audit):")
BACK = {"Weighted Pull-Ups (Wide Grip)", "Barbell Rows", "Cable Rows (Wide Grip)", "Straight-Arm Pulldown",
        "Lat Pulldown (Wide Grip)", "Chest-Supported Row", "Single Arm DB Row", "Barbell Shrugs"}
print("  back       ", ds(2, BACK) + ds(5, BACK))
print("  biceps    ", ds(2, {"Incline DB Curl", "EZ-Bar Curl"}) + ds(5, {"Hammer Curls", "Preacher Curl (EZ Bar)"})
                      + ds(1, {"EZ-Bar Curl", "Hammer Curls"}))
print("  chest     ", ds(3, {"Barbell Bench Press (Wide Grip)", "Incline Barbell Press", "Cable Fly (Low to High)", "Weighted Dips"})
                      + ds(6, {"Incline DB Press", "Machine Chest Press", "Cable Crossover (High to Low)", "Pec Deck"}))
print("  triceps   ", ds(3, {"Weighted Dips", "EZ-Bar Skullcrusher", "Rope Pushdown", "Overhead Triceps Extension"})
                      + ds(6, {"DB Overhead Extension", "Close-Grip Bench Press", "Triceps Pushdown (Bar)"}))
print("  quads     ", ds(4, {"Barbell Back Squat", "Leg Press (Wide & Low Feet)"}) + ds(7, {"Hack Squat", "Bulgarian Split Squat"}))
print("  hamstrings", ds(4, {"Romanian Deadlift", "Lying Leg Curl"}) + ds(7, {"Lying Leg Curl"}))
print("  glutes    ", ds(4, {"Romanian Deadlift"}) + ds(7, {"Hip Thrusts", "Bulgarian Split Squat"}))
print("  calves    ", ds(4, {"Standing Calf Raises"}) + ds(7, {"Seated Calf Raises"}))
print("  shoulders ", ds(4, {"Overhead Press", "Lateral Raises"}) + ds(7, {"DB Shoulder Press", "Cable Lateral Raises"})
                      + ds(1, {"DB Shoulder Press", "Cable Lateral Raises"}))
print("  rear delt  ", ds(5, {"Face Pulls"}) + ds(7, {"Cable Rear Delt Fly"}) + ds(1, {"Rear Delt Fly (Machine)"}))
