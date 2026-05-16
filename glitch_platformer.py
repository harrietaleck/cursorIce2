import pygame, sys, random, math

from game_assets import get_game_assets


WIDTH, HEIGHT = 960, 540
FPS = 60


def player_has_dropped(rect, screen_height=HEIGHT):
    """True when the player has fallen below the visible play area."""
    return rect.top > screen_height


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 32, 48)
        self.vel = pygame.Vector2(0, 0)
        self.speed = 220
        self.jump_strength = 420
        self.on_ground = False
        self.gravity_dir = 1
        self.color = (50, 240, 220)

    def handle_input(self, keys):
        self.vel.x = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vel.x = -self.speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vel.x = self.speed

    def try_jump(self, keys):
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        if jump_pressed and self.on_ground:
            self.vel.y = -self.jump_strength * self.gravity_dir
            self.on_ground = False

    def apply_physics(self, dt, glitch_mgr):
        self.vel.y += 1200 * self.gravity_dir * dt
        if glitch_mgr.glitch_level > 60 and random.random() < 0.02:
            self.vel.x += random.uniform(-60, 60)
        self.vel.y = max(min(self.vel.y, 1200), -1200)
        self.rect.x += int(self.vel.x * dt)
        self.rect.y += int(self.vel.y * dt)

    def collide_level(self, level):
        self.on_ground = False
        for tile in level.solid_tiles:
            if self.rect.colliderect(tile):
                if self.vel.y * self.gravity_dir > 0:
                    if self.gravity_dir == 1:
                        self.rect.bottom = tile.top
                    else:
                        self.rect.top = tile.bottom
                    self.vel.y = 0
                    self.on_ground = True
                elif self.vel.y * self.gravity_dir < 0:
                    if self.gravity_dir == 1:
                        self.rect.top = tile.bottom
                    else:
                        self.rect.bottom = tile.top
                    self.vel.y = 0

    def update(self, dt, keys, level, glitch_mgr):
        self.handle_input(keys)
        self.try_jump(keys)
        self.apply_physics(dt, glitch_mgr)
        self.collide_level(level)

    def draw(self, surf, camera, flipped=False):
        r = self.rect.move(-camera.x, -camera.y)
        if flipped:
            r = pygame.Rect(r.x, HEIGHT - r.bottom, r.width, r.height)
        pygame.draw.rect(surf, self.color, r)


class GlitchManager:
    def __init__(self):
        self.glitch_level = 0.0
        self.rate_per_sec = 4.0
        self.shake_timer = 0.0
        self.gravity_flip_timer = 0.0

    def update(self, dt, player):
        self.glitch_level = min(100.0, self.glitch_level + self.rate_per_sec * dt)
        if self.glitch_level > 30:
            self.gravity_flip_timer -= dt
            if self.gravity_flip_timer <= 0:
                chance = 0.2 if self.glitch_level < 70 else 0.45
                if random.random() < chance:
                    player.gravity_dir *= -1
                    self.shake(0.5)
                self.gravity_flip_timer = random.uniform(2.0, 4.0)
        if self.glitch_level > 40 and random.random() < 0.04:
            self.shake(0.25)
        self.shake_timer = max(0.0, self.shake_timer - dt)

    def on_fragment_collected(self):
        delta = 18 if self.glitch_level < 50 else (10 if self.glitch_level < 80 else 6)
        self.glitch_level = max(0.0, self.glitch_level - delta)
        self.shake(0.4)

    def shake(self, duration):
        self.shake_timer = max(self.shake_timer, duration)

    def get_shake_offset(self):
        if self.shake_timer <= 0:
            return 0, 0
        intensity = min(8, 3 + self.glitch_level * 0.05)
        return random.randint(-intensity, intensity), random.randint(-intensity, intensity)

    def distort_color(self, color):
        if self.glitch_level < 25:
            return color
        wobble = int(self.glitch_level * 0.5)
        r = max(0, min(255, color[0] + random.randint(-wobble, wobble)))
        g = max(0, min(255, color[1] + random.randint(-wobble, wobble)))
        b = max(0, min(255, color[2] + random.randint(-wobble, wobble)))
        return r, g, b

    def glitch_text(self, text):
        if self.glitch_level < 20:
            return text
        chars = list(text)
        strength = self.glitch_level / 100.0
        symbols = list("!?@#$%&*")
        for i, ch in enumerate(chars):
            if ch == " ":
                continue
            if random.random() < strength * 0.2:
                chars[i] = random.choice(symbols)
            elif random.random() < strength * 0.1:
                chars[i] = ""
        return "".join(chars)


class NPC:
    def __init__(self, x, y, lines):
        self.rect = pygame.Rect(x, y, 32, 48)
        self.lines = lines
        self.color = (250, 230, 120)
        self.current_index = 0

    def talk(self, glitch_mgr):
        if not self.lines:
            return ""
        line = self.lines[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.lines)
        return glitch_mgr.glitch_text(line)

    def draw(self, surf, camera, flipped=False):
        r = self.rect.move(-camera.x, -camera.y)
        if flipped:
            r = pygame.Rect(r.x, HEIGHT - r.bottom, r.width, r.height)
        pygame.draw.rect(surf, self.color, r, border_radius=4)


class Level:
    def __init__(self):
        self.tile_size = 48
        layout = [
            "....................................",
            "....................................",
            "..............F.....................",
            "....................................",
            ".....#####...............N..........",
            "....................F...............",
            "###########.....................F###",
        ]
        self.solid_tiles = []
        self.fragments = []
        self.npcs = []
        for j, row in enumerate(layout):
            for i, ch in enumerate(row):
                x, y = i * self.tile_size, j * self.tile_size + 120
                if ch == "#":
                    self.solid_tiles.append(pygame.Rect(x, y, self.tile_size, self.tile_size))
                elif ch == "F":
                    self.fragments.append(pygame.Rect(x + 8, y + 8, 32, 32))
                elif ch == "N":
                    self.npcs.append(NPC(x + 8, y + 8, [
                        "I swear this world used to be stable.",
                        "If things flip again, I'm suing gravity.",
                        "Collect the shiny fragments. Trust me.",
                    ]))
        self.bg_color = (10, 10, 25)
        self.tile_color = (120, 130, 210)
        self.frag_color = (180, 250, 255)
        self.camera = pygame.Vector2(0, 0)

    def update_camera(self, player):
        target_x = player.rect.centerx - WIDTH / 2
        target_y = player.rect.centery - HEIGHT / 2
        self.camera.x += (target_x - self.camera.x) * 0.08
        self.camera.y += (target_y - self.camera.y) * 0.08

    def check_fragments(self, player):
        collected = 0
        for f in self.fragments[:]:
            if player.rect.colliderect(f):
                self.fragments.remove(f)
                collected += 1
        return collected

    def find_npc_in_range(self, player):
        for npc in self.npcs:
            if player.rect.centerx - 60 < npc.rect.centerx < player.rect.centerx + 60 and \
               abs(player.rect.centery - npc.rect.centery) < 60:
                return npc
        return None

    def draw(self, surf, glitch_mgr, flipped=False):
        surf.fill(glitch_mgr.distort_color(self.bg_color))
        cam = self.camera
        for t in self.solid_tiles:
            r = t.move(-cam.x, -cam.y)
            if flipped:
                r = pygame.Rect(r.x, HEIGHT - r.bottom, r.width, r.height)
            color = glitch_mgr.distort_color(self.tile_color)
            if glitch_mgr.glitch_level > 55 and random.random() < 0.03:
                color = (color[2], color[0], color[1])
            pygame.draw.rect(surf, color, r)
        for f in self.fragments:
            r = f.move(-cam.x, -cam.y)
            if flipped:
                r = pygame.Rect(r.x, HEIGHT - r.bottom, r.width, r.height)
            pygame.draw.rect(surf, glitch_mgr.distort_color(self.frag_color), r, border_radius=8)
        for npc in self.npcs:
            npc.draw(surf, cam, flipped)


class UI:
    def __init__(self, screen):
        self.font = pygame.font.SysFont("consolas", 20)
        self.big_font = pygame.font.SysFont("consolas", 48, bold=True)
        self.message = ""
        self.message_timer = 0
        self.message_source = "NARRATOR"
        self.screen = screen

    def show_message(self, text, source="NARRATOR", duration=4.0):
        self.message = text
        self.message_source = source
        self.message_timer = duration

    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""

    def draw_title(self):
        self.screen.fill((5, 5, 15))
        title = self.big_font.render("REALITY.EXE: GLITCHED", True, (240, 250, 255))
        tagline = self.font.render("An adventure-comedy reality glitch simulator", True, (190, 200, 255))
        hint = self.font.render("Press any key to boot this unstable universe", True, (150, 160, 220))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
        self.screen.blit(tagline, tagline.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 80)))

    def draw_hud(self, glitch_mgr, fragments_left, total_fragments):
        bar_w, bar_h = 260, 18
        x, y = 20, 20
        pygame.draw.rect(self.screen, (40, 40, 60), (x, y, bar_w, bar_h), border_radius=6)
        fill = int(bar_w * (glitch_mgr.glitch_level / 100.0))
        color = (220, 80, 80) if glitch_mgr.glitch_level > 70 else (240, 200, 80)
        pygame.draw.rect(self.screen, color, (x, y, fill, bar_h), border_radius=6)
        txt = self.font.render(f"GLITCH {int(glitch_mgr.glitch_level)}%", True, (240, 240, 250))
        self.screen.blit(txt, (x + 8, y - 2))
        frag_txt = self.font.render(f"Reality Fragments: {total_fragments - fragments_left}/{total_fragments}", True, (220, 230, 255))
        self.screen.blit(frag_txt, (20, 50))

    def draw_message_box(self):
        if not self.message:
            return
        h = 90
        box = pygame.Rect(0, HEIGHT - h, WIDTH, h)
        pygame.draw.rect(self.screen, (5, 5, 20), box)
        pygame.draw.rect(self.screen, (90, 90, 160), box, 2)
        label = self.font.render(self.message_source + ":", True, (200, 210, 255))
        self.screen.blit(label, (20, HEIGHT - h + 10))
        wrapped = self.wrap_text(self.message, WIDTH - 40)
        for i, line in enumerate(wrapped):
            t = self.font.render(line, True, (230, 235, 255))
            self.screen.blit(t, (20, HEIGHT - h + 34 + i * 22))

    def wrap_text(self, text, max_width):
        words = text.split()
        lines, cur = [], ""
        for w in words:
            test = (cur + " " + w).strip()
            if self.font.size(test)[0] <= max_width:
                cur = test
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def draw_center_text(self, title, subtitle, color=(245, 245, 255)):
        self.screen.fill((0, 0, 0))
        t = self.big_font.render(title, True, color)
        s = self.font.render(subtitle, True, color)
        self.screen.blit(t, t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
        self.screen.blit(s, s.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))


class Game:
    TITLE, PLAYING, VICTORY, COLLAPSE = range(4)

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("REALITY.EXE: GLITCHED")
        self.clock = pygame.time.Clock()
        self.state = Game.TITLE
        self.level = Level()
        self.player = Player(80, 200)
        self.glitch = GlitchManager()
        self.ui = UI(self.screen)
        self.total_fragments = len(self.level.fragments)
        self.collapse_timer = 3.5
        self.victory_timer = 4.0
        self.narrator_intro_shown = False

    def narrator_say(self, text):
        self.ui.show_message(self.glitch.glitch_text(text), "NARRATOR")

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if self.state == Game.TITLE and event.type == pygame.KEYDOWN:
                    self.state = Game.PLAYING
                    self.narrator_say("Welcome, bug fixer. Collect the reality fragments before this place fully uninstalls.")
                if self.state == Game.PLAYING and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_e:
                        npc = self.level.find_npc_in_range(self.player)
                        if npc:
                            self.ui.show_message(npc.talk(self.glitch), "NPC")

            keys = pygame.key.get_pressed()
            if self.state == Game.PLAYING:
                self.update_playing(dt, keys)
                self.draw_playing()
            elif self.state == Game.TITLE:
                self.ui.draw_title()
            elif self.state == Game.VICTORY:
                self.victory_timer -= dt
                self.ui.draw_center_text("STABILITY PATCH INSTALLED", "All fragments collected. Reality reluctantly agrees to behave.")
                if self.victory_timer <= 0:
                    pygame.quit()
                    sys.exit()
            elif self.state == Game.COLLAPSE:
                self.collapse_timer -= dt
                self.draw_collapse()
                if self.collapse_timer <= 0:
                    pygame.quit()
                    sys.exit()

            pygame.display.flip()

    def update_playing(self, dt, keys):
        self.glitch.update(dt, self.player)
        self.ui.update(dt)
        self.player.update(dt, keys, self.level, self.glitch)
        self.level.update_camera(self.player)

        collected = self.level.check_fragments(self.player)
        if collected:
            for _ in range(collected):
                self.glitch.on_fragment_collected()
            self.narrator_say("Fragment secured. Reality breathes a tiny sigh of relief.")

        if not self.level.fragments and self.state == Game.PLAYING:
            self.state = Game.VICTORY
            self.narrator_say("Against all odds, you defragmented existence. Nice.")

        if self.glitch.glitch_level >= 100 and self.state == Game.PLAYING:
            self.state = Game.COLLAPSE
            self.narrator_say("Glitch level 100%. Reality has performed an illegal operation and will now shut down.")

    def draw_playing(self):
        flipped = self.player.gravity_dir == -1
        ox, oy = self.glitch.get_shake_offset()
        base_surf = pygame.Surface((WIDTH, HEIGHT))
        self.level.draw(base_surf, self.glitch, flipped)
        self.player.draw(base_surf, self.level.camera, flipped)
        self.screen.blit(base_surf, (ox, oy))
        if self.glitch.glitch_level > 50:
            offset = 2
            tinted = base_surf.copy()
            tinted.fill((255, 0, 0), special_flags=pygame.BLEND_ADD)
            self.screen.blit(tinted, (ox + offset, oy), special_flags=pygame.BLEND_MULT)
        self.ui.draw_hud(self.glitch, len(self.level.fragments), self.total_fragments)
        if not self.narrator_intro_shown and pygame.time.get_ticks() > 3000:
            self.narrator_intro_shown = True
            self.narrator_say("Arrow keys to move, space to jump. E to bother suspiciously calm citizens.")
        self.ui.draw_message_box()

    def draw_collapse(self):
        t = pygame.time.get_ticks() * 0.04
        for y in range(0, HEIGHT, 10):
            strip = pygame.Rect(0, y, WIDTH, 8)
            color = (int(120 + 80 * math.sin(t + y * 0.2)) % 255,
                     int(120 + 80 * math.sin(t * 1.3 + y * 0.25)) % 255,
                     int(120 + 80 * math.sin(t * 1.7 + y * 0.3)) % 255)
            pygame.draw.rect(self.screen, color, strip)
        noise = pygame.Surface((WIDTH, HEIGHT))
        for _ in range(600):
            x = random.randint(0, WIDTH - 1)
            y = random.randint(0, HEIGHT - 1)
            noise.set_at((x, y), (255, 255, 255))
        noise.set_alpha(120)
        self.screen.blit(noise, (0, 0))
        font = pygame.font.SysFont("consolas", 32, bold=True)
        msg = self.glitch.glitch_text("REALITY COLLAPSED. Next time, hurry.")
        txt = font.render(msg, True, (0, 0, 0))
        self.screen.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2)))


# Legacy prototype entry point (kept for reference, not used by the new training game)
# if __name__ == "__main__":
#     Game().run()


SCENE_CIRCUS = 0
SCENE_PARK = 1
SCENE_BEACH = 2

SCENE_NAMES = ["Glitch Circus", "Abandoned Park", "Chaotic Beach"]

SCENE_REWARD_KIND = ["coin", "ice_cream", "seashell"]
REWARD_LABELS = {
    "coin": "Coins",
    "ice_cream": "Ice Cream",
    "seashell": "Shells",
}
REWARD_SIZES = {
    "coin": (32, 32),
    "ice_cream": (30, 44),
    "seashell": (36, 30),
}

# Level 1–3: 60 seconds each
LEVEL_TIMES = [60, 60, 60]
LEVEL_TIME_SECONDS = 120
LEVEL_SCROLL_PX_PER_SEC = 180
BALLOON_W, BALLOON_H = 40, 52
SOCCER_W, SOCCER_H = 44, 44


def level_pixel_width(scene_index):
    """Level length scales with survival time so terrain does not end early."""
    seconds = LEVEL_TIMES[scene_index]
    return max(WIDTH * 4, WIDTH + int(seconds * LEVEL_SCROLL_PX_PER_SEC))


class TrainingPlayer:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 32, 48)
        self.vel = pygame.Vector2(0, 0)
        self.speed = 220
        self.jump_strength = 420
        self.on_ground = False
        self.gravity = 1400
        self.facing = 1

        self.max_hp = 100
        self.hp = self.max_hp

        self.invincible_timer = 0.0
        self.dash_timer = 0.0
        self.dodge_timer = 0.0
        self.balloon_flight_timer = 0.0

        self.color = (50, 240, 220)
        self.stand_height = 48
        self.crawl_height = 28
        self.is_crawling = False

    def reset_for_scene(self, x, y):
        self.rect.x = x
        self.rect.y = y
        self.rect.width = 32
        self.rect.height = self.stand_height
        self.vel.update(0, 0)
        self.on_ground = False
        self.hp = self.max_hp
        self.invincible_timer = 0.0
        self.dash_timer = 0.0
        self.dodge_timer = 0.0
        self.balloon_flight_timer = 0.0
        self.is_crawling = False

    def update_timers(self, dt):
        if self.invincible_timer > 0:
            self.invincible_timer -= dt
        if self.dash_timer > 0:
            self.dash_timer -= dt
        if self.dodge_timer > 0:
            self.dodge_timer -= dt
        if self.balloon_flight_timer > 0:
            self.balloon_flight_timer -= dt

    def start_dash(self):
        if self.dash_timer <= 0 and self.dodge_timer <= 0:
            self.dash_timer = 0.25
            self.invincible_timer = max(self.invincible_timer, 0.25)

    def start_dodge(self):
        if self.dodge_timer <= 0 and self.dash_timer <= 0:
            self.dodge_timer = 0.35
            self.invincible_timer = max(self.invincible_timer, 0.35)

    def handle_input(self, keys):
        self.vel.x = 0
        left = keys[pygame.K_a] or keys[pygame.K_LEFT]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT]

        if left:
            self.vel.x = -self.speed
            self.facing = -1
        if right:
            self.vel.x = self.speed
            self.facing = 1

        crawling = keys[pygame.K_c] or keys[pygame.K_LCTRL]
        if crawling and not self.is_crawling:
            self.is_crawling = True
            bottom = self.rect.bottom
            self.rect.height = self.crawl_height
            self.rect.bottom = bottom
        elif not crawling and self.is_crawling:
            self.is_crawling = False
            bottom = self.rect.bottom
            self.rect.height = self.stand_height
            self.rect.bottom = bottom

    def try_jump(self, keys):
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        if jump_pressed and self.on_ground:
            self.vel.y = -self.jump_strength
            self.on_ground = False

    def try_fast_drop(self, keys):
        if keys[pygame.K_DOWN]:
            self.vel.y = max(self.vel.y, 520)

    def apply_physics(self, dt, level):
        if self.balloon_flight_timer > 0:
            self.vel.y -= self.gravity * 0.6 * dt
        else:
            self.vel.y += self.gravity * dt

        if self.dash_timer > 0:
            self.vel.x = self.facing * self.speed * 3.0
        if self.dodge_timer > 0:
            self.vel.x *= 0.4

        self.vel.y = max(min(self.vel.y, 1400), -1400)

        self.rect.x += int(self.vel.x * dt)
        self.collide_level(level, axis="x")
        # keep player inside horizontal level bounds so they can't escape
        if self.rect.left < 0:
            self.rect.left = 0
            self.vel.x = 0
        if self.rect.right > level.pixel_width:
            self.rect.right = level.pixel_width
            self.vel.x = 0

        self.rect.y += int(self.vel.y * dt)
        self.collide_level(level, axis="y")

    def collide_level(self, level, axis):
        if axis == "y":
            self.on_ground = False

        for tile in level.solid_tiles:
            if self.rect.colliderect(tile):
                if axis == "x":
                    if self.vel.x > 0:
                        self.rect.right = tile.left
                    elif self.vel.x < 0:
                        self.rect.left = tile.right
                    self.vel.x = 0
                else:
                    if self.vel.y > 0:
                        self.rect.bottom = tile.top
                        self.on_ground = True
                    elif self.vel.y < 0:
                        self.rect.top = tile.bottom
                    self.vel.y = 0

    def take_damage(self, amount):
        if amount <= 0:
            return False
        if self.invincible_timer > 0:
            return False
        self.hp = max(0, self.hp - amount)
        self.invincible_timer = 0.8
        return True

    def draw(self, surf, camera, assets=None):
        r = self.rect.move(-camera.x, -camera.y)
        if assets:
            sprite = assets.player_crawl if self.is_crawling else assets.player_stand
            if self.facing < 0:
                sprite = pygame.transform.flip(sprite, True, False)
            if self.invincible_timer > 0 and int(self.invincible_timer * 20) % 2 == 0:
                flash = sprite.copy()
                flash.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
                sprite = flash
            dest = sprite.get_rect(midbottom=r.midbottom)
            surf.blit(sprite, dest)
            return

        body_color = (40, 210, 220)
        head_color = (245, 225, 200)
        if self.invincible_timer > 0 and int(self.invincible_timer * 20) % 2 == 0:
            body_color = head_color = (255, 255, 255)
        body_rect = pygame.Rect(r.x, r.y + r.height * 0.25, r.width, r.height * 0.75)
        pygame.draw.rect(surf, body_color, body_rect, border_radius=6)
        head_radius = r.width // 2
        head_center = (r.centerx, int(r.y + head_radius))
        pygame.draw.circle(surf, head_color, head_center, head_radius)


class TrainingHazard:
    def __init__(self, kind, rect, damage, data=None):
        self.kind = kind
        self.rect = rect
        self.damage = damage
        self.data = data or {}
        self.alive = True

    def update(self, dt, level):
        if self.kind == "rolling_ball":
            vx = self.data.get("vx", 180 * self.data.get("dir", 1))
            self.data["vx"] = vx
            self.rect.x += int(vx * dt)
            if self.rect.left < 0 or self.rect.right > level.pixel_width:
                self.data["dir"] = -self.data.get("dir", 1)
                self.data["vx"] = -vx

        elif self.kind == "bouncy_ball":
            ground_y = HEIGHT - 80
            vx = self.data.get("vx", 0)
            vy = self.data.get("vy", 0)
            vy += 600 * dt
            self.rect.x += int(vx * dt)
            self.rect.y += int(vy * dt)
            if self.rect.left < 0:
                self.rect.left = 0
                vx = abs(vx) * 0.8
            if self.rect.right > level.pixel_width:
                self.rect.right = level.pixel_width
                vx = -abs(vx) * 0.8
            if self.rect.bottom >= ground_y:
                self.rect.bottom = ground_y
                vy = -abs(vy) * 0.65
            self.data["vx"] = vx
            self.data["vy"] = vy

        elif self.kind in ("juggling_pin", "squirrel", "crab"):
            vx = self.data.get("vx", 0)
            # make squirrels wander a bit more randomly
            if self.kind == "squirrel":
                if random.random() < 0.02:
                    vx = -vx or 160
                if random.random() < 0.03:
                    vx += random.uniform(-40, 40)
                vx = max(-220, min(220, vx))
                self.data["vx"] = vx
            self.rect.x += int(vx * dt)
            if self.rect.right < -120 or self.rect.left > level.pixel_width + 120:
                self.alive = False

        elif self.kind == "bird":
            base_y = self.data.setdefault("base_y", self.rect.y)
            t = self.data.get("t", 0.0) + dt
            self.data["t"] = t
            vx = self.data.get("vx", 0)
            self.rect.x += int(vx * dt)
            self.rect.y = base_y + int(40 * math.sin(t * 2.0))
            if self.rect.right < -120 or self.rect.left > level.pixel_width + 120:
                self.alive = False

        elif self.kind in ("cannonball", "coconut"):
            vx = self.data.get("vx", 0)
            vy = self.data.get("vy", 0)
            self.rect.x += int(vx * dt)
            self.rect.y += int(vy * dt)
            vy += 900 * dt
            self.data["vy"] = vy
            if self.rect.top > HEIGHT + 200:
                self.alive = False

        elif self.kind == "trapeze":
            base_y = self.data.setdefault("base_y", self.rect.y)
            t = self.data.get("t", 0.0) + dt
            self.data["t"] = t
            self.rect.y = base_y + int(30 * math.sin(t * 2.5))

        elif self.kind in ("beach_ball", "soccer_ball"):
            ground_y = HEIGHT - 80
            vx = self.data.get("vx", 180 * self.data.get("dir", 1))
            self.data["vx"] = vx
            self.rect.x += int(vx * dt)
            self.rect.bottom = ground_y
            if self.rect.left < 0 or self.rect.right > level.pixel_width:
                self.data["dir"] = -self.data.get("dir", 1)
                self.data["vx"] = -vx
            if self.kind == "beach_ball":
                fuse = self.data.get("fuse", 14.0) - dt
                self.data["fuse"] = fuse
                if fuse <= 0:
                    self.data["explode"] = True

        elif self.kind == "falling_balloon":
            anchor_y = self.data.setdefault("anchor_y", self.rect.centery)
            t = self.data.get("t", 0.0) + dt
            self.data["t"] = t
            self.rect.centery = anchor_y + int(26 * math.sin(t * 2.2)) + int(8 * math.sin(t * 5.3))
            vx = self.data.get("vx", 58 * self.data.get("dir", 1))
            self.rect.x += int(vx * dt)
            if self.rect.left < 40 or self.rect.right > level.pixel_width - 40:
                self.data["dir"] = -self.data.get("dir", 1)
                self.data["vx"] = abs(vx) * self.data["dir"]

        elif self.kind == "burrow_crab":
            if not self.data.get("emerged", False):
                vy = self.data.get("vy", -120)
                self.rect.y += int(vy * dt)
                ground_y = HEIGHT - 80
                if self.rect.bottom <= ground_y:
                    self.data["emerged"] = True
                    self.data["vy"] = 0
                    self.rect.bottom = ground_y
                    self.data["vx"] = 190 * self.data.get("dir", 1)
            else:
                vx = self.data.get("vx", 0)
                self.rect.x += int(vx * dt)
            if self.rect.right < -120 or self.rect.left > level.pixel_width + 120:
                self.alive = False

        # puddle / quicksand are static, handled through collision only

    def draw(self, surf, camera, assets=None):
        r = self.rect.move(-camera.x, -camera.y)
        if assets:
            sprite = assets.hazard_sprite(self.kind, r.width, r.height)
            if sprite is None and self.kind == "falling_balloon":
                sprite = pygame.transform.smoothscale(assets.balloon, (r.width, r.height))
            if sprite is not None:
                surf.blit(sprite, r.topleft)
                return

        if self.kind == "rolling_ball":
            pygame.draw.circle(surf, (230, 60, 60), r.center, r.width // 2)
        elif self.kind == "bouncy_ball":
            pygame.draw.circle(surf, (255, 140, 50), r.center, r.width // 2)
            pygame.draw.circle(surf, (255, 180, 80), r.center, max(1, r.width // 2 - 3))
        elif self.kind == "cannonball":
            pygame.draw.circle(surf, (150, 150, 150), r.center, r.width // 2)
        elif self.kind == "coconut":
            pygame.draw.circle(surf, (150, 110, 60), r.center, r.width // 2)
        elif self.kind in ("juggling_pin", "trapeze"):
            pygame.draw.rect(surf, (250, 250, 120), r, border_radius=3)
        elif self.kind == "bird":
            pygame.draw.ellipse(surf, (180, 200, 230), r)
            pygame.draw.ellipse(surf, (140, 160, 200), r.inflate(-4, -4))
        elif self.kind == "squirrel":
            pygame.draw.rect(surf, (140, 90, 50), r, border_radius=4)
            pygame.draw.rect(surf, (100, 65, 35), r.inflate(-6, -4), border_radius=2)
        elif self.kind == "beach_ball":
            cx, cy = r.centerx, r.centery
            rad = min(r.width, r.height) // 2
            pygame.draw.circle(surf, (255, 200, 100), (cx, cy), rad)
            pygame.draw.circle(surf, (255, 100, 80), (cx, cy), rad - 4, 2)
            pygame.draw.arc(surf, (255, 255, 255), r, 0, math.pi, 2)
        elif self.kind == "soccer_ball":
            cx, cy = r.center
            rad = min(r.width, r.height) // 2 - 2
            pygame.draw.circle(surf, (250, 250, 250), (cx, cy), rad)
            pygame.draw.circle(surf, (20, 20, 20), (cx, cy), rad, 2)
            pygame.draw.polygon(
                surf,
                (20, 20, 20),
                [
                    (cx, cy - rad // 2),
                    (cx - rad // 3, cy - rad // 6),
                    (cx - rad // 5, cy + rad // 3),
                    (cx + rad // 5, cy + rad // 3),
                    (cx + rad // 3, cy - rad // 6),
                ],
            )
        elif self.kind == "falling_balloon":
            cx = r.centerx
            body = pygame.Rect(cx - 14, r.y + 4, 28, 34)
            pygame.draw.ellipse(surf, (255, 70, 150), body)
            pygame.draw.ellipse(surf, (255, 150, 200), (cx - 8, r.y + 10, 14, 12))
            pygame.draw.polygon(surf, (255, 70, 150), [(cx - 5, body.bottom), (cx + 5, body.bottom), (cx, body.bottom + 6)])
            pygame.draw.line(surf, (220, 220, 220), (cx, body.bottom + 6), (cx, r.bottom - 2), 2)
        elif self.kind in ("crab", "burrow_crab"):
            pygame.draw.rect(surf, (200, 120, 80), r, border_radius=3)
        elif self.kind == "laser":
            pygame.draw.rect(surf, (255, 60, 80), r)
            pygame.draw.rect(surf, (255, 150, 150), r.inflate(-2, 0))
        elif self.kind == "puddle":
            pygame.draw.rect(surf, (90, 70, 40), r)
        elif self.kind == "quicksand":
            pygame.draw.rect(surf, (220, 200, 120), r)


class TrainingReward:
    def __init__(self, kind, rect, value=10):
        self.kind = kind
        self.rect = rect
        self.value = value
        self.alive = True
        self.t = 0.0
        self.base_y = rect.y

    def update(self, dt):
        self.t += dt
        self.rect.y = self.base_y + int(math.sin(self.t * 2.2) * 14)

    def draw(self, surf, camera, assets=None):
        r = self.rect.move(-camera.x, -camera.y)
        if assets:
            sprite = assets.reward_sprite(self.kind, r.width, r.height)
            if sprite is not None:
                surf.blit(sprite, r.topleft)
                return
        if self.kind == "coin":
            pygame.draw.circle(surf, (255, 210, 50), r.center, r.width // 2)
            pygame.draw.circle(surf, (220, 170, 30), r.center, r.width // 2, 2)
            pygame.draw.rect(surf, (200, 150, 20), (r.centerx - 2, r.y + 6, 4, r.height - 12))
        elif self.kind == "ice_cream":
            pygame.draw.rect(surf, (160, 110, 70), (r.centerx - 4, r.bottom - 14, 8, 14), border_radius=2)
            pygame.draw.circle(surf, (255, 180, 210), (r.centerx, r.y + 12), 11)
            pygame.draw.circle(surf, (255, 240, 250), (r.centerx - 5, r.y + 8), 5)
        elif self.kind == "seashell":
            pygame.draw.ellipse(surf, (255, 230, 210), r)
            pygame.draw.arc(surf, (240, 190, 170), r.inflate(-4, -6), 0.4, math.pi - 0.4, 3)
        else:
            pygame.draw.rect(surf, (180, 250, 255), r, border_radius=6)


class TrainingLevel:
    def __init__(self, scene_index, base_damage, assets=None):
        self.scene_index = scene_index
        self.base_damage = base_damage
        self.assets = assets

        self.tile_size = 48
        self.solid_tiles = []
        self.hazards = []
        self.rewards = []
        self.jump_pads = []
        self.moving_platforms = []

        self.camera = pygame.Vector2(0, 0)
        self.time = 0.0

        self.pixel_width = level_pixel_width(scene_index)
        self.bg_color = (10, 10, 25)

        self.snowflakes = []
        self.rain = []
        self.clouds = []
        self.thunder_flash = 0.0
        self.wind_particles = []

        self._build_common_layout()
        if scene_index == SCENE_CIRCUS:
            self._build_circus()
        elif scene_index == SCENE_PARK:
            self._build_park()
        else:
            self._build_beach()
        self._extend_scrolling_terrain()

    def _build_common_layout(self):
        ground_y = HEIGHT - 80
        for x in range(0, self.pixel_width, self.tile_size):
            self.solid_tiles.append(pygame.Rect(x, ground_y, self.tile_size, self.tile_size))

    def _tile_platform_run(self, start_tile, count, y):
        for i in range(count):
            x = (start_tile + i) * self.tile_size
            if x + self.tile_size > self.pixel_width:
                break
            self.solid_tiles.append(pygame.Rect(x, y, self.tile_size, self.tile_size))

    def _extend_scrolling_terrain(self):
        chunk_tiles = 24
        max_tile = self.pixel_width // self.tile_size

        if self.scene_index == SCENE_CIRCUS:
            platform_y = HEIGHT - 200
            for chunk_start in range(0, max_tile, chunk_tiles):
                if chunk_start < 12:
                    continue
                self._tile_platform_run(chunk_start + 4, 5, platform_y)
                if chunk_start % 48 == 0:
                    tx = (chunk_start + 10) * self.tile_size
                    if tx < self.pixel_width - 100:
                        self.jump_pads.append(pygame.Rect(tx, HEIGHT - 120, 40, 16))
                if chunk_start % 36 == 12:
                    tx = (chunk_start + 8) * self.tile_size
                    ty = HEIGHT - 260
                    if tx < self.pixel_width - 90:
                        self.hazards.append(
                            TrainingHazard(
                                "trapeze",
                                pygame.Rect(tx, ty, 90, 16),
                                self.base_damage,
                                {"base_y": ty},
                            )
                        )
                if chunk_start % 42 == 6:
                    rx = (chunk_start + 6) * self.tile_size
                    if rx < self.pixel_width - 60:
                        self._add_reward(rx, HEIGHT - 200 - REWARD_SIZES["coin"][1])
        elif self.scene_index == SCENE_PARK:
            mid_y = HEIGHT - 170
            for chunk_start in range(0, max_tile, chunk_tiles):
                if chunk_start < 8:
                    continue
                self._tile_platform_run(chunk_start + 2, 4, mid_y)
                self._tile_platform_run(chunk_start + 10, 3, mid_y - 24)
                if chunk_start % 40 == 0:
                    px = (chunk_start + 5) * self.tile_size
                    if px < self.pixel_width - 120:
                        self.hazards.append(
                            TrainingHazard("puddle", pygame.Rect(px, HEIGHT - 60, 100, 20), 0)
                        )
                if chunk_start % 50 == 10:
                    bx = (chunk_start + 7) * self.tile_size
                    if bx < self.pixel_width - 40:
                        self._add_floating_balloon(bx)
                if chunk_start % 44 == 8:
                    sx = (chunk_start + 4) * self.tile_size
                    if sx < self.pixel_width - 60:
                        d = random.choice([-1, 1])
                        self.hazards.append(
                            TrainingHazard(
                                "soccer_ball",
                                pygame.Rect(sx, HEIGHT - 80 - SOCCER_H, SOCCER_W, SOCCER_H),
                                self.base_damage,
                                {"dir": d, "vx": 200 * d},
                            )
                        )
                if chunk_start % 38 == 14:
                    rx = (chunk_start + 3) * self.tile_size
                    if rx < self.pixel_width - 60:
                        self._add_reward(rx, HEIGHT - 190 - REWARD_SIZES["ice_cream"][1])
        else:
            laser_ys = [HEIGHT - 115, HEIGHT - 175, HEIGHT - 235]
            for chunk_start in range(0, max_tile, chunk_tiles):
                if chunk_start % 30 == 0:
                    lx = chunk_start * self.tile_size + 60
                    if lx < self.pixel_width - 120:
                        ly = random.choice(laser_ys)
                        self.hazards.append(
                            TrainingHazard("laser", pygame.Rect(lx, ly, 90, 6), 3)
                        )
                if chunk_start % 45 == 15:
                    qx = chunk_start * self.tile_size + 80
                    if qx < self.pixel_width - 140:
                        self.hazards.append(
                            TrainingHazard("quicksand", pygame.Rect(qx, HEIGHT - 60, 120, 22), 0)
                        )
                if chunk_start % 40 == 20:
                    rx = (chunk_start + 5) * self.tile_size
                    if rx < self.pixel_width - 60:
                        self._add_reward(rx, HEIGHT - 160 - REWARD_SIZES["seashell"][1])

    def _build_circus(self):
        self.bg_color = (25, 5, 40)
        platform_y = HEIGHT - 200
        for i in range(6, 11):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, platform_y, self.tile_size, self.tile_size)
            )

        # moving step platforms near the start of the level
        step_specs = [
            (12 * self.tile_size, HEIGHT - 220, 30, 2.0),
            (13 * self.tile_size, HEIGHT - 250, 40, 2.2),
            (14 * self.tile_size, HEIGHT - 280, 50, 2.4),
        ]
        for x, y, amp, speed in step_specs:
            rect = pygame.Rect(x, y, self.tile_size, self.tile_size)
            self.solid_tiles.append(rect)
            self.moving_platforms.append(
                {
                    "rect": rect,
                    "base_y": y,
                    "amp": amp,
                    "speed": speed,
                    "phase": random.uniform(0, math.tau),
                }
            )

        ball_rect = pygame.Rect(80, HEIGHT - 120, 40, 40)
        self.hazards.append(
            TrainingHazard(
                "rolling_ball",
                ball_rect,
                self.base_damage,
                {"dir": 1, "vx": 200},
            )
        )

        # Many orange bouncy balls (low damage, actively bouncing up and down)
        bounce_damage = max(1, self.base_damage // 2)
        for i in range(18):
            x = random.randint(120, self.pixel_width - 120)
            y = HEIGHT - 80 - 28
            rect = pygame.Rect(x, y, 28, 28)
            vx = random.uniform(-100, 100)
            vy = random.uniform(-320, -160)
            self.hazards.append(
                TrainingHazard(
                    "bouncy_ball",
                    rect,
                    bounce_damage,
                    {"vx": vx, "vy": vy},
                )
            )

        self.jump_pads.append(pygame.Rect(260, HEIGHT - 120, 40, 16))
        self.jump_pads.append(pygame.Rect(420, HEIGHT - 120, 40, 16))
        self.jump_pads.append(pygame.Rect(580, HEIGHT - 120, 40, 16))
        self.jump_pads.append(pygame.Rect(700, HEIGHT - 120, 40, 16))
        self.jump_pads.append(pygame.Rect(880, HEIGHT - 120, 40, 16))
        self.jump_pads.append(pygame.Rect(1040, HEIGHT - 120, 40, 16))

        trapeze_rect = pygame.Rect(520, HEIGHT - 260, 90, 16)
        self.hazards.append(
            TrainingHazard(
                "trapeze",
                trapeze_rect,
                self.base_damage,
                {"base_y": trapeze_rect.y},
            )
        )
        trapeze3_rect = pygame.Rect(360, HEIGHT - 240, 80, 14)
        self.hazards.append(
            TrainingHazard("trapeze", trapeze3_rect, self.base_damage, {"base_y": trapeze3_rect.y})
        )
        trapeze4_rect = pygame.Rect(760, HEIGHT - 270, 85, 14)
        self.hazards.append(
            TrainingHazard("trapeze", trapeze4_rect, self.base_damage, {"base_y": trapeze4_rect.y})
        )
        trapeze5_rect = pygame.Rect(1100, HEIGHT - 250, 80, 14)
        self.hazards.append(
            TrainingHazard("trapeze", trapeze5_rect, self.base_damage, {"base_y": trapeze5_rect.y})
        )

        # End-of-terrain obstacles (right side of level)
        end_platform_y = HEIGHT - 200
        for i in range(26, 31):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, end_platform_y, self.tile_size, self.tile_size)
            )
        high_platform_y = HEIGHT - 260
        for i in range(33, 38):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, high_platform_y, self.tile_size, self.tile_size)
            )
        ball2_rect = pygame.Rect(1400, HEIGHT - 120, 40, 40)
        self.hazards.append(
            TrainingHazard(
                "rolling_ball",
                ball2_rect,
                self.base_damage,
                {"dir": -1, "vx": -220},
            )
        )
        self.jump_pads.append(pygame.Rect(1360, HEIGHT - 120, 40, 16))
        self.jump_pads.append(pygame.Rect(1520, HEIGHT - 120, 40, 16))
        self.jump_pads.append(pygame.Rect(1760, HEIGHT - 120, 40, 16))
        trapeze2_rect = pygame.Rect(1680, HEIGHT - 260, 90, 16)
        self.hazards.append(
            TrainingHazard(
                "trapeze",
                trapeze2_rect,
                self.base_damage,
                {"base_y": trapeze2_rect.y},
            )
        )

        for _ in range(80):
            self.snowflakes.append({
                "x": random.randint(0, self.pixel_width),
                "y": random.randint(-HEIGHT, HEIGHT),
                "speed": random.uniform(60, 140),
                "size": random.randint(1, 3),
            })
        self._scatter_rewards(200, 210)

    def _add_reward(self, x, y=None):
        kind = SCENE_REWARD_KIND[self.scene_index]
        w, h = REWARD_SIZES[kind]
        if y is None:
            y = random.randint(HEIGHT - 300, HEIGHT - 130) - h
        self.rewards.append(TrainingReward(kind, pygame.Rect(int(x), int(y), w, h), 10))

    def _scatter_rewards(self, start_x=180, spacing=200):
        x = start_x
        while x < self.pixel_width - 80:
            heights = [HEIGHT - 130, HEIGHT - 180, HEIGHT - 240, HEIGHT - 300]
            self._add_reward(x + random.randint(-35, 35), random.choice(heights) - REWARD_SIZES[SCENE_REWARD_KIND[self.scene_index]][1])
            x += spacing + random.randint(-40, 40)

    def _add_floating_balloon(self, x):
        anchor_y = random.randint(HEIGHT - 340, HEIGHT - 150)
        d = random.choice([-1, 1])
        self.hazards.append(
            TrainingHazard(
                "falling_balloon",
                pygame.Rect(x, anchor_y - BALLOON_H // 2, BALLOON_W, BALLOON_H),
                max(1, self.base_damage // 2),
                {
                    "dir": d,
                    "anchor_y": anchor_y,
                    "vx": random.randint(48, 78) * d,
                },
            )
        )

    def _build_park(self):
        self.bg_color = (15, 70, 40)
        mid_y = HEIGHT - 170
        for i in range(3, 7):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, mid_y, self.tile_size, self.tile_size)
            )
        for i in range(12, 16):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, mid_y + 30, self.tile_size, self.tile_size)
            )
        for i in range(20, 25):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, mid_y - 20, self.tile_size, self.tile_size)
            )
        for i in range(28, 33):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, mid_y + 20, self.tile_size, self.tile_size)
            )
        for i in range(35, 39):
            self.solid_tiles.append(
                pygame.Rect(i * self.tile_size, mid_y - 30, self.tile_size, self.tile_size)
            )

        puddle1 = pygame.Rect(260, HEIGHT - 60, 100, 20)
        puddle2 = pygame.Rect(450, HEIGHT - 60, 90, 20)
        puddle3 = pygame.Rect(650, HEIGHT - 60, 120, 20)
        puddle4 = pygame.Rect(820, HEIGHT - 60, 100, 20)
        puddle5 = pygame.Rect(1050, HEIGHT - 60, 110, 20)
        puddle6 = pygame.Rect(1280, HEIGHT - 60, 95, 20)
        puddle7 = pygame.Rect(1520, HEIGHT - 60, 100, 20)
        puddle8 = pygame.Rect(1680, HEIGHT - 60, 110, 20)
        puddle9 = pygame.Rect(1820, HEIGHT - 60, 90, 20)
        for rect in (puddle1, puddle2, puddle3, puddle4, puddle5, puddle6, puddle7, puddle8, puddle9):
            self.hazards.append(TrainingHazard("puddle", rect, 0))

        for x in range(160, self.pixel_width, 240):
            self._add_floating_balloon(x + random.randint(-50, 50))
        for x in range(220, self.pixel_width, 340):
            d = random.choice([-1, 1])
            self.hazards.append(
                TrainingHazard(
                    "soccer_ball",
                    pygame.Rect(x, HEIGHT - 80 - SOCCER_H, SOCCER_W, SOCCER_H),
                    self.base_damage,
                    {"dir": d, "vx": random.randint(175, 235) * d},
                )
            )

        for _ in range(120):
            self.rain.append({
                "x": random.randint(-100, self.pixel_width + 100),
                "y": random.randint(-HEIGHT * 2, HEIGHT),
                "len": random.randint(8, 18),
                "speed": random.uniform(280, 450),
            })
        for _ in range(8):
            self.clouds.append({
                "x": random.randint(0, self.pixel_width),
                "y": random.randint(20, 120),
                "w": random.randint(80, 180),
                "h": random.randint(30, 70),
            })
        self._scatter_rewards(180, 220)

    def _build_beach(self):
        self.bg_color = (20, 150, 190)

        # Red thin laser bars (damage 3, destroyed on player touch)
        laser_height = 6
        laser_damage = 3
        laser_y_positions = [HEIGHT - 115, HEIGHT - 175, HEIGHT - 235, HEIGHT - 295]
        for row, ly in enumerate(laser_y_positions):
            for col in range(8 + row * 2):
                x = 80 + col * 140 + random.randint(-30, 30)
                x = max(40, min(self.pixel_width - 120, x))
                w = random.randint(70, 130)
                if x + w > self.pixel_width - 40:
                    w = self.pixel_width - 40 - x
                if w < 40:
                    continue
                rect = pygame.Rect(x, ly + random.randint(-15, 15), w, laser_height)
                self.hazards.append(TrainingHazard("laser", rect, laser_damage))

        quick1 = pygame.Rect(180, HEIGHT - 60, 120, 22)
        quick2 = pygame.Rect(620, HEIGHT - 60, 140, 22)
        self.hazards.append(TrainingHazard("quicksand", quick1, 0))
        self.hazards.append(TrainingHazard("quicksand", quick2, 0))

        ground_ball_y = HEIGHT - 80 - 48
        for x in range(300, self.pixel_width, 350):
            side = 1 if (x // 350) % 2 == 0 else -1
            size = random.choice([48, 56, 64])
            self.hazards.append(
                TrainingHazard(
                    "beach_ball",
                    pygame.Rect(x, ground_ball_y - (64 - size), size, size),
                    12,
                    {"dir": side, "vx": 170 * side, "fuse": 20.0},
                )
            )

        for _ in range(6):
            self.clouds.append({
                "x": random.randint(0, self.pixel_width),
                "y": random.randint(30, 100),
                "w": random.randint(100, 200),
                "h": random.randint(40, 80),
            })
        for _ in range(50):
            self.wind_particles.append({
                "x": random.randint(0, self.pixel_width),
                "y": random.randint(0, HEIGHT),
                "dx": random.uniform(-2, -0.5),
                "size": random.randint(1, 3),
            })
        self._scatter_rewards(220, 230)

    def update(self, dt, player, game):
        self.time += dt

        # animate moving step platforms (level 1 circus)
        for plat in self.moving_platforms:
            base_y = plat["base_y"]
            amp = plat["amp"]
            speed = plat["speed"]
            phase = plat["phase"]
            plat["rect"].y = base_y + int(amp * math.sin(self.time * speed + phase))

        if self.scene_index == SCENE_CIRCUS:
            for s in self.snowflakes:
                s["y"] += s["speed"] * dt
                if s["y"] > HEIGHT + 20:
                    s["y"] = -10
                    s["x"] = random.randint(0, max(1, self.pixel_width))
        elif self.scene_index == SCENE_PARK:
            for r in self.rain:
                r["y"] += r["speed"] * dt
                if r["y"] > HEIGHT + 30:
                    r["y"] = random.uniform(-HEIGHT, 0)
                    r["x"] = random.randint(-50, self.pixel_width + 50)
            self.thunder_flash = max(0, self.thunder_flash - dt * 4)
            if self.thunder_flash <= 0 and random.random() < 0.008:
                self.thunder_flash = 0.25
        elif self.scene_index == SCENE_BEACH:
            for w in self.wind_particles:
                w["x"] += w["dx"] * 60 * dt
                if w["x"] < -20:
                    w["x"] = self.pixel_width + 20
                    w["y"] = random.randint(0, HEIGHT)

        if self.scene_index == SCENE_CIRCUS:
            self._update_circus(dt, player)
        elif self.scene_index == SCENE_PARK:
            self._update_park(dt, player)
        else:
            self._update_beach(dt, player)

        for h in self.hazards:
            h.update(dt, self)
        for h in self.hazards:
            if h.kind == "beach_ball" and h.data.get("explode"):
                game.time_left = max(0, game.time_left - 12)
                h.alive = False
        self.hazards = [h for h in self.hazards if h.alive]

        for r in self.rewards:
            r.update(dt)
            if r.alive and r.rect.colliderect(player.rect):
                r.alive = False
                game.score += r.value
                game.reward_counts[r.kind] = game.reward_counts.get(r.kind, 0) + 1
                game.level_reward_count += 1
                if random.random() < 0.55:
                    lines = {
                        "coin": [
                            "Coin secured. The circus accountant nods approvingly.",
                            "Shiny. Probably not chocolate inside.",
                        ],
                        "ice_cream": [
                            "Ice cream acquired. Brain freeze is optional.",
                            "Sweet loot. Don't drop it in a puddle.",
                        ],
                        "seashell": [
                            "Shell collected. The ocean wants it back eventually.",
                            "Seashell secured. You hear a tiny wave cheer.",
                        ],
                    }
                    game.narrator_say(random.choice(lines.get(r.kind, ["Reward collected."])))
        self.rewards = [r for r in self.rewards if r.alive]

        for h in self.hazards:
            if not h.alive:
                continue

            if h.kind in ("puddle", "quicksand"):
                if player.rect.colliderect(h.rect):
                    player.vel.x *= 0.4
                    if h.kind == "quicksand":
                        player.vel.y *= 0.6
                continue

            if not h.rect.colliderect(player.rect):
                continue

            if h.kind == "trapeze" and (player.is_crawling or player.dodge_timer > 0):
                continue

            if h.kind == "beach_ball":
                if player.take_damage(h.damage):
                    game.on_player_hit("beach_ball")
                game.time_left = max(0, game.time_left - 12)
                h.alive = False
                continue

            if player.take_damage(h.damage):
                game.on_player_hit(h.kind)

            if h.kind not in (
                "rolling_ball",
                "bouncy_ball",
                "trapeze",
                "puddle",
                "quicksand",
                "soccer_ball",
                "beach_ball",
                "falling_balloon",
            ):
                h.alive = False

        if self.scene_index == SCENE_CIRCUS:
            for pad in self.jump_pads:
                if player.rect.colliderect(pad) and player.vel.y > 0:
                    player.vel.y = -player.jump_strength * 1.25

    def _update_circus(self, dt, player):
        if random.random() < 0.02:
            side = random.choice([-1, 1])
            y = player.rect.centery - random.randint(-40, 40)
            x = -60 if side == -1 else self.pixel_width + 60
            vx = 260 * side
            rect = pygame.Rect(x, y, 18, 36)
            self.hazards.append(
                TrainingHazard("juggling_pin", rect, self.base_damage, {"vx": vx})
            )

        if random.random() < 0.005:
            side = random.choice([-1, 1])
            x = 80 if side == 1 else self.pixel_width - 80
            y = HEIGHT - 120
            vx = 180 * side
            vy = -450
            rect = pygame.Rect(x, y - 40, 32, 32)
            self.hazards.append(
                TrainingHazard(
                    "cannonball",
                    rect,
                    self.base_damage,
                    {"vx": vx, "vy": vy},
                )
            )

    def _update_park(self, dt, player):
        if random.random() < 0.012:
            side = random.choice([-1, 1])
            x = -80 if side == 1 else self.pixel_width + 80
            y = HEIGHT - 120
            vx = 160 * side
            rect = pygame.Rect(x, y - 24, 40, 24)
            self.hazards.append(
                TrainingHazard("squirrel", rect, self.base_damage, {"vx": vx})
            )

        if random.random() < 0.012:
            side = random.choice([-1, 1])
            x = -80 if side == 1 else self.pixel_width + 80
            y = HEIGHT - 260
            vx = 200 * side
            rect = pygame.Rect(x, y, 40, 22)
            self.hazards.append(TrainingHazard("bird", rect, self.base_damage, {"vx": vx}))

        if random.random() < 0.02:
            x = random.randint(80, max(120, self.pixel_width - 80))
            self._add_floating_balloon(x)

        if random.random() < 0.016:
            side = random.choice([-1, 1])
            x = -70 if side > 0 else self.pixel_width + 30
            self.hazards.append(
                TrainingHazard(
                    "soccer_ball",
                    pygame.Rect(x, HEIGHT - 80 - SOCCER_H, SOCCER_W, SOCCER_H),
                    self.base_damage,
                    {"dir": side, "vx": 210 * side},
                )
            )

    def _update_beach(self, dt, player):
        if random.random() < 0.012:
            side = random.choice([-1, 1])
            x = -80 if side == 1 else self.pixel_width + 80
            y = HEIGHT - 120
            vx = 190 * side
            rect = pygame.Rect(x, y - 26, 42, 26)
            self.hazards.append(TrainingHazard("crab", rect, self.base_damage, {"vx": vx}))

        if random.random() < 0.035:
            side = random.choice([-1, 1])
            x = random.randint(100, self.pixel_width - 100)
            y = HEIGHT - 40
            rect = pygame.Rect(x, y, 36, 24)
            self.hazards.append(
                TrainingHazard(
                    "burrow_crab",
                    rect,
                    3,
                    {"dir": side, "vy": -120, "emerged": False},
                )
            )

        if random.random() < 0.022:
            side = random.choice([-1, 1])
            x = -90 if side > 0 else self.pixel_width - 74
            size = random.choice([48, 56, 64])
            self.hazards.append(
                TrainingHazard(
                    "beach_ball",
                    pygame.Rect(x, HEIGHT - 80 - size, size, size),
                    12,
                    {"dir": side, "vx": 175 * side, "fuse": 18.0},
                )
            )

        if random.random() < 0.012:
            x = player.rect.centerx + random.randint(-140, 140)
            x = max(40, min(self.pixel_width - 40, x))
            y = -40
            rect = pygame.Rect(x, y, 26, 26)
            self.hazards.append(
                TrainingHazard(
                    "coconut",
                    rect,
                    self.base_damage,
                    {"vx": 0, "vy": 0},
                )
            )

    def update_camera(self, player):
        target_x = player.rect.centerx - WIDTH / 2
        target_x = max(0, min(target_x, self.pixel_width - WIDTH))
        self.camera.x += (target_x - self.camera.x) * 0.1
        self.camera.y = 0

    def draw(self, surf):
        cam = self.camera
        if self.assets:
            self.assets.draw_background(surf, self.scene_index, cam.x)
        else:
            surf.fill(self.bg_color)

        if self.scene_index == SCENE_CIRCUS:
            for s in self.snowflakes:
                sx = int(s["x"] - cam.x)
                if -10 < sx < WIDTH + 10:
                    pygame.draw.circle(surf, (255, 255, 255), (sx, int(s["y"])), s["size"])
        elif self.scene_index == SCENE_PARK:
            for c in self.clouds:
                cx = int(c["x"] - cam.x)
                if -c["w"] < cx < WIDTH + c["w"]:
                    cr = pygame.Rect(cx, c["y"], c["w"], c["h"])
                    pygame.draw.ellipse(surf, (90, 95, 110), cr)
            for r in self.rain:
                rx = int(r["x"] - cam.x)
                if -20 < rx < WIDTH + 20:
                    pygame.draw.line(surf, (180, 200, 230), (rx, int(r["y"])),
                                    (rx + 2, int(r["y"] + r["len"])), 1)
        elif self.scene_index == SCENE_BEACH:
            sun_x = int(0.85 * WIDTH)
            sun_y = 70
            pygame.draw.circle(surf, (255, 250, 200), (sun_x, sun_y), 55)
            pygame.draw.circle(surf, (255, 230, 150), (sun_x, sun_y), 45)
            for c in self.clouds:
                cx = int(c["x"] - cam.x)
                if -c["w"] < cx < WIDTH + c["w"]:
                    cr = pygame.Rect(cx, c["y"], c["w"], c["h"])
                    pygame.draw.ellipse(surf, (255, 255, 255), cr)
                    pygame.draw.ellipse(surf, (240, 248, 255), cr.inflate(-8, -4))
            for w in self.wind_particles:
                wx = int(w["x"] - cam.x)
                if -10 < wx < WIDTH + 10:
                    pygame.draw.circle(surf, (255, 255, 255), (wx, int(w["y"])), w["size"])

        tile_sprite = None
        if self.assets:
            tile_sprite = self.assets.tiles[self.scene_index]

        for tile in self.solid_tiles:
            r = tile.move(-cam.x, -cam.y)
            if r.right < -TILE or r.left > WIDTH + TILE:
                continue
            if tile_sprite and r.y < HEIGHT - 40:
                surf.blit(tile_sprite, r.topleft)
            else:
                pygame.draw.rect(surf, (120, 130, 210), r)

        if self.scene_index == SCENE_CIRCUS:
            for pad in self.jump_pads:
                r = pad.move(-cam.x, -cam.y)
                if r.right < 0 or r.left > WIDTH:
                    continue
                if self.assets:
                    surf.blit(self.assets.jump_pad, r.topleft)
                else:
                    pygame.draw.rect(surf, (120, 250, 120), r, border_radius=6)

        for h in self.hazards:
            hr = h.rect.move(-cam.x, -cam.y)
            if hr.right < -80 or hr.left > WIDTH + 80:
                continue
            h.draw(surf, cam, self.assets)
        for r in self.rewards:
            rr = r.rect.move(-cam.x, -cam.y)
            if rr.right < 0 or rr.left > WIDTH:
                continue
            r.draw(surf, cam, self.assets)

        if self.scene_index == SCENE_PARK and self.thunder_flash > 0:
            flash = pygame.Surface((WIDTH, HEIGHT))
            flash.fill((255, 255, 255))
            flash.set_alpha(int(self.thunder_flash * 120))
            surf.blit(flash, (0, 0))


class TrainingUI:
    def __init__(self, screen, assets=None):
        self.font = pygame.font.SysFont("consolas", 20)
        self.big_font = pygame.font.SysFont("consolas", 48, bold=True)
        self.message = ""
        self.message_timer = 0.0
        self.message_source = "NARRATOR"
        self.screen = screen
        self.assets = assets

    def show_message(self, text, source="NARRATOR", duration=8.0):
        self.message = text
        self.message_source = source
        self.message_timer = duration

    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""

    def draw_title(self):
        t = pygame.time.get_ticks() * 0.001
        if self.assets:
            self.screen.blit(self.assets.title_bg, (0, 0))
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 5, 30, 140))
            self.screen.blit(overlay, (0, 0))
        else:
            self.screen.fill((15, 5, 35))
        for i in range(0, WIDTH + 200, 80):
            for j in range(0, HEIGHT + 200, 80):
                dx = int(8 * math.sin(t + i * 0.02) * math.cos(j * 0.02))
                dy = int(8 * math.cos(t * 0.7 + j * 0.02))
                pygame.draw.circle(self.screen, (80, 30, 120), (i + dx, j + dy), 3)
                pygame.draw.circle(self.screen, (200, 80, 255), (i + dx + 20, j + dy + 15), 2)
        pygame.draw.rect(self.screen, (220, 50, 80), (0, 0, WIDTH, 8))
        pygame.draw.rect(self.screen, (255, 200, 50), (0, 8, WIDTH, 6))
        pygame.draw.rect(self.screen, (255, 255, 255), (0, 14, WIDTH, 4))
        pygame.draw.rect(self.screen, (255, 200, 50), (0, HEIGHT - 14, WIDTH, 6))
        pygame.draw.rect(self.screen, (220, 50, 80), (0, HEIGHT - 8, WIDTH, 8))
        title = self.big_font.render("GLITCH TRAINING PROGRAM", True, (255, 230, 80))
        title2 = self.big_font.render("GLITCH TRAINING PROGRAM", True, (255, 80, 120))
        self.screen.blit(title2, title2.get_rect(center=(WIDTH // 2 + 2, HEIGHT // 2 - 98)))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100)))
        intro = self.big_font.render("Do you have what it takes?", True, (255, 255, 255))
        intro2 = self.font.render("Let's find out.", True, (255, 220, 150))
        self.screen.blit(intro, intro.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 25)))
        self.screen.blit(intro2, intro2.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))
        hint = self.font.render(
            "Press any key  |  Space/W jump  A/D move  Down fast-fall  C crawl  R dash  S dodge  E tips  P pause",
            True,
            (200, 180, 255),
        )
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 95)))
        pygame.draw.circle(self.screen, (255, 200, 50), (80, 80), 40, 3)
        pygame.draw.circle(self.screen, (255, 80, 120), (WIDTH - 80, 80), 40, 3)
        pygame.draw.circle(self.screen, (255, 200, 50), (80, HEIGHT - 80), 40, 3)
        pygame.draw.circle(self.screen, (255, 80, 120), (WIDTH - 80, HEIGHT - 80), 40, 3)

    def draw_reward_panel(self, reward_counts, level_reward_count, scene_index):
        panel_w, panel_h = 200, 108
        px = WIDTH - panel_w - 14
        py = 10
        box = pygame.Rect(px, py, panel_w, panel_h)
        pygame.draw.rect(self.screen, (12, 12, 32), box, border_radius=8)
        pygame.draw.rect(self.screen, (80, 90, 150), box, 2, border_radius=8)
        title = self.font.render("REWARDS", True, (255, 230, 140))
        self.screen.blit(title, (px + 12, py + 8))
        y = py + 32
        for kind in SCENE_REWARD_KIND:
            label = REWARD_LABELS[kind]
            count = reward_counts.get(kind, 0)
            icon = None
            if self.assets:
                icon = self.assets.reward_sprite(kind, 22, 22)
            if icon:
                self.screen.blit(icon, (px + 12, y - 2))
            else:
                pygame.draw.circle(self.screen, (200, 200, 220), (px + 22, y + 8), 8)
            col = (255, 255, 180) if SCENE_REWARD_KIND[scene_index] == kind else (210, 215, 240)
            txt = self.font.render(f"{label}: {count}", True, col)
            self.screen.blit(txt, (px + 40, y))
            y += 22
        cur = REWARD_LABELS[SCENE_REWARD_KIND[scene_index]]
        lvl = self.font.render(f"This level — {cur}: {level_reward_count}", True, (160, 255, 200))
        self.screen.blit(lvl, (px + 10, py + panel_h - 24))

    def draw_hud(
        self,
        player_hp,
        max_hp,
        time_left,
        level_duration,
        scene_index,
        score,
        reward_counts,
        level_reward_count,
        hit_flash=0.0,
        obstacle_flash=0.0,
    ):
        bar_w, bar_h = 300, 22
        x = 20
        highlight = hit_flash > 0 or obstacle_flash > 0

        surv_y = 14
        surv_label = self.font.render("SURVIVAL", True, (160, 220, 255))
        self.screen.blit(surv_label, (x, surv_y))
        bar_y = surv_y + 22
        survived = max(0.0, level_duration - time_left)
        surv_ratio = min(1.0, survived / max(1.0, level_duration))
        pygame.draw.rect(self.screen, (35, 35, 55), (x, bar_y, bar_w, bar_h), border_radius=6)
        pygame.draw.rect(
            self.screen, (70, 190, 255), (x, bar_y, int(bar_w * surv_ratio), bar_h), border_radius=6
        )
        if highlight:
            pygame.draw.rect(self.screen, (255, 230, 120), (x, bar_y, bar_w, bar_h), 2, border_radius=6)

        hp_y = bar_y + 34
        hp_label = self.font.render("HEALTH", True, (255, 180, 180) if highlight else (255, 200, 200))
        self.screen.blit(hp_label, (x, hp_y))
        hp_bar_y = hp_y + 22
        hp_ratio = max(0.0, min(1.0, player_hp / max_hp))
        hp_fill = int(bar_w * hp_ratio)
        hp_color = (80, 220, 100) if hp_ratio > 0.5 else (240, 140, 70)
        if hit_flash > 0 and int(hit_flash * 8) % 2 == 0:
            hp_color = (255, 70, 70)
        pygame.draw.rect(self.screen, (35, 35, 55), (x, hp_bar_y, bar_w, bar_h), border_radius=6)
        pygame.draw.rect(self.screen, hp_color, (x, hp_bar_y, hp_fill, bar_h), border_radius=6)
        border_col = (255, 220, 100) if highlight else (70, 70, 100)
        pygame.draw.rect(self.screen, border_col, (x, hp_bar_y, bar_w, bar_h), 2, border_radius=6)

        hp_txt = self.font.render(f"{int(player_hp)} / {max_hp}", True, (245, 245, 255))
        self.screen.blit(hp_txt, (x + bar_w - hp_txt.get_width() - 8, hp_bar_y + 2))

        seconds = max(0, int(time_left))
        mins = seconds // 60
        secs = seconds % 60
        timer_txt = self.big_font.render(f"{mins:01d}:{secs:02d}", True, (240, 240, 255))
        self.screen.blit(timer_txt, timer_txt.get_rect(center=(WIDTH // 2, 36)))

        if highlight:
            warn = self.font.render("OBSTACLE HIT!", True, (255, 100, 100))
            self.screen.blit(warn, warn.get_rect(center=(WIDTH // 2, 68)))

        scene_name = SCENE_NAMES[scene_index]
        scene_txt = self.font.render(scene_name, True, (210, 210, 255))
        self.screen.blit(scene_txt, (x, hp_bar_y + 30))

        pts = self.font.render(f"Points: {score}", True, (200, 210, 255))
        self.screen.blit(pts, (x, hp_bar_y + 52))
        self.draw_reward_panel(reward_counts, level_reward_count, scene_index)

    def draw_message_box(self):
        if not self.message:
            return
        h = 90
        box = pygame.Rect(0, HEIGHT - h, WIDTH, h)
        pygame.draw.rect(self.screen, (5, 5, 20), box)
        pygame.draw.rect(self.screen, (90, 90, 160), box, 2)
        label = self.font.render(self.message_source + ":", True, (200, 210, 255))
        self.screen.blit(label, (20, HEIGHT - h + 10))

        wrapped = self.wrap_text(self.message, WIDTH - 40)
        for i, line in enumerate(wrapped):
            t = self.font.render(line, True, (230, 235, 255))
            self.screen.blit(t, (20, HEIGHT - h + 34 + i * 22))

    def wrap_text(self, text, max_width):
        words = text.split()
        lines, cur = [], ""
        for w in words:
            test = (cur + " " + w).strip()
            if self.font.size(test)[0] <= max_width:
                cur = test
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def draw_center_text(self, title, subtitle, color=(245, 245, 255)):
        self.screen.fill((0, 0, 0))
        t = self.big_font.render(title, True, color)
        s = self.font.render(subtitle, True, color)
        self.screen.blit(t, t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
        self.screen.blit(s, s.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

    def draw_pause_overlay(self):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        title = self.big_font.render("PAUSED", True, (255, 255, 255))
        hint = self.font.render("P or ESC to resume  |  Q to quit", True, (200, 200, 220))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20)))

    def draw_transition_to_level2(self, time_left=0.0):
        self.screen.fill((20, 10, 45))
        for i in range(0, WIDTH, 60):
            pygame.draw.line(self.screen, (60, 30, 100), (i, 0), (i, HEIGHT), 1)
        for j in range(0, HEIGHT, 60):
            pygame.draw.line(self.screen, (60, 30, 100), (0, j), (WIDTH, j), 1)
        margin = 80
        box = pygame.Rect(margin, 70, WIDTH - 2 * margin, HEIGHT - 140)
        pygame.draw.rect(self.screen, (45, 25, 85), box, border_radius=20)
        pygame.draw.rect(self.screen, (220, 50, 80), box, 4, border_radius=20)
        pygame.draw.rect(self.screen, (255, 200, 50), box.inflate(-8, -8), 2, border_radius=16)
        inner = box.inflate(-16, -16)
        pygame.draw.rect(self.screen, (30, 15, 55), inner, border_radius=12)
        title = self.big_font.render("LEVEL 1 COMPLETE", True, (255, 230, 80))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 155)))
        sub = self.font.render("CIRCUS: SURVIVED  (somehow)", True, (255, 180, 180))
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 195)))
        line1 = self.font.render("You didn't die. We're as surprised as you are.", True, (230, 220, 255))
        line2 = self.font.render("Your reward: the Abandoned Park.", True, (255, 255, 200))
        line3 = self.font.render("Yes, it's a promotion. No, we're not sorry.", True, (220, 200, 255))
        line4 = self.font.render("Squirrels. Birds. Puddles. You've earned them all.", True, (240, 230, 255))
        self.screen.blit(line1, line1.get_rect(center=(WIDTH // 2, 260)))
        self.screen.blit(line2, line2.get_rect(center=(WIDTH // 2, 295)))
        self.screen.blit(line3, line3.get_rect(center=(WIDTH // 2, 330)))
        self.screen.blit(line4, line4.get_rect(center=(WIDTH // 2, 365)))
        arrow = self.font.render(">>>  NOW ENTERING LEVEL 2: ABANDONED PARK  <<<", True, (150, 255, 150))
        self.screen.blit(arrow, arrow.get_rect(center=(WIDTH // 2, 415)))
        if time_left > 0:
            hint = self.font.render("Please wait...  " + str(max(0, int(time_left) + 1)) + "s", True, (200, 180, 220))
        else:
            hint = self.font.render("Press any key to embrace your new suffering.", True, (200, 180, 220))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 75)))
        for x, y in [(120, 120), (WIDTH - 100, 130), (100, HEIGHT - 100), (WIDTH - 120, HEIGHT - 110)]:
            pygame.draw.circle(self.screen, (255, 200, 50), (x, y), 6, 2)
            pygame.draw.circle(self.screen, (255, 80, 120), (x + 15, y + 10), 4, 1)

    def draw_transition_to_level3(self, time_left=0.0):
        self.screen.fill((10, 25, 45))
        for i in range(0, WIDTH, 50):
            pygame.draw.line(self.screen, (40, 80, 120), (i, 0), (i, HEIGHT), 1)
        for j in range(0, HEIGHT, 50):
            pygame.draw.line(self.screen, (40, 80, 120), (0, j), (WIDTH, j), 1)
        margin = 75
        box = pygame.Rect(margin, 65, WIDTH - 2 * margin, HEIGHT - 130)
        pygame.draw.rect(self.screen, (25, 55, 95), box, border_radius=20)
        pygame.draw.rect(self.screen, (255, 180, 50), box, 4, border_radius=20)
        pygame.draw.rect(self.screen, (100, 200, 255), box.inflate(-8, -8), 2, border_radius=16)
        inner = box.inflate(-16, -16)
        pygame.draw.rect(self.screen, (15, 40, 70), inner, border_radius=12)
        title = self.big_font.render("LEVEL 2 COMPLETE", True, (255, 220, 100))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 150)))
        sub = self.font.render("PARK: SURVIVED  (the squirrels are disappointed)", True, (200, 255, 200))
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 190)))
        line1 = self.font.render("Two down. One to go. We still don't know how.", True, (230, 240, 255))
        line2 = self.font.render("Your reward: the Chaotic Beach.", True, (255, 255, 200))
        line3 = self.font.render("Quicksand. Crabs. Exploding beach balls. Coconuts.", True, (220, 200, 255))
        line4 = self.font.render("You asked for a challenge. We're happy to oblige.", True, (240, 230, 255))
        self.screen.blit(line1, line1.get_rect(center=(WIDTH // 2, 255)))
        self.screen.blit(line2, line2.get_rect(center=(WIDTH // 2, 290)))
        self.screen.blit(line3, line3.get_rect(center=(WIDTH // 2, 325)))
        self.screen.blit(line4, line4.get_rect(center=(WIDTH // 2, 360)))
        arrow = self.font.render(">>>  NOW ENTERING LEVEL 3: CHAOTIC BEACH  <<<", True, (150, 255, 200))
        self.screen.blit(arrow, arrow.get_rect(center=(WIDTH // 2, 410)))
        if time_left > 0:
            hint = self.font.render("Please wait...  " + str(max(0, int(time_left) + 1)) + "s", True, (200, 220, 255))
        else:
            hint = self.font.render("Press any key to see what fresh chaos looks like.", True, (200, 220, 255))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 72)))
        for x, y in [(100, 115), (WIDTH - 110, 125), (110, HEIGHT - 105), (WIDTH - 100, HEIGHT - 115)]:
            pygame.draw.circle(self.screen, (255, 180, 50), (x, y), 5, 2)
            pygame.draw.circle(self.screen, (100, 200, 255), (x + 12, y + 8), 4, 1)

    def draw_game_over_screen(self, score, scene_index, final_hp, max_hp):
        self.screen.fill((35, 8, 8))
        for i in range(0, WIDTH, 70):
            pygame.draw.line(self.screen, (80, 25, 25), (i, 0), (i, HEIGHT), 1)
        for j in range(0, HEIGHT, 70):
            pygame.draw.line(self.screen, (80, 25, 25), (0, j), (WIDTH, j), 1)
        margin = 70
        box = pygame.Rect(margin, 50, WIDTH - 2 * margin, HEIGHT - 100)
        pygame.draw.rect(self.screen, (55, 15, 15), box, border_radius=18)
        pygame.draw.rect(self.screen, (200, 50, 50), box, 4, border_radius=18)
        pygame.draw.rect(self.screen, (255, 180, 80), box.inflate(-6, -6), 2, border_radius=14)
        inner = box.inflate(-14, -14)
        pygame.draw.rect(self.screen, (30, 8, 8), inner, border_radius=10)
        title = self.big_font.render("TRAINING FAILED", True, (255, 90, 90))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 125)))
        sub = self.font.render("The obstacles won this round. (They usually do.)", True, (255, 200, 200))
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 168)))
        level_name = SCENE_NAMES[scene_index] if 0 <= scene_index < len(SCENE_NAMES) else "Unknown"
        stat1 = self.font.render(f"Level reached:  {level_name}", True, (255, 230, 220))
        stat2 = self.font.render(f"Rewards collected:  {score}", True, (255, 230, 220))
        stat3 = self.font.render(f"HP at end:  {max(0, int(final_hp))} / {max_hp}", True, (255, 230, 220))
        self.screen.blit(stat1, stat1.get_rect(center=(WIDTH // 2, 235)))
        self.screen.blit(stat2, stat2.get_rect(center=(WIDTH // 2, 270)))
        self.screen.blit(stat3, stat3.get_rect(center=(WIDTH // 2, 305)))
        line = self.font.render("Don't worry. The circus squirrels believed in you. Briefly.", True, (240, 200, 200))
        self.screen.blit(line, line.get_rect(center=(WIDTH // 2, 355)))
        hint = self.font.render("Press Enter to try again  |  Q to quit", True, (220, 180, 180))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 65)))
        for x, y in [(90, 90), (WIDTH - 90, 90), (90, HEIGHT - 80), (WIDTH - 90, HEIGHT - 80)]:
            pygame.draw.circle(self.screen, (200, 50, 50), (x, y), 8, 2)
            pygame.draw.circle(self.screen, (255, 180, 80), (x + 10, y + 8), 5, 1)

    def draw_win_screen(self, score, final_hp, max_hp):
        self.screen.fill((8, 30, 25))
        for i in range(0, WIDTH, 55):
            pygame.draw.line(self.screen, (30, 80, 60), (i, 0), (i, HEIGHT), 1)
        for j in range(0, HEIGHT, 55):
            pygame.draw.line(self.screen, (30, 80, 60), (0, j), (WIDTH, j), 1)
        margin = 70
        box = pygame.Rect(margin, 50, WIDTH - 2 * margin, HEIGHT - 100)
        pygame.draw.rect(self.screen, (20, 55, 40), box, border_radius=18)
        pygame.draw.rect(self.screen, (80, 220, 120), box, 4, border_radius=18)
        pygame.draw.rect(self.screen, (255, 220, 100), box.inflate(-6, -6), 2, border_radius=14)
        inner = box.inflate(-14, -14)
        pygame.draw.rect(self.screen, (10, 25, 20), inner, border_radius=10)
        title = self.big_font.render("TRAINING COMPLETE", True, (100, 255, 150))
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 120)))
        sub = self.font.render("You survived all three scenes. We're reluctantly impressed.", True, (220, 255, 220))
        self.screen.blit(sub, sub.get_rect(center=(WIDTH // 2, 165)))
        stat1 = self.font.render(f"Total rewards collected:  {score}", True, (200, 255, 220))
        stat2 = self.font.render(f"Final HP:  {max(0, int(final_hp))} / {max_hp}", True, (200, 255, 220))
        stat3 = self.font.render("Levels completed:  3 / 3  (Circus, Park, Beach)", True, (200, 255, 220))
        self.screen.blit(stat1, stat1.get_rect(center=(WIDTH // 2, 230)))
        self.screen.blit(stat2, stat2.get_rect(center=(WIDTH // 2, 265)))
        self.screen.blit(stat3, stat3.get_rect(center=(WIDTH // 2, 300)))
        line = self.font.render("The obstacles are filing formal complaints. Well done anyway.", True, (180, 240, 200))
        self.screen.blit(line, line.get_rect(center=(WIDTH // 2, 350)))
        hint = self.font.render("Press Enter to return to title  |  Q to quit", True, (180, 220, 180))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 62)))
        for x, y in [(85, 85), (WIDTH - 85, 85), (85, HEIGHT - 75), (WIDTH - 85, HEIGHT - 75)]:
            pygame.draw.circle(self.screen, (80, 220, 120), (x, y), 7, 2)
            pygame.draw.circle(self.screen, (255, 220, 100), (x + 12, y + 6), 5, 1)


class TrainingGame:
    TITLE, PLAYING, PAUSED, TRANSITION_L2, TRANSITION_L3, GAME_OVER, GAME_WIN = range(7)

    def __init__(self, on_player_drop=None):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("GLITCH TRAINING PROGRAM")
        self.clock = pygame.time.Clock()
        self.assets = get_game_assets()
        self._on_player_drop = on_player_drop

        self.state = TrainingGame.TITLE
        self.scene_index = SCENE_CIRCUS
        self.damage_by_scene = [5, 8, 10]

        self.player = TrainingPlayer(80, HEIGHT - 180)
        self.level = TrainingLevel(self.scene_index, self.current_damage, self.assets)
        self.ui = TrainingUI(self.screen, self.assets)

        self.time_left = LEVEL_TIMES[self.scene_index]
        self.score = 0
        self.reward_counts = {k: 0 for k in SCENE_REWARD_KIND}
        self.level_reward_count = 0
        self.narrator_scheme_count = 0
        self.transition_show_timer = 0.0
        self.level_duration = LEVEL_TIMES[0]
        self.hit_flash_timer = 0.0
        self.obstacle_flash_timer = 0.0

    @property
    def current_damage(self):
        return self.damage_by_scene[self.scene_index]

    def reset_scene(self):
        self.level_duration = LEVEL_TIMES[self.scene_index]
        self.time_left = self.level_duration
        self.level_reward_count = 0
        self.level = TrainingLevel(self.scene_index, self.current_damage, self.assets)
        self.player.reset_for_scene(80, HEIGHT - 180)
        self.hit_flash_timer = 0.0
        self.obstacle_flash_timer = 0.0

        if self.scene_index == SCENE_CIRCUS:
            self.narrator_say(
                "Level 1: the Circus. Survive one minute and collect coins."
            )
        elif self.scene_index == SCENE_PARK:
            self.narrator_say(
                "Level 2: the Park. Dodge hazards and collect ice cream."
            )
        else:
            self.narrator_say(
                "Final level: the Beach. Collect seashells while you survive."
            )

    def reset_game(self):
        self.scene_index = SCENE_CIRCUS
        self.score = 0
        self.reward_counts = {k: 0 for k in SCENE_REWARD_KIND}
        self.level_reward_count = 0
        self.narrator_scheme_count = 0
        self.player = TrainingPlayer(80, HEIGHT - 180)
        self.reset_scene()
        self.narrator_say(
            "Welcome to the crazy fun training program. Survive all three scenes with your HP intact."
        )

    def narrator_say(self, text, source="NARRATOR", duration=8.0):
        self.ui.show_message(text, source, duration)

    def handle_narrator_request(self):
        self.narrator_scheme_count += 1

        lines_per_scene = {
            SCENE_CIRCUS: [
                "Coins sparkle on platforms. Touch them for points.",
                "Tip: The trapeze only hits tall show-offs. Jump (Space) or crawl (C) when it swings by.",
                "Juggling pins fly straight. Your path should not.",
            ],
            SCENE_PARK: [
                "Ice cream is points. Brain freeze is not covered by training insurance.",
                "Birds aim for your dignity first, HP second.",
                "Squirrels are fast. Your dodge key is faster. Use S.",
            ],
            SCENE_BEACH: [
                "Seashells wash up everywhere. Grab them before the tide of lasers gets you.",
                "Quicksand is just slow sand. Unless you stand still in it.",
                "If coconuts fall from the sky, maybe don't admire the view.",
            ],
        }

        pool = lines_per_scene.get(
            self.scene_index,
            ["If I'm quiet, it's only because I'm judging your decisions."],
        )

        line = random.choice(pool)
        if random.random() < 0.3:
            line += " Or maybe that's terrible advice. Hard to say."
        self.narrator_say(line)

        if self.narrator_scheme_count % 2 == 0 and self.player.hp < self.player.max_hp:
            heal = 15
            before = self.player.hp
            self.player.hp = min(self.player.max_hp, self.player.hp + heal)
            healed = int(self.player.hp - before)
            if healed > 0:
                self.narrator_say(
                    f"Fine, here's {healed} bonus HP. Try not to immediately spend it on face-tanking.",
                    duration=8.0,
                )

    def handle_player_fall(self):
        if self._on_player_drop:
            self._on_player_drop()
            return
        self.player.reset_for_scene(80, HEIGHT - 180)
        self.player.hp = max(0, self.player.hp - 8)
        self.narrator_say("You fell! Respawned — keep going until the timer ends.", duration=3.0)

    def quit_on_player_drop(self):
        """Hook for tests; gameplay uses handle_player_fall (no game stop)."""
        self.handle_player_fall()

    def on_player_hit(self, hazard_kind):
        self.hit_flash_timer = 1.4
        self.obstacle_flash_timer = 1.4
        if self.player.hp < 5:
            return

        comments = {
            "rolling_ball": [
                "Pro tip: Circus bombs are not collectibles.",
                "Direct hit from the circus ball. Stylish, but unhealthy.",
            ],
            "bouncy_ball": [
                "Orange bouncy ball. Less ouch, still ouch.",
                "So many bouncy balls. So little time.",
            ],
            "cannonball": [
                "Congratulations, you just hugged artillery.",
                "The cannonball says hi. Your HP says ouch.",
            ],
            "juggling_pin": [
                "Juggling pins are meant to be juggled, not worn.",
                "You found the sharp end of show business.",
            ],
            "trapeze": [
                "Pro tip: trapeze goes OVER you. Usually.",
                "Standing tall under a swinging bar. Bold choice.",
            ],
            "bird": [
                "Bird strike detected. Pilot error confirmed.",
                "That bird just filed a complaint against you.",
            ],
            "squirrel": [
                "Outrun by a squirrel. We all start somewhere.",
                "That squirrel has better cardio than both of us.",
            ],
            "crab": [
                "Crab: 1, player: 0.",
                "Sideways charging is still charging. Dodge next time.",
            ],
            "coconut": [
                "Sky coconut. Nature's bonk.",
                "You discovered why shade is dangerous.",
            ],
            "beach_ball": [
                "That beach ball had a short fuse. And so did your timer.",
                "Beach balls: fun until they explode and steal your time.",
            ],
            "burrow_crab": [
                "Crabs from below. The beach is full of surprises.",
                "Tiny pinch, big annoyance.",
            ],
            "laser": [
                "Red means danger. So do lasers.",
                "The beach's security system has opinions about trespassers.",
            ],
        }

        pool = comments.get(
            hazard_kind,
            ["Reminder: obstacles are to be dodged, not collected with your face."],
        )
        if random.random() < 0.5:
            self.narrator_say(random.choice(pool))

    def update_playing(self, dt, keys, dash_pressed, dodge_pressed):
        self.time_left -= dt
        if self.time_left < 0:
            self.time_left = 0

        self.ui.update(dt)
        self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        self.obstacle_flash_timer = max(0.0, self.obstacle_flash_timer - dt)
        self.player.update_timers(dt)

        if dash_pressed:
            self.player.start_dash()
        if dodge_pressed:
            self.player.start_dodge()

        self.player.handle_input(keys)
        self.player.try_jump(keys)
        self.player.try_fast_drop(keys)
        self.player.apply_physics(dt, self.level)

        self.level.update(dt, self.player, self)
        self.level.update_camera(self.player)

        if player_has_dropped(self.player.rect):
            self.handle_player_fall()

        if self.time_left <= 0:
            if self.scene_index < SCENE_BEACH:
                self.scene_index += 1
                self.reset_scene()
                self.narrator_say(
                    f"Time's up — entering {SCENE_NAMES[self.scene_index]}. The field keeps running!"
                )
            elif self.player.hp < 5:
                self.state = TrainingGame.GAME_OVER
                self.narrator_say(
                    "Time's up with critical HP. Training failed."
                )
            else:
                self.state = TrainingGame.GAME_WIN
                self.narrator_say(
                    "You survived all three scenes. The training program is reluctantly impressed."
                )

    def draw_playing(self):
        self.level.draw(self.screen)
        self.player.draw(self.screen, self.level.camera, self.assets)
        self.ui.draw_hud(
            self.player.hp,
            self.player.max_hp,
            self.time_left,
            self.level_duration,
            self.scene_index,
            self.score,
            self.reward_counts,
            self.level_reward_count,
            self.hit_flash_timer,
            self.obstacle_flash_timer,
        )
        self.ui.draw_message_box()

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            dash_pressed = False
            dodge_pressed = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if self.state == TrainingGame.TITLE:
                        self.state = TrainingGame.PLAYING
                        self.reset_game()
                    elif self.state == TrainingGame.PLAYING:
                        if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                            self.state = TrainingGame.PAUSED
                        elif event.key == pygame.K_q:
                            pygame.quit()
                            sys.exit()
                        elif event.key == pygame.K_r:
                            dash_pressed = True
                        elif event.key == pygame.K_s:
                            dodge_pressed = True
                        elif event.key == pygame.K_e:
                            self.handle_narrator_request()
                    elif self.state == TrainingGame.PAUSED:
                        if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                            self.state = TrainingGame.PLAYING
                        elif event.key == pygame.K_q:
                            pygame.quit()
                            sys.exit()
                    elif self.state == TrainingGame.TRANSITION_L2 and self.transition_show_timer <= 0:
                        self.scene_index = SCENE_PARK
                        self.reset_scene()
                        self.state = TrainingGame.PLAYING
                    elif self.state == TrainingGame.TRANSITION_L3 and self.transition_show_timer <= 0:
                        self.scene_index = SCENE_BEACH
                        self.reset_scene()
                        self.state = TrainingGame.PLAYING
                    elif self.state in (TrainingGame.GAME_OVER, TrainingGame.GAME_WIN):
                        if event.key == pygame.K_RETURN:
                            self.state = TrainingGame.TITLE
                        elif event.key == pygame.K_q:
                            pygame.quit()
                            sys.exit()

            keys = pygame.key.get_pressed()

            if self.state == TrainingGame.PLAYING:
                self.update_playing(dt, keys, dash_pressed, dodge_pressed)
                self.draw_playing()
            elif self.state == TrainingGame.PAUSED:
                self.draw_playing()
                self.ui.draw_pause_overlay()
            elif self.state == TrainingGame.TRANSITION_L2:
                self.transition_show_timer = max(0.0, self.transition_show_timer - dt)
                self.ui.draw_transition_to_level2(self.transition_show_timer)
            elif self.state == TrainingGame.TRANSITION_L3:
                self.transition_show_timer = max(0.0, self.transition_show_timer - dt)
                self.ui.draw_transition_to_level3(self.transition_show_timer)
            elif self.state == TrainingGame.TITLE:
                self.ui.draw_title()
            elif self.state == TrainingGame.GAME_OVER:
                self.ui.draw_game_over_screen(
                    self.score, self.scene_index, self.player.hp, self.player.max_hp
                )
            elif self.state == TrainingGame.GAME_WIN:
                self.ui.draw_win_screen(
                    self.score, self.player.hp, self.player.max_hp
                )

            pygame.display.flip()


if __name__ == "__main__":
    TrainingGame().run()
