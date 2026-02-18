# Requirements & Change Log

This file records **what was changed** over the entire development progress of the Glitch Training Program.

---

## Main Script
- **File**: `glitch_platformer.py`
- **Purpose**: Single main script containing the full game (original “Reality.EXE” glitch game + Training Game with three levels).
- **Entry point**: Training game runs when executing `python glitch_platformer.py` (bottom: `if __name__ == "__main__": TrainingGame().run()`).

---

## Summary of Changes (Progress)

### Core & Controls
- Added **Pause** (P or Escape) and **Quit** (Q) keys.
- **Narrator message duration** increased (e.g. to ~8 seconds) so players have time to read.
- **Per-level timers**: Level 1 = 60s, Level 2 = 60s, Level 3 = 120s.

### Level 1 (Circus)
- More **obstacles at the end** of the terrain (platforms, second rolling ball, jump pad, second trapeze).
- **Orange bouncy balls** added (many, low damage, actively bouncing).
- **More trapezes** (multiple across the level).
- **More jump pads** (spread across the level).
- **Moving step platforms** (up/down).
- **Snowflakes** (decorative).
- **Player character**: Humanoid with red/yellow/white **circus clown hat** for visibility.

### Level 2 (Park)
- **Birds** fly with up/down motion (sine wave).
- **Squirrels** move more randomly (direction/speed changes).
- **Balloons** move up/down and grant **3-second flight** on collect.
- **More puddles** (including toward end of level).
- **More platforms at the end** and **more balloons** (including end section).
- **Clouds, rain, thunder** (decorative).
- Timer set to **1 minute**.

### Level 3 (Beach)
- **Elevated blue platforms** removed; replaced by **red thin laser bars**.
- **Lasers**: damage **3**, **destroyed on player contact**, many placed across the level.
- **Beach balls** (big, rolling, explode on contact or fuse, drain timer).
- **Burrow crabs** (emerge from underground, many, low damage).
- **Sun, clouds, wind** (decorative).

### UI & Screens
- **Title screen** redesigned: colourful, joker-style stripes and intro line: *“Do you have what it takes? Let’s find out.”*
- **Transition screens** (Level 1→2 and Level 2→3): decorative, sarcastic text, **~2 second delay** before any key continues (“Now entering Level 2 / Level 3”).
- **Game Over screen**: shows **statistics** (level reached, rewards collected, HP at end), decorative UI.
- **Win screen**: shows **statistics** (total rewards, final HP, 3/3 levels), decorative UI.

### Differentiation & Balance
- **Birds** vs **squirrels** visually differentiated (birds: blue/grey ellipse; squirrels: brown rect).
- **Laser damage** reduced to 3 and lasers removed on touch for better balance.

---

## Dependencies (Libraries / Plug-ins)
See **requirements.txt** and **README.md**. The only external dependency is **Pygame**; the rest use the Python standard library (`sys`, `random`, `math`).
