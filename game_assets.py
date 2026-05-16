"""Procedural 2D sprites and backgrounds for Glitch Training Program."""

from pathlib import Path
import math
import pygame

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
BG_W, BG_H = 1920, 540
TILE = 48


def _gradient(surf, top, bottom):
    w, h = surf.get_size()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        pygame.draw.line(surf, c, (0, y), (w, y))


def _save(surf, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(surf, str(path))


def _make_bg_circus():
    s = pygame.Surface((BG_W, BG_H))
    _gradient(s, (35, 10, 55), (90, 25, 110))
    for i in range(0, BG_W, 120):
        pygame.draw.polygon(
            s,
            (120, 30, 50),
            [(i, BG_H), (i + 60, BG_H - 200), (i + 120, BG_H)],
        )
    for i in range(0, BG_W, 80):
        pygame.draw.rect(s, (200, 50, 70), (i, BG_H - 90, 40, 90))
        pygame.draw.rect(s, (255, 210, 60), (i + 5, BG_H - 85, 30, 8))
    for i in range(40):
        x = (i * 173) % BG_W
        y = 40 + (i * 97) % 180
        pygame.draw.circle(s, (255, 255, 200), (x, y), 2)
    pygame.draw.rect(s, (50, 20, 70), (0, BG_H - 48, BG_W, 48))
    pygame.draw.rect(s, (80, 35, 100), (0, BG_H - 48, BG_W, 12))
    return s


def _make_bg_park():
    s = pygame.Surface((BG_W, BG_H))
    _gradient(s, (120, 190, 235), (180, 220, 250))
    for i in range(0, BG_W, 200):
        pygame.draw.ellipse(s, (40, 110, 55), (i - 30, BG_H - 160, 180, 120))
        pygame.draw.rect(s, (55, 90, 45), (i + 70, BG_H - 200, 22, 90))
        pygame.draw.circle(s, (70, 140, 60), (i + 81, BG_H - 210), 38)
    pygame.draw.rect(s, (55, 130, 50), (0, BG_H - 52, BG_W, 52))
    pygame.draw.rect(s, (75, 160, 65), (0, BG_H - 52, BG_W, 14))
    for i in range(12):
        cx = (i * 167) % BG_W
        pygame.draw.ellipse(s, (200, 210, 220), (cx, 50 + i * 7, 90, 40))
    return s


def _make_bg_beach():
    s = pygame.Surface((BG_W, BG_H))
    _gradient(s, (80, 180, 245), (150, 215, 255))
    pygame.draw.circle(s, (255, 245, 150), (BG_W - 120, 85), 55)
    pygame.draw.circle(s, (255, 230, 100), (BG_W - 120, 85), 45)
    for i in range(0, BG_W + 100, 100):
        pygame.draw.arc(s, (40, 150, 210), (i - 50, BG_H - 200, 150, 80), 0, math.pi, 4)
    pygame.draw.rect(s, (235, 210, 140), (0, BG_H - 70, BG_W, 70))
    pygame.draw.rect(s, (220, 190, 120), (0, BG_H - 70, BG_W, 18))
    for i in range(0, BG_W, 35):
        pygame.draw.line(s, (210, 180, 110), (i, BG_H - 70), (i + 15, BG_H - 55), 2)
    return s


def _make_tile(scene):
    s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    if scene == 0:
        pygame.draw.rect(s, (140, 70, 90), (0, 0, TILE, TILE), border_radius=6)
        pygame.draw.rect(s, (200, 90, 110), (0, 0, TILE, 10), border_radius=6)
        for y in range(14, TILE, 14):
            pygame.draw.line(s, (100, 50, 65), (4, y), (TILE - 4, y), 1)
    elif scene == 1:
        pygame.draw.rect(s, (90, 130, 70), (0, 0, TILE, TILE), border_radius=4)
        pygame.draw.rect(s, (120, 170, 90), (0, 0, TILE, 8))
        pygame.draw.line(s, (70, 100, 55), (0, TILE // 2), (TILE, TILE // 2), 2)
    else:
        pygame.draw.rect(s, (200, 175, 120), (0, 0, TILE, TILE), border_radius=4)
        pygame.draw.rect(s, (230, 205, 150), (0, 0, TILE, 8))
    return s


def _make_player_frame(crawl=False):
    w, h = (32, 28) if crawl else (32, 48)
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    body = pygame.Rect(4, h // 3, w - 8, h - h // 3)
    pygame.draw.ellipse(s, (40, 200, 210), body)
    pygame.draw.ellipse(s, (30, 170, 185), body.inflate(-4, -6))
    head_y = 6 if not crawl else 8
    pygame.draw.circle(s, (245, 220, 195), (w // 2, head_y + 8), 11)
    pygame.draw.circle(s, (30, 30, 40), (w // 2 - 4, head_y + 7), 2)
    pygame.draw.circle(s, (30, 30, 40), (w // 2 + 4, head_y + 7), 2)
    pygame.draw.arc(s, (200, 80, 90), (w // 2 - 6, head_y + 10, 12, 6), 3.5, 6.0, 2)
    hat = [(w // 2 - 12, head_y + 2), (w // 2 + 12, head_y + 2), (w // 2, head_y - 14)]
    pygame.draw.polygon(s, (220, 50, 60), hat)
    pygame.draw.rect(s, (245, 210, 70), (w // 2 - 10, head_y - 2, 20, 5))
    pygame.draw.circle(s, (255, 255, 255), (w // 2, head_y - 16), 4)
    if not crawl:
        pygame.draw.rect(s, (220, 60, 80), (6, h - 12, 8, 10), border_radius=3)
        pygame.draw.rect(s, (220, 60, 80), (w - 14, h - 12, 8, 10), border_radius=3)
    return s


def _make_hazard(kind):
    sizes = {
        "rolling_ball": (40, 40),
        "bouncy_ball": (28, 28),
        "cannonball": (32, 32),
        "coconut": (26, 26),
        "juggling_pin": (18, 36),
        "trapeze": (90, 16),
        "bird": (40, 22),
        "squirrel": (40, 24),
        "crab": (42, 26),
        "burrow_crab": (36, 24),
        "beach_ball": (64, 64),
        "soccer_ball": (44, 44),
        "falling_balloon": (40, 52),
        "laser": (80, 8),
        "puddle": (100, 20),
        "quicksand": (120, 22),
    }
    w, h = sizes.get(kind, (32, 32))
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    if kind == "rolling_ball":
        pygame.draw.circle(s, (220, 40, 50), (w // 2, h // 2), w // 2)
        pygame.draw.circle(s, (255, 120, 120), (w // 3, h // 3), 6)
        pygame.draw.line(s, (180, 30, 40), (4, h // 2), (w - 4, h // 2), 2)
    elif kind == "bouncy_ball":
        pygame.draw.circle(s, (255, 130, 40), (w // 2, h // 2), w // 2)
        pygame.draw.circle(s, (255, 200, 100), (w // 3, h // 3), 5)
    elif kind == "cannonball":
        pygame.draw.circle(s, (90, 90, 100), (w // 2, h // 2), w // 2)
        pygame.draw.circle(s, (140, 140, 155), (w // 3, h // 3), 5)
    elif kind == "coconut":
        pygame.draw.circle(s, (130, 90, 50), (w // 2, h // 2), w // 2)
        pygame.draw.ellipse(s, (100, 70, 40), (w // 4, h // 4, w // 2, h // 2))
    elif kind == "juggling_pin":
        pygame.draw.polygon(s, (255, 230, 80), [(w // 2, 0), (w - 4, h), (4, h)])
        pygame.draw.rect(s, (200, 80, 40), (w // 2 - 3, h - 10, 6, 10))
    elif kind == "trapeze":
        pygame.draw.rect(s, (180, 140, 60), (0, h // 2 - 3, w, 6), border_radius=3)
        pygame.draw.line(s, (120, 100, 50), (8, 0), (8, h // 2), 2)
        pygame.draw.line(s, (120, 100, 50), (w - 8, 0), (w - 8, h // 2), 2)
    elif kind == "bird":
        pygame.draw.ellipse(s, (200, 220, 255), (0, 4, w, h - 8))
        pygame.draw.polygon(
            s, (255, 180, 60), [(w - 8, h // 2), (w, h // 2 - 6), (w, h // 2 + 6)]
        )
        pygame.draw.circle(s, (30, 30, 40), (10, h // 2 - 2), 3)
    elif kind in ("crab", "burrow_crab"):
        pygame.draw.ellipse(s, (220, 90, 70), (4, 6, w - 8, h - 10))
        for i in range(3):
            pygame.draw.line(s, (200, 70, 55), (0, 10 + i * 6), (10, 8 + i * 6), 2)
            pygame.draw.line(s, (200, 70, 55), (w, 10 + i * 6), (w - 10, 8 + i * 6), 2)
        pygame.draw.circle(s, (40, 40, 50), (w // 3, h // 3), 3)
        pygame.draw.circle(s, (40, 40, 50), (2 * w // 3, h // 3), 3)
    elif kind == "beach_ball":
        pygame.draw.circle(s, (255, 220, 80), (w // 2, h // 2), w // 2)
        pygame.draw.arc(s, (255, 80, 80), (4, 4, w - 8, h - 8), 0, 3.14, 4)
        pygame.draw.arc(s, (80, 160, 255), (4, 4, w - 8, h - 8), 3.14, 6.28, 4)
    elif kind == "soccer_ball":
        cx, cy, rad = w // 2, h // 2, w // 2 - 2
        pygame.draw.circle(s, (250, 250, 250), (cx, cy), rad)
        pygame.draw.circle(s, (20, 20, 20), (cx, cy), rad, 2)
        pygame.draw.polygon(
            s,
            (25, 25, 25),
            [
                (cx, cy - rad // 2),
                (cx - rad // 3, cy - rad // 6),
                (cx - rad // 5, cy + rad // 3),
                (cx + rad // 5, cy + rad // 3),
                (cx + rad // 3, cy - rad // 6),
            ],
        )
        for ang in (0.9, 2.4, 4.0, 5.2):
            px = cx + int(math.cos(ang) * rad * 0.55)
            py = cy + int(math.sin(ang) * rad * 0.55)
            pygame.draw.circle(s, (25, 25, 25), (px, py), max(3, rad // 5))
    elif kind == "falling_balloon":
        cx = w // 2
        body = pygame.Rect(cx - 14, 4, 28, 34)
        pygame.draw.ellipse(s, (255, 70, 150), body)
        pygame.draw.ellipse(s, (255, 150, 200), (cx - 8, 10, 14, 12))
        pygame.draw.polygon(s, (255, 70, 150), [(cx - 5, body.bottom), (cx + 5, body.bottom), (cx, body.bottom + 6)])
        pygame.draw.line(s, (220, 220, 220), (cx, body.bottom + 6), (cx, h - 2), 2)
    elif kind == "laser":
        pygame.draw.rect(s, (255, 50, 80), (0, 0, w, h))
        pygame.draw.rect(s, (255, 180, 200), (0, 1, w, h - 2))
    elif kind == "puddle":
        pygame.draw.ellipse(s, (60, 90, 120), (0, 4, w, h - 8))
        pygame.draw.ellipse(s, (100, 150, 190), (8, 8, w - 16, h - 14))
    elif kind == "quicksand":
        pygame.draw.ellipse(s, (220, 190, 110), (0, 4, w, h - 8))
        for i in range(5):
            pygame.draw.arc(s, (200, 170, 95), (10 + i * 18, 6, 30, 12), 0, 3.14, 2)
    return s


def _make_reward(kind):
    sizes = {"coin": (32, 32), "ice_cream": (30, 44), "seashell": (36, 30)}
    w, h = sizes.get(kind, (32, 32))
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    if kind == "coin":
        pygame.draw.circle(s, (255, 215, 60), (w // 2, h // 2), w // 2 - 2)
        pygame.draw.circle(s, (210, 160, 30), (w // 2, h // 2), w // 2 - 2, 2)
        pygame.draw.rect(s, (190, 140, 25), (w // 2 - 2, 8, 4, h - 16))
    elif kind == "ice_cream":
        pygame.draw.rect(s, (150, 100, 65), (w // 2 - 4, h - 16, 8, 14), border_radius=2)
        pygame.draw.circle(s, (255, 170, 210), (w // 2, 14), 12)
        pygame.draw.circle(s, (255, 245, 255), (w // 2 - 6, 10), 5)
        pygame.draw.circle(s, (255, 120, 160), (w // 2 + 5, 16), 4)
    elif kind == "seashell":
        pygame.draw.ellipse(s, (255, 235, 220), (2, 6, w - 4, h - 10))
        pygame.draw.arc(s, (230, 180, 160), (6, 8, w - 12, h - 14), 0.5, math.pi - 0.5, 3)
        for i in range(4):
            pygame.draw.arc(
                s,
                (245, 210, 195),
                (8 + i * 5, 10, w - 16 - i * 4, h - 16),
                0.6,
                math.pi - 0.6,
                2,
            )
    return s


def _make_balloon():
    s = pygame.Surface((40, 52), pygame.SRCALPHA)
    cx = 20
    body = pygame.Rect(cx - 14, 4, 28, 34)
    pygame.draw.ellipse(s, (255, 70, 150), body)
    pygame.draw.ellipse(s, (255, 150, 200), (cx - 8, 10, 14, 12))
    pygame.draw.polygon(s, (255, 70, 150), [(cx - 5, body.bottom), (cx + 5, body.bottom), (cx, body.bottom + 6)])
    pygame.draw.line(s, (220, 220, 220), (cx, body.bottom + 6), (cx, 50), 2)
    return s


def _make_jump_pad():
    s = pygame.Surface((40, 16), pygame.SRCALPHA)
    pygame.draw.rect(s, (60, 200, 90), (0, 0, 40, 16), border_radius=6)
    pygame.draw.rect(s, (120, 255, 150), (0, 0, 40, 6), border_radius=6)
    pygame.draw.polygon(s, (200, 255, 120), [(20, 2), (28, 10), (12, 10)])
    return s


def _make_title_bg():
    s = pygame.Surface((960, 540))
    _gradient(s, (20, 5, 45), (60, 15, 90))
    for i in range(0, 960, 100):
        pygame.draw.circle(s, (255, 200, 80), (i + 30, 120 + (i % 60)), 25, 3)
        pygame.draw.circle(s, (255, 80, 120), (i + 70, 400 - (i % 40)), 20, 2)
    pygame.draw.rect(s, (200, 50, 80), (0, 0, 960, 12))
    pygame.draw.rect(s, (255, 210, 60), (0, 12, 960, 8))
    return s


def generate_all_assets():
    pygame.init()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    _save(_make_bg_circus(), ASSETS_DIR / "bg_circus.png")
    _save(_make_bg_park(), ASSETS_DIR / "bg_park.png")
    _save(_make_bg_beach(), ASSETS_DIR / "bg_beach.png")
    _save(_make_title_bg(), ASSETS_DIR / "bg_title.png")
    for scene, name in enumerate(["tile_circus", "tile_park", "tile_beach"]):
        _save(_make_tile(scene), ASSETS_DIR / f"{name}.png")
    _save(_make_player_frame(False), ASSETS_DIR / "player.png")
    _save(_make_player_frame(True), ASSETS_DIR / "player_crawl.png")
    _save(_make_jump_pad(), ASSETS_DIR / "jump_pad.png")
    _save(_make_balloon(), ASSETS_DIR / "balloon.png")
    for kind in (
        "rolling_ball", "bouncy_ball", "cannonball", "coconut", "juggling_pin",
        "trapeze", "bird", "squirrel", "crab", "burrow_crab", "beach_ball",
        "soccer_ball", "falling_balloon", "laser", "puddle", "quicksand",
    ):
        _save(_make_hazard(kind), ASSETS_DIR / f"hazard_{kind}.png")
    for kind in ("coin", "ice_cream", "seashell"):
        _save(_make_reward(kind), ASSETS_DIR / f"reward_{kind}.png")


def _ensure_pygame_display():
    if not pygame.get_init():
        pygame.init()
    if pygame.display.get_surface() is None:
        pygame.display.set_mode((960, 540))


def _load_image(path, *, alpha=False):
    _ensure_pygame_display()
    surface = pygame.image.load(str(path))
    if alpha:
        return surface.convert_alpha()
    return surface.convert()


class GameAssets:
    def __init__(self):
        if not (ASSETS_DIR / "bg_circus.png").exists():
            _ensure_pygame_display()
            generate_all_assets()
        self.backgrounds = [
            _load_image(ASSETS_DIR / "bg_circus.png"),
            _load_image(ASSETS_DIR / "bg_park.png"),
            _load_image(ASSETS_DIR / "bg_beach.png"),
        ]
        self.title_bg = _load_image(ASSETS_DIR / "bg_title.png")
        self.tiles = [
            _load_image(ASSETS_DIR / f"{n}.png", alpha=True)
            for n in ("tile_circus", "tile_park", "tile_beach")
        ]
        self.player_stand = _load_image(ASSETS_DIR / "player.png", alpha=True)
        self.player_crawl = _load_image(ASSETS_DIR / "player_crawl.png", alpha=True)
        self.jump_pad = _load_image(ASSETS_DIR / "jump_pad.png", alpha=True)
        self.balloon = _load_image(ASSETS_DIR / "balloon.png", alpha=True)
        self.hazards = {}
        for path in ASSETS_DIR.glob("hazard_*.png"):
            kind = path.stem.replace("hazard_", "")
            self.hazards[kind] = _load_image(path, alpha=True)
        for kind in ("soccer_ball", "falling_balloon"):
            path = ASSETS_DIR / f"hazard_{kind}.png"
            if kind not in self.hazards or not path.exists():
                _ensure_pygame_display()
                _save(_make_hazard(kind), path)
                self.hazards[kind] = _load_image(path, alpha=True)
        self.rewards = {}
        for kind in ("coin", "ice_cream", "seashell"):
            path = ASSETS_DIR / f"reward_{kind}.png"
            if not path.exists():
                _ensure_pygame_display()
                _save(_make_reward(kind), path)
            self.rewards[kind] = _load_image(path, alpha=True)

    def draw_background(self, surf, scene_index, camera_x):
        bg = self.backgrounds[scene_index]
        parallax = int(camera_x * 0.28)
        bw = bg.get_width()
        x = -(parallax % bw)
        view_w = surf.get_width()
        while x < view_w:
            surf.blit(bg, (x, 0))
            x += bw

    def hazard_sprite(self, kind, w, h):
        base = self.hazards.get(kind)
        if base is None:
            return None
        if base.get_width() == w and base.get_height() == h:
            return base
        return pygame.transform.smoothscale(base, (max(1, w), max(1, h)))

    def reward_sprite(self, kind, w, h):
        base = self.rewards.get(kind)
        if base is None:
            return None
        if base.get_width() == w and base.get_height() == h:
            return base
        return pygame.transform.smoothscale(base, (max(1, w), max(1, h)))


_assets = None


def get_game_assets():
    global _assets
    if _assets is None:
        _assets = GameAssets()
    return _assets
