# Game Rules – Glitch Training Program

## Overview
**Glitch Training Program** is a 2D platformer where you survive three timed levels (Circus, Park, Beach). You must keep your HP above the critical threshold and survive until the timer runs out for each level.

---

## Win Condition
- **Complete all three levels** within their time limits while keeping **HP ≥ 5**.
- Level 1 (Circus): survive **1 minute**.
- Level 2 (Abandoned Park): survive **1 minute**.
- Level 3 (Chaotic Beach): survive **2 minutes**.
- After each level, a transition screen appears; press any key (after the short delay) to continue to the next level.

---

## Lose Conditions
- **HP drops below 5** at any time → Game Over.
- **Timer reaches 0 with HP &lt; 5** → Game Over.

---

## Controls
| Action        | Key(s)                    |
|---------------|---------------------------|
| Move left     | A or Left Arrow           |
| Move right    | D or Right Arrow          |
| Jump          | W or Up Arrow             |
| Crawl         | Hold Space                |
| Dash          | R                         |
| Dodge         | S                         |
| Talk / Tips   | E                         |
| Pause         | P or Escape               |
| Quit          | Q                         |

---

## Level Rules

### Level 1 – Glitch Circus
- Avoid: **rolling balls**, **bouncy (orange) balls**, **trapezes**, **juggling pins**, **cannonballs**.
- Use **jump pads** (green) for a higher jump.
- **Trapezes** can be avoided by **crawling** (Space) or **dodging** (S).
- **Snowflakes** are decorative only.

### Level 2 – Abandoned Park
- Avoid: **birds** (fly in waves), **squirrels** (run and wander), **puddles** (slow you down).
- Collect **balloons** for score and a **3-second float** to avoid obstacles.
- **Rain and thunder** are decorative.

### Level 3 – Chaotic Beach
- Avoid: **lasers** (red bars, 3 damage, **destroyed on touch**), **quicksand** (slows), **crabs**, **burrow crabs**, **beach balls** (explode and drain timer), **coconuts** (fall from above).
- **Wind and sun** are decorative.

---

## General Rules
- **Damage**: Touching hazards reduces HP. **Invincibility frames** briefly apply after being hit.
- **Balloons** (Level 2): Collect for points; grant **3 seconds of upward float** to avoid hazards.
- **Narrator**: Press **E** for tips and occasional healing (every 2nd request when HP &lt; max).
- **Pause**: Game pauses with **P** or **Escape**; no input is processed until resumed or quit with **Q**.

---

## Transition Screens
- After **Level 1** and **Level 2**, a **transition screen** appears (“Now entering Level 2 / Level 3”).
- A **~2 second delay** is required before you can press any key to continue (so the screen is not skipped by accident).

---

## Game Over / Win Screen
- **Game Over**: Shows level reached, rewards collected, and HP at end. **Enter** to try again, **Q** to quit.
- **Win**: Shows total rewards, final HP, and levels completed. **Enter** to return to title, **Q** to quit.
