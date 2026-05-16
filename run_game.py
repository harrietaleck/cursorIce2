#!/usr/bin/env python3
"""Launch Glitch Training Program (Pygame) with checks and clear errors."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    print("Glitch Training Program — launcher")
    print("=" * 40)

    try:
        import pygame
    except ImportError:
        print("\nERROR: Pygame is not installed.")
        print("Fix:  pip install -r requirements.txt")
        sys.exit(1)

    assets_dir = ROOT / "assets"
    if not (assets_dir / "bg_circus.png").exists():
        print("Generating image assets (first run)...")
        pygame.init()
        pygame.display.set_mode((960, 540))
        from game_assets import generate_all_assets

        generate_all_assets()
        print("Assets created in assets/")

    try:
        from glitch_platformer import TrainingGame
    except Exception as exc:
        print(f"\nERROR loading game: {exc}")
        sys.exit(1)

    print("\nOpening game window...")
    print("  • Click the game window so it has focus")
    print("  • Press any key on the title screen to start")
    print("  • Space = jump   A/D = move   Q = quit\n")

    try:
        TrainingGame().run()
    except pygame.error as exc:
        print(f"\nPygame error: {exc}")
        print("Try updating drivers or run: pip install --upgrade pygame")
        sys.exit(1)


if __name__ == "__main__":
    main()
