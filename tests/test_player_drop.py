"""Tests for player fall / drop exit behaviour."""

import pygame

from glitch_platformer import HEIGHT, TrainingGame, player_has_dropped


def test_player_on_screen_not_dropped(on_screen_player_rect):
    assert player_has_dropped(on_screen_player_rect) is False


def test_player_below_screen_is_dropped(dropped_player_rect):
    assert player_has_dropped(dropped_player_rect) is True


def test_drop_at_exact_bottom_edge():
    rect = pygame.Rect(0, HEIGHT, 32, 48)
    assert player_has_dropped(rect) is False


def test_drop_one_pixel_below_screen():
    rect = pygame.Rect(0, HEIGHT + 1, 32, 48)
    assert player_has_dropped(rect) is True


def test_quit_on_drop_calls_handler(training_game, drop_callback):
    training_game.player.rect.y = HEIGHT + 100
    training_game.quit_on_player_drop()
    assert drop_callback["called"] is True


class _FakeKeys:
    def __getitem__(self, _key):
        return False


def test_update_playing_respawns_on_fall(training_game, drop_callback):
    training_game.player.rect.top = HEIGHT + 50
    training_game.player.vel.y = 800
    training_game.update_playing(1 / 60, _FakeKeys(), False, False)
    assert drop_callback["called"] is True
    assert training_game.state == training_game.PLAYING


def test_update_playing_keeps_running_after_fall_without_callback(pygame_init):
    from glitch_platformer import TrainingGame

    game = TrainingGame()
    game.state = game.PLAYING
    game.player.rect.top = HEIGHT + 80
    game.update_playing(1 / 60, _FakeKeys(), False, False)
    assert game.state == game.PLAYING
    assert game.player.rect.top < HEIGHT


class _JumpKeys:
    def __getitem__(self, key):
        import pygame

        return key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP)


class _FastDropKeys:
    def __getitem__(self, key):
        import pygame

        return key == pygame.K_DOWN


def test_try_jump_launches_upward(training_player):
    training_player.vel.y = 0
    training_player.on_ground = True
    training_player.try_jump(_JumpKeys())
    assert training_player.vel.y < 0
    assert training_player.on_ground is False


def test_try_fast_drop_increases_downward_velocity(training_player):
    training_player.vel.y = 0
    training_player.try_fast_drop(_FastDropKeys())
    assert training_player.vel.y >= 520


def test_drop_respawns_without_stopping_game(pygame_init):
    from glitch_platformer import TrainingGame

    game = TrainingGame()
    game.state = game.PLAYING
    game.player.rect.top = HEIGHT + 100
    game.handle_player_fall()
    assert game.state == game.PLAYING
    assert game.player.rect.top < HEIGHT


def test_training_game_accepts_drop_callback(pygame_init):
    called = []

    def on_drop():
        called.append(True)

    game = TrainingGame(on_player_drop=on_drop)
    game.quit_on_player_drop()
    assert called == [True]
