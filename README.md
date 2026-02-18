# Glitch Training Program

A 2D platformer where you survive three timed levels: **Glitch Circus**, **Abandoned Park**, and **Chaotic Beach**. Dodge hazards, collect rewards, and keep your HP up until time runs out.

---

## Main Script
- **File**: `glitch_platformer.py`
- **Run**: `python glitch_platformer.py`  
  (Requires Python 3 and Pygame.)

---

## Requirements (Dependencies)
- **Python** 3.7+
- **Pygame** (see [requirements.txt](requirements.txt))

Install:
```bash
pip install -r requirements.txt
```

No other external libraries or plug-ins are required; the game uses only `pygame`, `sys`, `random`, and `math`.

---

## Quick Start
1. Install dependencies: `pip install -r requirements.txt`
2. Run: `python glitch_platformer.py`
3. Press any key on the title screen to start.
4. Survive Level 1 (1 min), then Level 2 (1 min), then Level 3 (2 min) with HP ≥ 5 to win.

---

## Controls (Summary)
| Action   | Keys           |
|----------|----------------|
| Move     | A/D or Arrows  |
| Jump     | W or Up        |
| Crawl    | Hold Space     |
| Dash     | R              |
| Dodge    | S              |
| Tips     | E              |
| Pause    | P or Escape    |
| Quit     | Q              |

---

## Levels
- **Level 1 – Glitch Circus**: Balls, trapezes, juggling pins, cannonballs, jump pads, moving platforms, snow.
- **Level 2 – Abandoned Park**: Birds, squirrels, puddles, balloons (give 3s flight), rain/thunder.
- **Level 3 – Chaotic Beach**: Lasers (3 damage, destroyed on touch), quicksand, crabs, burrow crabs, beach balls, coconuts, sun/wind.

---

## Documentation
- [**GAME_RULES.md**](GAME_RULES.md) – Full game rules (win/lose, controls, level behaviour).
- [**REQUIREMENTS_CHANGES.md**](REQUIREMENTS_CHANGES.md) – Changelog and summary of what was changed.
- [**requirements.txt**](requirements.txt) – Python dependencies (Pygame).
- [**DEVELOPMENT_PLAN.md**](DEVELOPMENT_PLAN.md) – Development phases and checklist.
- [**CHALLENGES.md**](CHALLENGES.md) – Challenges faced during development.
- [**CHECKLIST.md**](CHECKLIST.md) – Project deliverable checklist (links to all of the above).

---

## Licence
Use and modify as needed for your project.
