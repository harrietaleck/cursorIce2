"""
GLITCH TRAINING PROGRAM launcher

Default (graphical window on screen):
  python glitch_terminal.py

ASCII in terminal only:
  python glitch_terminal.py --terminal
"""

import math
import random
import sys
import time

if sys.platform == "win32":
    import msvcrt
else:
    import select
    import termios
    import tty

# --- display ---
VIEW_W, VIEW_H = 78, 18
LEVEL_W = 120
GROUND_Y = 16
FPS = 12

SCENE_NAMES = ["Glitch Circus", "Abandoned Park", "Chaotic Beach"]
SCENE_REWARD_KIND = ["coin", "ice_cream", "seashell"]
REWARD_CHARS = {"coin": "$", "ice_cream": "i", "seashell": "S"}
REWARD_LABELS = {"coin": "Coins", "ice_cream": "Ice", "seashell": "Shells"}
LEVEL_TIMES = [60, 60, 60]
DAMAGE_BY_SCENE = [5, 8, 10]
CRITICAL_HP = 5

# ANSI
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
MAGENTA = "\033[35m"
WHITE = "\033[37m"


def enable_ansi_windows():
    if sys.platform != "win32":
        return
    try:
        import ctypes

        h = ctypes.windll.kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        ctypes.windll.kernel32.GetConsoleMode(h, ctypes.byref(mode))
        ctypes.windll.kernel32.SetConsoleMode(h, mode.value | 0x0004)
    except Exception:
        pass


class Rect:
    __slots__ = ("x", "y", "w", "h")

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    def move(self, dx=0, dy=0):
        return Rect(self.x + dx, self.y + dy, self.w, self.h)

    def collides(self, other):
        return (
            self.x < other.x + other.w
            and self.x + self.w > other.x
            and self.y < other.y + other.h
            and self.y + self.h > other.y
        )


class Player:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.w = 1
        self.h = 2
        self.on_ground = False
        self.max_hp = 100
        self.hp = 100
        self.invincible = 0.0
        self.dash = 0.0
        self.dodge = 0.0
        self.float_timer = 0.0
        self.crawling = False
        self.facing = 1

    @property
    def rect(self):
        h = 1 if self.crawling else self.h
        return Rect(int(self.x), int(self.y), self.w, h)

    def reset(self, x, y):
        self.x, self.y = float(x), float(y)
        self.vx = self.vy = 0.0
        self.hp = self.max_hp
        self.invincible = self.dash = self.dodge = self.float_timer = 0.0
        self.crawling = False
        self.on_ground = False

    def tick_timers(self, dt):
        self.invincible = max(0.0, self.invincible - dt)
        self.dash = max(0.0, self.dash - dt)
        self.dodge = max(0.0, self.dodge - dt)
        self.float_timer = max(0.0, self.float_timer - dt)

    def start_dash(self):
        if self.dash <= 0 and self.dodge <= 0:
            self.dash = 0.25
            self.invincible = max(self.invincible, 0.25)

    def start_dodge(self):
        if self.dodge <= 0 and self.dash <= 0:
            self.dodge = 0.35
            self.invincible = max(self.invincible, 0.35)

    def take_damage(self, amount):
        if amount <= 0 or self.invincible > 0:
            return False
        self.hp = max(0, self.hp - amount)
        self.invincible = 0.8
        return True


class Hazard:
    def __init__(self, kind, x, y, w, h, damage, **data):
        self.kind = kind
        self.x = float(x)
        self.y = float(y)
        self.w, self.h = w, h
        self.damage = damage
        self.data = data
        self.alive = True

    @property
    def rect(self):
        return Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, dt, level_w):
        if self.kind == "ball":
            self.x += self.data.get("vx", 2) * dt * 10
            if self.x < 0 or self.x + self.w > level_w:
                self.data["vx"] = -self.data.get("vx", 2)
        elif self.kind == "trapeze":
            t = self.data.get("t", 0.0) + dt
            self.data["t"] = t
            base = self.data["base_y"]
            self.y = base + math.sin(t * 3) * 1.2
        elif self.kind in ("pin", "squirrel", "crab", "bird"):
            self.x += self.data.get("vx", 3) * dt * 10
            if self.kind == "bird":
                t = self.data.get("t", 0.0) + dt
                self.data["t"] = t
                self.y = self.data["base_y"] + math.sin(t * 4) * 1.5
            if self.x < -5 or self.x > level_w + 5:
                self.alive = False
        elif self.kind == "coconut":
            vy = self.data.get("vy", 0) + 18 * dt
            self.data["vy"] = vy
            self.y += vy * dt
            if self.y > GROUND_Y + 3:
                self.alive = False
        elif self.kind == "beach_ball":
            self.x += self.data.get("vx", 2) * dt * 10
            if self.x < 0 or self.x + self.w > level_w:
                self.data["vx"] = -self.data.get("vx", 2)
            self.data["fuse"] = self.data.get("fuse", 10.0) - dt
            if self.data["fuse"] <= 0:
                self.data["explode"] = True
        elif self.kind == "balloon":
            t = self.data.get("t", 0.0) + dt
            self.data["t"] = t
            anchor = self.data.get("anchor_y", self.y)
            self.y = anchor + math.sin(t * 2.2) * 1.0
            self.x += self.data.get("vx", 1.8) * dt * 10
            if self.x < 0 or self.x + self.w > level_w:
                self.data["vx"] = -self.data.get("vx", 1.8)
        elif self.kind == "soccer":
            self.x += self.data.get("vx", 2.5) * dt * 10
            if self.x < 0 or self.x + self.w > level_w:
                self.data["vx"] = -self.data.get("vx", 2.5)


class Reward:
    def __init__(self, kind, x, y):
        self.kind = kind
        self.x, self.y = float(x), float(y)
        self.alive = True
        self.t = 0.0
        self.base_y = y

    def update(self, dt):
        self.t += dt
        self.y = self.base_y + math.sin(self.t * 3) * 0.4


class Level:
    def __init__(self, scene, damage):
        self.scene = scene
        self.damage = damage
        self.solids = []
        self.hazards = []
        self.rewards = []
        self.time = 0.0
        self._build()

    def _add_ground(self):
        for x in range(LEVEL_W):
            self.solids.append(Rect(x, GROUND_Y, 1, 1))

    def _platform(self, x1, x2, y):
        for x in range(x1, x2 + 1):
            self.solids.append(Rect(x, y, 1, 1))

    def _scatter_rewards(self, start, end, step):
        kind = SCENE_REWARD_KIND[self.scene]
        for x in range(start, end, step):
            y = GROUND_Y - random.randint(3, 8)
            self.rewards.append(Reward(kind, x + random.randint(-2, 2), y))

    def _build(self):
        self._add_ground()
        if self.scene == 0:
            self._build_circus()
        elif self.scene == 1:
            self._build_park()
        else:
            self._build_beach()

    def _build_circus(self):
        self._platform(8, 14, GROUND_Y - 3)
        self._platform(22, 28, GROUND_Y - 4)
        self._platform(40, 46, GROUND_Y - 3)
        self._platform(58, 64, GROUND_Y - 5)
        self._platform(78, 84, GROUND_Y - 3)
        self._platform(95, 102, GROUND_Y - 4)
        self.hazards.append(Hazard("ball", 12, GROUND_Y - 1, 1, 1, self.damage, vx=2.5))
        self.hazards.append(Hazard("ball", 70, GROUND_Y - 1, 1, 1, self.damage, vx=-2.8))
        for tx in (35, 52, 88):
            self.hazards.append(
                Hazard("trapeze", tx, GROUND_Y - 7, 4, 1, self.damage, base_y=GROUND_Y - 7)
            )
        for _ in range(4):
            self.hazards.append(
                Hazard(
                    "ball",
                    random.randint(10, LEVEL_W - 10),
                    GROUND_Y - 2,
                    1,
                    1,
                    max(1, self.damage // 2),
                    vx=random.choice([-1.8, 1.8]),
                )
            )
        self._scatter_rewards(12, LEVEL_W - 10, 14)

    def _build_park(self):
        self._platform(6, 10, GROUND_Y - 2)
        self._platform(18, 23, GROUND_Y - 3)
        self._platform(32, 37, GROUND_Y - 2)
        self._platform(50, 55, GROUND_Y - 4)
        self._platform(68, 73, GROUND_Y - 2)
        self._platform(88, 93, GROUND_Y - 3)
        for px in (20, 45, 72, 100):
            self.hazards.append(Hazard("puddle", px, GROUND_Y, 3, 1, 0))
        for bx in (12, 35, 58, 82, 105):
            ay = GROUND_Y - random.randint(5, 9)
            d = random.choice([-1, 1])
            self.hazards.append(
                Hazard("balloon", bx, ay, 1, 1, max(1, self.damage // 2), anchor_y=ay, vx=1.8 * d)
            )
        for sx in (25, 55, 78, 98):
            self.hazards.append(
                Hazard("soccer", sx, GROUND_Y - 1, 1, 1, self.damage, vx=random.choice([-2.5, 2.5]))
            )
        self._scatter_rewards(10, LEVEL_W - 8, 12)

    def _build_beach(self):
        self._platform(10, 16, GROUND_Y - 2)
        self._platform(30, 36, GROUND_Y - 3)
        self._platform(55, 62, GROUND_Y - 2)
        self._platform(80, 87, GROUND_Y - 4)
        for lx in range(8, LEVEL_W - 8, 14):
            self.hazards.append(Hazard("laser", lx, GROUND_Y - 5, 5, 1, 3))
            self.hazards.append(Hazard("laser", lx + 3, GROUND_Y - 8, 4, 1, 3))
        self.hazards.append(Hazard("quicksand", 25, GROUND_Y, 4, 1, 0))
        self.hazards.append(Hazard("quicksand", 95, GROUND_Y, 5, 1, 0))
        self.hazards.append(
            Hazard("beach_ball", 50, GROUND_Y - 2, 2, 1, 14, vx=2.0, fuse=12.0)
        )
        self._scatter_rewards(14, LEVEL_W - 10, 13)

    def update(self, dt, player, game):
        self.time += dt
        if self.scene == 0:
            if random.random() < 0.04:
                side = random.choice([-1, 1])
                self.hazards.append(
                    Hazard(
                        "pin",
                        -2 if side > 0 else LEVEL_W + 2,
                        GROUND_Y - 2,
                        1,
                        1,
                        self.damage,
                        vx=3.5 * side,
                    )
                )
        elif self.scene == 1:
            if random.random() < 0.035:
                side = random.choice([-1, 1])
                self.hazards.append(
                    Hazard(
                        "squirrel",
                        -2 if side > 0 else LEVEL_W + 2,
                        GROUND_Y - 1,
                        1,
                        1,
                        self.damage,
                        vx=3.2 * side,
                    )
                )
            if random.random() < 0.03:
                side = random.choice([-1, 1])
                self.hazards.append(
                    Hazard(
                        "bird",
                        -2 if side > 0 else LEVEL_W + 2,
                        GROUND_Y - 6,
                        1,
                        1,
                        self.damage,
                        vx=3.8 * side,
                        base_y=GROUND_Y - 6,
                    )
                )
            if random.random() < 0.03:
                bx = random.randint(8, LEVEL_W - 8)
                ay = GROUND_Y - random.randint(4, 9)
                d = random.choice([-1, 1])
                self.hazards.append(
                    Hazard("balloon", bx, ay, 1, 1, max(1, self.damage // 2), anchor_y=ay, vx=1.9 * d)
                )
            if random.random() < 0.025:
                side = random.choice([-1, 1])
                self.hazards.append(
                    Hazard(
                        "soccer",
                        -2 if side > 0 else LEVEL_W + 2,
                        GROUND_Y - 1,
                        1,
                        1,
                        self.damage,
                        vx=2.6 * side,
                    )
                )
        else:
            if random.random() < 0.03:
                side = random.choice([-1, 1])
                self.hazards.append(
                    Hazard(
                        "crab",
                        -2 if side > 0 else LEVEL_W + 2,
                        GROUND_Y - 1,
                        1,
                        1,
                        self.damage,
                        vx=3.0 * side,
                    )
                )
            if random.random() < 0.02:
                self.hazards.append(
                    Hazard(
                        "coconut",
                        int(player.x) + random.randint(-8, 8),
                        1,
                        1,
                        1,
                        self.damage,
                        vy=0,
                    )
                )

        for h in self.hazards:
            if h.alive:
                h.update(dt, LEVEL_W)

        for h in self.hazards:
            if h.kind == "beach_ball" and h.data.get("explode"):
                game.time_left = max(0, game.time_left - 8)
                h.alive = False
        self.hazards = [h for h in self.hazards if h.alive]

        for r in self.rewards:
            if r.alive:
                r.update(dt)
                rr = Rect(int(r.x), int(r.y), 1, 1)
                if player.rect.collides(rr):
                    r.alive = False
                    game.score += 15
                    game.reward_counts[r.kind] = game.reward_counts.get(r.kind, 0) + 1
                    game.level_reward_count += 1
        self.rewards = [r for r in self.rewards if r.alive]

        pr = player.rect
        for h in self.hazards:
            if not h.alive or not pr.collides(h.rect):
                continue
            if h.kind == "trapeze" and (player.crawling or player.dodge > 0):
                continue
            if h.kind in ("puddle", "quicksand"):
                player.vx *= 0.35
                continue
            if h.kind == "laser":
                if player.take_damage(h.damage):
                    game.last_hit = "laser"
                h.alive = False
                continue
            if h.kind == "beach_ball":
                if player.take_damage(h.damage):
                    game.last_hit = "beach_ball"
                game.time_left = max(0, game.time_left - 8)
                h.alive = False
                continue
            if player.take_damage(h.damage):
                game.last_hit = h.kind


class KeyState:
    def __init__(self):
        self.held = set()
        self.pressed = set()


class InputPoll:
    def __init__(self):
        self._prev = set()

    def poll(self, held):
        pressed = held - self._prev
        # edge-trigger one-shots for keys that were just tapped via msvcrt
        self._prev = set(held)
        keys = KeyState()
        keys.held = held
        keys.pressed = pressed
        return keys


def _win_async_held():
    import ctypes

    held = set()
    vk_map = {
        "a": 0x41,
        "d": 0x44,
        "w": 0x57,
        "s": 0x53,
        "r": 0x52,
        "e": 0x45,
        "q": 0x51,
        " ": 0x20,
    }
    for name, vk in vk_map.items():
        if ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000:
            held.add(name)
    if ctypes.windll.user32.GetAsyncKeyState(0x25) & 0x8000:
        held.add("left")
    if ctypes.windll.user32.GetAsyncKeyState(0x27) & 0x8000:
        held.add("right")
    if ctypes.windll.user32.GetAsyncKeyState(0x26) & 0x8000:
        held.add("up")
    if ctypes.windll.user32.GetAsyncKeyState(0x28) & 0x8000:
        held.add("down")
    return held


def _win_tap_keys():
    taps = set()
    if sys.platform != "win32":
        return taps
    while msvcrt.kbhit():
        ch = msvcrt.getch()
        if ch in (b"\x00", b"\xe0") and msvcrt.kbhit():
            ch2 = msvcrt.getch()
            arrow = {b"H": "up", b"P": "down", b"K": "left", b"M": "right"}.get(ch2)
            if arrow:
                taps.add(arrow)
            continue
        if ch in (b"\r", b"\n"):
            taps.add("enter")
            continue
        try:
            c = ch.decode("utf-8", errors="ignore").lower()
        except Exception:
            continue
        if c:
            taps.add(c)
    return taps


class UnixInput:
    def __init__(self):
        self.fd = sys.stdin.fileno()
        self.old = termios.tcgetattr(self.fd)

    def __enter__(self):
        tty.setcbreak(self.fd)
        return self

    def __exit__(self, *args):
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old)

    def poll(self):
        keys = KeyState()
        if select.select([sys.stdin], [], [], 0)[0]:
            data = sys.stdin.read(32)
            for ch in data:
                if ch == "\x1b":
                    continue
                c = ch.lower()
                keys.pressed.add(c)
                keys.held.add(c)
                if c == "a":
                    keys.held.add("left")
                if c == "d":
                    keys.held.add("right")
                if c == "w":
                    keys.held.add("up")
        return keys


class TerminalGame:
    def __init__(self, fast=False):
        self.fast = fast
        self.scene = 0
        self.player = Player(4, GROUND_Y - 2)
        self.level = Level(0, DAMAGE_BY_SCENE[0])
        self.time_left = LEVEL_TIMES[0] if not fast else 20
        self.score = 0
        self.reward_counts = {k: 0 for k in SCENE_REWARD_KIND}
        self.level_reward_count = 0
        self.tip_count = 0
        self.state = "title"
        self.message = ""
        self.msg_timer = 0.0
        self.last_hit = ""

    def say(self, text, duration=5.0):
        self.message = text[:VIEW_W - 2]
        self.msg_timer = duration

    def reset_scene(self):
        dmg = DAMAGE_BY_SCENE[self.scene]
        self.level = Level(self.scene, dmg)
        self.player.reset(4, GROUND_Y - 2)
        self.level_reward_count = 0
        base = LEVEL_TIMES[self.scene]
        self.time_left = 20 if self.fast else base
        tips = [
            "Level 1: Circus. Collect coins ($). Crawl (Space) under trapezes.",
            "Level 2: Park. Collect ice cream (i). Dodge hazards.",
            "Level 3: Beach. Collect seashells (S). Avoid lasers.",
        ]
        self.say(tips[self.scene])

    def reset_game(self):
        self.scene = 0
        self.score = 0
        self.reward_counts = {k: 0 for k in SCENE_REWARD_KIND}
        self.level_reward_count = 0
        self.tip_count = 0
        self.reset_scene()
        self.say("GLITCH TRAINING PROGRAM [terminal]. Survive 3 levels. Keep HP >= 5.")

    def handle_tip(self):
        self.tip_count += 1
        pools = [
            ["Collect coins ($) for points.", "Crawl under trapezes.", "R = dash, S = dodge."],
            ["Ice cream (i) is loot.", "Puddles slow you.", "Birds weave up and down."],
            ["Seashells (S) are treasure.", "Lasers vanish after hit.", "Crabs charge sideways."],
        ]
        self.say(random.choice(pools[self.scene]))
        if self.tip_count % 2 == 0 and self.player.hp < self.player.max_hp:
            self.player.hp = min(self.player.max_hp, self.player.hp + 15)
            self.say("Narrator tossed you 15 HP. Don't waste it.", 4.0)

    def physics(self, dt, keys):
        p = self.player
        p.tick_timers(dt)
        p.crawling = " " in keys.held

        speed = 5.5
        p.vx = 0
        if keys.held.intersection({"a", "left"}):
            p.vx = -speed
            p.facing = -1
        if keys.held.intersection({"d", "right"}):
            p.vx = speed
            p.facing = 1

        if keys.pressed.intersection({"w", "up"}) and p.on_ground:
            p.vy = -11.0
            p.on_ground = False

        if keys.pressed.intersection({"r"}):
            p.start_dash()
        if keys.pressed.intersection({"s"}):
            p.start_dodge()

        if p.dash > 0:
            p.vx = p.facing * speed * 2.2

        if p.float_timer > 0:
            p.vy -= 6.0 * dt
        else:
            p.vy += 22.0 * dt

        if p.dodge > 0:
            p.vx *= 0.35

        p.x += p.vx * dt
        p.y += p.vy * dt

        if p.x < 0:
            p.x = 0
        if p.x > LEVEL_W - p.w:
            p.x = LEVEL_W - p.w

        pr = p.rect
        p.on_ground = False
        for s in self.level.solids:
            if not pr.collides(s):
                continue
            if p.vy > 0 and pr.y + pr.h - 1 <= s.y + 0.5:
                p.y = s.y - (1 if p.crawling else p.h)
                p.vy = 0
                p.on_ground = True
            elif p.vy < 0:
                p.y = s.y + s.h
                p.vy = 0

    def update(self, dt, keys):
        if self.msg_timer > 0:
            self.msg_timer -= dt

        if keys.pressed.intersection({"q"}):
            self.state = "quit"
            return

        if self.state == "title":
            if keys.pressed:
                self.state = "play"
                self.reset_game()
            return

        if self.state in ("win", "over"):
            if keys.pressed.intersection({"\r", "\n", "enter"}):
                self.state = "title"
            return

        if keys.pressed.intersection({"e"}):
            self.handle_tip()

        self.time_left -= dt
        self.physics(dt, keys)
        self.level.update(dt, self.player, self)

        if self.player.hp < CRITICAL_HP:
            self.state = "over"
            self.say("HP critical. Training failed.")
            return

        if self.time_left <= 0:
            if self.player.hp < CRITICAL_HP:
                self.state = "over"
                self.say("Time up with critical HP.")
            elif self.scene < 2:
                self.scene += 1
                self.reset_scene()
                self.say(f"Entering {SCENE_NAMES[self.scene]}...")
            else:
                self.state = "win"
                self.say("All three levels cleared. You win!")

    def render(self):
        buf = [[" " for _ in range(VIEW_W)] for _ in range(VIEW_H)]
        cam = int(max(0, min(self.player.x - VIEW_W // 3, LEVEL_W - VIEW_W)))

        def plot(wx, wy, ch, priority=1):
            sx, sy = wx - cam, wy
            if 0 <= sx < VIEW_W and 0 <= sy < VIEW_H:
                if buf[sy][sx] == " " or priority > 0:
                    buf[sy][sx] = ch

        for s in self.level.solids:
            plot(s.x, s.y, "#", 0)

        for r in self.level.rewards:
            plot(int(r.x), int(r.y), REWARD_CHARS.get(r.kind, "?"), 1)

        hazard_char = {
            "ball": "O",
            "trapeze": "-",
            "pin": "*",
            "squirrel": "s",
            "bird": "v",
            "puddle": "~",
            "quicksand": "%",
            "laser": "=",
            "crab": "c",
            "coconut": "n",
            "beach_ball": "B",
            "balloon": "^",
            "soccer": "0",
        }
        for h in self.level.hazards:
            ch = hazard_char.get(h.kind, "!")
            for dx in range(h.w):
                plot(int(h.x) + dx, int(h.y), ch, 1)

        pr = self.player.rect
        pch = "_" if self.player.crawling else "@"
        blink = self.player.invincible > 0 and int(self.player.invincible * 12) % 2
        for dy in range(pr.h):
            for dx in range(pr.w):
                plot(pr.x + dx, pr.y + dy, "*" if blink else pch, 2)

        lines = []
        lines.append(f"{BOLD}{CYAN}GLITCH TRAINING PROGRAM{RESET}  {DIM}[terminal]{RESET}")
        scene = SCENE_NAMES[self.scene] if self.state == "play" else "-"
        hp_bar = self._bar(self.player.hp, self.player.max_hp, 20)
        rc = self.reward_counts
        rew_ui = (
            f"{YELLOW}${rc['coin']}{RESET} "
            f"{MAGENTA}i{rc['ice_cream']}{RESET} "
            f"{CYAN}S{rc['seashell']}{RESET} "
            f"{DIM}lvl:{self.level_reward_count}{RESET}"
        )
        lines.append(
            f"{scene}  HP {hp_bar} {int(self.player.hp)}  "
            f"Time {max(0, int(self.time_left))}s  Pts {self.score}  {rew_ui}"
        )
        lines.append(DIM + "A/D move  W jump  Space crawl  R dash  S dodge  E tips  Q quit" + RESET)
        for row in buf:
            lines.append("".join(row))
        if self.message and self.msg_timer > 0:
            lines.append(f"{YELLOW}>{RESET} {self.message}")
        else:
            lines.append("")

        if self.state == "title":
            lines = [
                f"{BOLD}{MAGENTA}GLITCH TRAINING PROGRAM{RESET}",
                "Terminal edition — same goal: survive 3 timed levels.",
                "",
                f"Level times: {LEVEL_TIMES[0]}s / {LEVEL_TIMES[1]}s / {LEVEL_TIMES[2]}s",
                f"Keep HP >= {CRITICAL_HP} to pass each level.",
                "",
                "Press any key to start...",
            ]
        elif self.state == "win":
            lines = [f"{GREEN}{BOLD}YOU WIN!{RESET}", f"Score {self.score}  HP {int(self.player.hp)}", "Enter = title"]
        elif self.state == "over":
            lines = [
                f"{RED}{BOLD}GAME OVER{RESET}",
                f"Reached: {SCENE_NAMES[min(self.scene, 2)]}",
                "Enter = title",
            ]

        frame = lines[: VIEW_H + 6]
        parts = ["\033[H"]
        for i, line in enumerate(frame, start=1):
            parts.append(f"\033[{i};1H\033[K{line}")
        sys.stdout.write("".join(parts))
        sys.stdout.flush()

    @staticmethod
    def _bar(val, mx, width):
        fill = int(width * val / mx) if mx else 0
        return "[" + "#" * fill + "-" * (width - fill) + "]"


def run_screen_game():
    from glitch_platformer import TrainingGame

    TrainingGame().run()


def run_game(fast=False):
    enable_ansi_windows()
    sys.stdout.write("\033[?1049h\033[?25l")
    sys.stdout.flush()
    game = TerminalGame(fast=fast)
    dt = 1.0 / FPS
    poll = InputPoll()

    if sys.platform == "win32":
        while game.state != "quit":
            held = _win_async_held()
            keys = poll.poll(held)
            keys.pressed |= _win_tap_keys()
            if game.state == "title" and keys.pressed:
                keys.pressed.add("start")
            game.update(dt, keys)
            game.render()
            time.sleep(dt)
    else:
        with UnixInput() as inp:
            while game.state != "quit":
                raw = inp.poll()
                keys = poll.poll(raw.held)
                keys.pressed |= raw.pressed
                game.update(dt, keys)
                game.render()
                time.sleep(dt)

    sys.stdout.write("\033[?1049l\033[?25h\nThanks for playing.\n")
    sys.stdout.flush()


if __name__ == "__main__":
    if "--terminal" in sys.argv:
        fast = "--fast" in sys.argv
        try:
            run_game(fast=fast)
        except KeyboardInterrupt:
            print("\nQuit.")
    else:
        run_screen_game()
