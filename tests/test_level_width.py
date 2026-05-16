from glitch_platformer import SCENE_BEACH, SCENE_CIRCUS, SCENE_PARK, WIDTH, level_pixel_width


def test_level_width_scales_with_timer():
    assert level_pixel_width(SCENE_CIRCUS) > WIDTH * 2
    assert level_pixel_width(SCENE_PARK) == level_pixel_width(SCENE_CIRCUS)
    assert level_pixel_width(SCENE_BEACH) == level_pixel_width(SCENE_CIRCUS)


def test_training_level_uses_extended_width(pygame_init):
    from glitch_platformer import TrainingLevel

    level = TrainingLevel(SCENE_CIRCUS, 5, assets=None)
    assert level.pixel_width >= level_pixel_width(SCENE_CIRCUS)
    assert len(level.solid_tiles) > 50
