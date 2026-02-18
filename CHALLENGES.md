# Challenges Faced in the Game

A short list of development and design challenges encountered while building the Glitch Training Program.

---

## 1. Level Balance & Pacing
- **Challenge**: Making Level 2 feel long enough and Level 3 not “cut off” too quickly, while keeping difficulty fair.
- **Approach**: Added more obstacles and platforms at the **end** of Level 2 (puddles, platforms, balloons). For Level 3, replaced hard-to-reach elevated blue platforms with **red lasers** (lower damage, destroy on touch) so the level is more about navigation than impossible jumps.

---

## 2. Laser Damage & Behaviour
- **Challenge**: Lasers initially felt too punishing (higher damage and permanent).
- **Approach**: Set laser **damage to 3** and made each laser **destroy on player contact**, so one mistake is less harsh and the level gets slightly easier as you progress.

---

## 3. Transition Screen Being Skipped
- **Challenge**: The “Now entering Level 2” (and Level 3) screen was easy to miss because any key immediately continued.
- **Approach**: Added a **~2 second delay** before accepting any key on transition screens, with on-screen text like “Please wait... 2s” so the message is visible before continuing.

---

## 4. Player Visibility (Level 1)
- **Challenge**: Player was a simple rectangle and hard to see among circus obstacles.
- **Approach**: Replaced with a **humanoid character** and a clear **red/yellow/white circus clown hat** so the player stands out.

---

## 5. Elevated Platforms on Beach (Level 3)
- **Challenge**: Blue elevated platforms were too high to jump onto and made the level feel unfair.
- **Approach**: Removed those platforms and introduced **thin red laser bars** at varied heights that **damage and then disappear** on touch, so the level focuses on dodging and timing instead of unreachable jumps.

---

## 6. Differentiating Birds and Squirrels (Level 2)
- **Challenge**: Birds and squirrels looked too similar (same colour/shape).
- **Approach**: **Birds**: light blue/grey ellipse with inner ellipse. **Squirrels**: brown rounded rectangle with darker inner shape. Behaviour was already different (birds fly in waves; squirrels wander).

---

## 7. Balloon Usefulness
- **Challenge**: Balloons were hard to reach and didn’t feel rewarding.
- **Approach**: Balloons **bob up and down** so they’re reachable, and collecting one grants **3 seconds of upward float** to help avoid hazards.

---

## 8. Narrator Text Disappearing Too Fast
- **Challenge**: Tips and story text vanished before players could read them.
- **Approach**: Increased default **message duration** (e.g. to ~8 seconds) for narrator and other on-screen messages.

---

## 9. Game Over / Win Screens Feeling Bare
- **Challenge**: End screens were plain and didn’t show what the player achieved.
- **Approach**: Added **statistics** (level reached, rewards, HP) and **decorative UI** (themed borders, colours, short sarcastic lines) for both Game Over and Win screens.

---

## 10. Single Script and Two Games
- **Challenge**: The file contains both the original “Reality.EXE” glitch game and the Training Game; keeping structure clear and avoiding regressions.
- **Approach**: Training game is the default entry point; the original game is still in the same file but not run by default. Comments and doc files (e.g. REQUIREMENTS_CHANGES.md) describe what each part does.
