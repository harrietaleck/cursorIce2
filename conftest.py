"""Pytest fixtures for Glitch Training Program."""

import os

import pytest

# Headless pygame for CI and local test runs
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")


@pytest.fixture(scope="session")
def pygame_init():
    import pygame

    pygame.init()
    yield
    pygame.quit()


@pytest.fixture
def screen_size():
    from glitch_platformer import HEIGHT, WIDTH

    return WIDTH, HEIGHT


@pytest.fixture
def on_screen_player_rect(screen_size):
    import pygame

    from glitch_platformer import HEIGHT

    _w, _h = screen_size
    return pygame.Rect(80, HEIGHT - 120, 32, 48)


@pytest.fixture
def dropped_player_rect(screen_size):
    import pygame

    from glitch_platformer import HEIGHT

    _w, _h = screen_size
    return pygame.Rect(80, HEIGHT + 40, 32, 48)


@pytest.fixture
def training_player(pygame_init):
    from glitch_platformer import HEIGHT, TrainingPlayer

    return TrainingPlayer(80, HEIGHT - 180)


@pytest.fixture
def training_level(pygame_init):
    from glitch_platformer import TrainingLevel

    return TrainingLevel(0, 5, assets=None)


@pytest.fixture
def drop_callback():
    """Records when the game would exit after a fall."""
    state = {"called": False}

    def _on_drop():
        state["called"] = True

    state["handler"] = _on_drop
    return state


@pytest.fixture
def training_game(pygame_init, drop_callback):
    from glitch_platformer import TrainingGame

    game = TrainingGame(on_player_drop=drop_callback["handler"])
    game.state = game.PLAYING
    game.reset_game()
    return game
