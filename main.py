import os
import random
import pygame
import math

# All tuning values live here
CONFIG = {
    "level": "levels/level3.txt",
    "screen_w": 960, "screen_h": 540, "fps": 60, "tile": 32,
    "camera_lerp": 0.12,
    # player
    "lives": 5, "player_w": 24, "player_h": 44,
    "run_speed": 280, "jump_speed": 720, "jump_cut": 0.45,
    "coyote_time": 0.1, "jump_buffer": 0.1,
    "gravity": 2100, "max_fall_speed": 1000,
    "hurt_invuln": 0.8, "stun_time": 0.2,
    "knockback_x": 300, "knockback_y": 350,
    "fall_damage_px": 280, "pit_margin": 100,
    # sword
    "slash_time": 0.15, "slash_cooldown": 0.45, "slash_reach": 48,
    # enemy
    "enemy_w": 26, "enemy_h": 40, "enemy_speed": 95,
    "enemy_aggro": 260, "enemy_active_range": 1000,
    # coins and score
    "coin_pop_speed": 250, "coin_spread": 80,
    "coin_score": 10, "enemy_score": 50, "enemy_coins": 2,
    "clear_bonus_per_life": 200,
    # keys
    "keys": {
        "left": pygame.K_LEFT, "right": pygame.K_RIGHT,
        "jump": pygame.K_SPACE, "slash": pygame.K_c,
    },
}
C = CONFIG
MENU = ["Resume", "Restart level", "Quit"]


def move_body(b, dx, dy, world):
    """Move a body (x, y, rect) and stop it at solid tiles."""
    hit_x = hit_y = False
    b.x += dx
    b.rect.x = round(b.x)
    for t in world.near(b.rect):
        if b.rect.colliderect(t):
            if dx > 0:
                b.rect.right = t.left
            elif dx < 0:
                b.rect.left = t.right
            b.x = b.rect.x
            hit_x = True
    b.y += dy
    b.rect.y = round(b.y)
    for t in world.near(b.rect):
        if b.rect.colliderect(t):
            if dy > 0:
                b.rect.bottom = t.top
            elif dy < 0:
                b.rect.top = t.bottom
            b.y = b.rect.y
            hit_y = True
    return hit_x, hit_y


class Checkpoint:
    def __init__(self, rect, spawn):
        self.rect = rect
        self.spawn = spawn
        self.on = False


class World:
    def __init__(self, path):
        T = C["tile"]
        rows = open(path).read().splitlines()
        self.solids = {}
        self.spikes = []
        self.checkpoints = []
        self.enemy_spawns = []
        self.coin_pos = []
        self.goal = None
        self.start = None
        for cy, row in enumerate(rows):
            for cx, ch in enumerate(row):
                r = pygame.Rect(cx * T, cy * T, T, T)
                if ch == "#":
                    self.solids[(cx, cy)] = r
                elif ch == "^":
                    self.spikes.append(pygame.Rect(r.x, r.y + T // 2, T, T // 2))
                elif ch == "C":
                    tall = pygame.Rect(r.x, r.y - T, T, 2 * T)
                    self.checkpoints.append(Checkpoint(tall, self.stand(r, "player")))
                elif ch == "E":
                    self.enemy_spawns.append(self.stand(r, "enemy"))
                elif ch == "o":
                    self.coin_pos.append(r.center)
                elif ch == "G":
                    self.goal = pygame.Rect(r.x, r.y - T, T, 2 * T)
                elif ch == "P":
                    self.start = self.stand(r, "player")
        self.width = max(len(r) for r in rows) * T
        self.height = len(rows) * T

    def stand(self, cell, kind):
        # top-left spot so a body of this kind stands on the bottom of the cell
        w, h = C[kind + "_w"], C[kind + "_h"]
        return (cell.x + (C["tile"] - w) // 2, cell.bottom - h)

    def near(self, rect):
        T = C["tile"]
        for cx in range(rect.left // T, rect.right // T + 1):
            for cy in range(rect.top // T, rect.bottom // T + 1):
                t = self.solids.get((cx, cy))
                if t:
                    yield t

    def solid_at(self, x, y):
        T = C["tile"]
        return (x // T, y // T) in self.solids

    def on_ground(self, rect):
        probe = rect.move(0, 1)
        return any(probe.colliderect(t) for t in self.near(probe))


class Player:
    def __init__(self, pos):
        self.anim_time = 0.0
        self.rect = pygame.Rect(0, 0, C["player_w"], C["player_h"])
        self.lives = C["lives"]
        self.facing = 1
        self.on_ground = False
        self.coyote = self.want_jump = 0
        self.invuln = self.stun = self.slash_t = self.slash_cd = 0
        self.respawn(pos)

    def respawn(self, pos):
        self.x, self.y = pos
        self.rect.topleft = pos
        self.vx = self.vy = 0
        self.stun = 0
        self.peak_y = pos[1]

    def hurt(self, from_x=None):
        if self.invuln > 0:
            return
        self.lives -= 1
        self.invuln = C["hurt_invuln"]
        if from_x is not None:
            self.vx = C["knockback_x"] * (1 if self.rect.centerx > from_x else -1)
            self.vy = -C["knockback_y"]
            self.stun = C["stun_time"]

    def start_slash(self):
        if self.slash_cd <= 0:
            self.slash_t = C["slash_time"]
            self.slash_cd = C["slash_cooldown"]

    def slash_rect(self):
        r, reach = self.rect, C["slash_reach"]
        x = r.right if self.facing > 0 else r.left - reach
        return pygame.Rect(x, r.y, reach, r.h)

    def update(self, dt, keys, world):
        self.anim_time += dt
        k = C["keys"]
        for name in ("invuln", "stun", "slash_t", "slash_cd", "want_jump"):
            setattr(self, name, getattr(self, name) - dt)
        move = keys[k["right"]] - keys[k["left"]]
        if self.stun <= 0:
            self.vx = move * C["run_speed"]
            if move:
                self.facing = move
        # jump with coyote time and jump buffer
        self.coyote = C["coyote_time"] if self.on_ground else self.coyote - dt
        if self.want_jump > 0 and self.coyote > 0:
            self.vy = -C["jump_speed"]
            self.want_jump = self.coyote = 0
        self.vy = min(self.vy + C["gravity"] * dt, C["max_fall_speed"])
        _, hit_y = move_body(self, self.vx * dt, self.vy * dt, world)
        if hit_y:
            self.vy = 0
        self.on_ground = world.on_ground(self.rect)
        # a long fall hurts when landing
        if self.on_ground:
            if self.rect.y - self.peak_y >= C["fall_damage_px"]:
                self.hurt()
            self.peak_y = self.rect.y
        else:
            self.peak_y = min(self.peak_y, self.rect.y)


class Enemy:
    def __init__(self, pos):
        self.x, self.y = pos
        self.rect = pygame.Rect(pos[0], pos[1], C["enemy_w"], C["enemy_h"])
        self.vy = 0
        self.dir = -1

    def update(self, dt, player, world):
        r = self.rect
        chase = (abs(player.rect.centerx - r.centerx) < C["enemy_aggro"]
                 and abs(player.rect.centery - r.centery) < 64)
        if chase:
            self.dir = 1 if player.rect.centerx > r.centerx else -1
        dx = self.dir * C["enemy_speed"] * dt
        # stop or turn at a ledge
        if not world.solid_at(r.centerx + self.dir * (r.w // 2 + 2), r.bottom + 2):
            dx = 0
            if not chase:
                self.dir = -self.dir
        self.vy = min(self.vy + C["gravity"] * dt, C["max_fall_speed"])
        hit_x, hit_y = move_body(self, dx, self.vy * dt, world)
        if hit_y:
            self.vy = 0
        if hit_x and not chase:
            self.dir = -self.dir


class Coin:
    def __init__(self, center, drop=False):
        self.rect = pygame.Rect(0, 0, 14, 14)
        self.rect.center = center
        self.x, self.y = self.rect.topleft
        self.drop = drop
        self.vx = random.uniform(-1, 1) * C["coin_spread"] if drop else 0
        self.vy = -C["coin_pop_speed"] if drop else 0

    def update(self, dt, world):
        self.vy = min(self.vy + C["gravity"] * dt, C["max_fall_speed"])
        _, hit_y = move_body(self, self.vx * dt, self.vy * dt, world)
        if hit_y:
            self.vx = self.vy = 0


class Game:
    def __init__(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), C["level"])
        self.world = World(path)
        self.font = pygame.font.Font(None, 30)
        self.big = pygame.font.Font(None, 64)
        self.quit = False
        self.reset()

    def reset(self):
        w = self.world
        self.state = "play"
        self.menu_i = 0
        self.score = self.coin_total = 0
        self.spawn = w.start
        self.player = Player(w.start)
        self.enemies = [Enemy(p) for p in w.enemy_spawns]
        self.coins = [Coin(p) for p in w.coin_pos]
        for c in w.checkpoints:
            c.on = False
        self.cam = [0.0, 0.0]
        self.anim_time = 0.0

    def handle(self, ev):
        k, p = C["keys"], self.player
        if ev.type == pygame.KEYUP:
            if ev.key == k["jump"] and self.state == "play" and p.vy < 0:
                p.vy *= C["jump_cut"]
            return
        if ev.type != pygame.KEYDOWN:
            return
        if ev.key == pygame.K_ESCAPE:
            if self.state == "play":
                self.state, self.menu_i = "menu", 0
            elif self.state == "menu":
                self.state = "play"
        elif self.state == "play":
            if ev.key == k["jump"]:
                p.want_jump = C["jump_buffer"]
            elif ev.key == k["slash"]:
                p.start_slash()
        elif self.state == "menu":
            if ev.key == pygame.K_UP:
                self.menu_i = (self.menu_i - 1) % len(MENU)
            elif ev.key == pygame.K_DOWN:
                self.menu_i = (self.menu_i + 1) % len(MENU)
            elif ev.key == pygame.K_SPACE:
                if self.menu_i == 0:
                    self.state = "play"
                elif self.menu_i == 1:
                    self.reset()
                else:
                    self.quit = True
        elif ev.key == pygame.K_SPACE:
            self.reset()

    def kill_enemy(self, e):
        self.enemies.remove(e)
        self.score += C["enemy_score"]
        for _ in range(C["enemy_coins"]):
            self.coins.append(Coin(e.rect.center, drop=True))

    def fall_in_pit(self):
        p = self.player
        p.lives -= 1
        if p.lives > 0:
            p.respawn(self.spawn)
            p.invuln = C["hurt_invuln"]
            self.enemies = [Enemy(pos) for pos in self.world.enemy_spawns]

    def update(self, dt, keys):
        if self.state != "play":
            return
        self.anim_time += dt
        p, w = self.player, self.world
        p.update(dt, keys, w)
        if p.slash_t > 0:
            box = p.slash_rect()
            for e in self.enemies[:]:
                if e.rect.colliderect(box):
                    self.kill_enemy(e)
        for e in self.enemies:
            if abs(e.rect.centerx - p.rect.centerx) < C["enemy_active_range"]:
                e.update(dt, p, w)
            if e.rect.colliderect(p.rect):
                p.hurt(e.rect.centerx)
        for s in w.spikes:
            if s.colliderect(p.rect):
                p.hurt(s.centerx)
        for c in self.coins[:]:
            if c.drop:
                c.update(dt, w)
            if c.rect.colliderect(p.rect):
                self.coins.remove(c)
                self.score += C["coin_score"]
                self.coin_total += 1
        for cp in w.checkpoints:
            if cp.rect.colliderect(p.rect) and not cp.on:
                cp.on = True
                self.spawn = cp.spawn
        if p.rect.top > w.height + C["pit_margin"]:
            self.fall_in_pit()
        if p.lives <= 0:
            self.state = "gameover"
        elif w.goal and w.goal.colliderect(p.rect):
            self.score += p.lives * C["clear_bonus_per_life"]
            self.state = "win"
        # smooth camera
        sw, sh = C["screen_w"], C["screen_h"]
        tx = max(0, min(p.rect.centerx - sw / 2, w.width - sw))
        ty = max(0, min(p.rect.centery - sh / 2, w.height - sh))
        self.cam[0] += (tx - self.cam[0]) * C["camera_lerp"]
        self.cam[1] += (ty - self.cam[1]) * C["camera_lerp"]

    def text(self, s, msg, pos, font=None, center=False):
        img = (font or self.font).render(msg, True, (255, 255, 255))
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        s.blit(img, rect)


    def draw_label(self, surface, message, pos, size=26,
                   color=(240, 244, 255), center=False):
        font = pygame.font.Font(None, size)
        shadow = font.render(message, True, (10, 14, 25))
        image = font.render(message, True, color)

        rect = image.get_rect(center=pos) if center else image.get_rect(topleft=pos)
        shadow_rect = rect.move(2, 2)

        surface.blit(shadow, shadow_rect)
        surface.blit(image, rect)
        return rect


    def draw_player(self, surface, p, ox, oy):
        # Character position
        cx = p.rect.centerx - ox
        cy = p.rect.y - oy
        facing = p.facing

        # Animation state
        if p.slash_t > 0:
            state = "attack"
        elif p.stun > 0:
            state = "hurt"
        elif not p.on_ground:
            state = "jump" if p.vy < 0 else "fall"
        elif abs(p.vx) > 5:
            state = "run"
        else:
            state = "idle"

        t = p.anim_time
        phase = t * (13 if state == "run" else 5)

        # Animated movement
        bob = 0
        leg_swing = 0
        arm_swing = 0

        if state == "idle":
            bob = math.sin(phase) * 1.2

        elif state == "run":
            leg_swing = math.sin(phase) * 9
            arm_swing = math.sin(phase + math.pi) * 7
            bob = abs(math.sin(phase)) * 2

        elif state == "jump":
            leg_swing = -4
            arm_swing = -5
            bob = -1

        elif state == "fall":
            leg_swing = 5
            arm_swing = 5

        elif state == "attack":
            leg_swing = 2
            arm_swing = -5

        elif state == "hurt":
            arm_swing = 7

        # Character colors
        body_color = (45, 80, 165)
        body_light = (90, 145, 245)
        dark = (20, 28, 52)
        skin = (235, 190, 155)
        cloth = (185, 45, 65)
        white = (240, 245, 255)

        # Position helper: flip horizontally
        def point(x, y):
            return (int(cx + x * facing), int(cy + y + bob))

        # Shadow
        pygame.draw.ellipse(
            surface, (12, 16, 25),
            (cx - 13, cy + 39, 26, 6)
        )

        # Legs
        hip = point(0, 29)

        left_foot = point(-6 + leg_swing, 42)
        right_foot = point(6 - leg_swing, 42)

        if state == "jump":
            left_foot = point(-8, 36)
            right_foot = point(8, 38)

        pygame.draw.line(
            surface, dark, hip, left_foot, 7
        )
        pygame.draw.line(
            surface, dark, hip, right_foot, 7
        )

        pygame.draw.line(
            surface, body_color, hip, left_foot, 4
        )
        pygame.draw.line(
            surface, body_color, hip, right_foot, 4
        )

        # Boots
        pygame.draw.line(
            surface, (35, 30, 45),
            left_foot, point(-9 + leg_swing, 42), 6
        )
        pygame.draw.line(
            surface, (35, 30, 45),
            right_foot, point(9 - leg_swing, 42), 6
        )

        # Torso
        torso = pygame.Rect(
            int(cx - 8),
            int(cy + 15 + bob),
            16, 17
        )

        pygame.draw.rect(
            surface, dark, torso.inflate(3, 2),
            border_radius=5
        )

        pygame.draw.rect(
            surface, body_color, torso,
            border_radius=4
        )

        pygame.draw.rect(
            surface, body_light,
            (torso.x + 3, torso.y + 2, 4, 11),
            border_radius=2
        )

        # Waist belt
        pygame.draw.line(
            surface, (230, 190, 95),
            point(-7, 29), point(7, 29), 3
        )

        # Scarf
        pygame.draw.line(
            surface, cloth,
            point(-5, 18), point(-15, 21), 4
        )

        pygame.draw.line(
            surface, cloth,
            point(-15, 21),
            point(-19, 17 + math.sin(t * 8) * 3), 3
        )

        # Arms
        shoulder = point(0, 19)

        if state == "attack":
            hand = point(12, 19)
            other_hand = point(-9, 27)
        else:
            hand = point(9 + arm_swing, 26)
            other_hand = point(-9 - arm_swing, 26)

        pygame.draw.line(
            surface, dark, shoulder, hand, 6
        )
        pygame.draw.line(
            surface, body_light, shoulder, hand, 3
        )

        pygame.draw.line(
            surface, dark, shoulder, other_hand, 6
        )
        pygame.draw.line(
            surface, body_color, shoulder, other_hand, 3
        )

        # Hands
        pygame.draw.circle(surface, skin, hand, 3)
        pygame.draw.circle(surface, skin, other_hand, 3)

        # Head
        head_center = point(0, 9)

        pygame.draw.circle(
            surface, dark, head_center, 9
        )
        pygame.draw.circle(
            surface, skin, head_center, 7
        )

        # Hair / headband
        pygame.draw.arc(
            surface, dark,
            (cx - 8, cy + bob, 16, 16),
            math.pi, math.pi * 2, 4
        )

        pygame.draw.line(
            surface, cloth,
            point(-6, 7), point(6, 7), 3
        )

        # Eyes
        eye = point(4, 10)
        pygame.draw.circle(surface, dark, eye, 2)

        # Sword
        if state == "attack":
            progress = 1 - p.slash_t / C["slash_time"]
            progress = max(0, min(1, progress))

            angle = -0.9 + progress * 1.8

            start = point(10, 19)

            end_x = 10 + math.cos(angle) * 31
            end_y = 19 + math.sin(angle) * 31

            end = point(end_x, end_y)

            pygame.draw.line(
                surface, (110, 125, 150),
                start, end, 6
            )
            pygame.draw.line(
                surface, white,
                start, end, 3
            )

            # Sword shine
            pygame.draw.line(
                surface, (100, 210, 255),
                point(12, 16), end, 1
            )

            # Slash arc
            arc_rect = pygame.Rect(
                int(cx - 35),
                int(cy - 8),
                70, 65
            )

            if progress < 0.75:
                pygame.draw.arc(
                    surface, (150, 210, 255),
                    arc_rect,
                    0.2, 2.6, 3
                )
    
    def draw_enemy(self, surface, e, ox, oy):
        t = self.anim_time
        r = e.rect.move(-ox, -oy)

        # Walking animation
        phase = t * 9 * e.dir
        bounce = abs(math.sin(phase)) * 3
        leg = math.sin(phase) * 5

        cx = r.centerx
        cy = r.centery + bounce

        # Shadow
        pygame.draw.ellipse(
            surface, (12, 14, 25),
            (cx - 15, r.bottom - 3, 30, 6)
        )

        # Back legs
        pygame.draw.line(
            surface, (85, 25, 40),
            (cx - 5, cy + 10),
            (cx - 9 + leg, r.bottom - 3), 5
        )
        pygame.draw.line(
            surface, (85, 25, 40),
            (cx + 5, cy + 10),
            (cx + 9 - leg, r.bottom - 3), 5
        )

        # Body shadow
        body = pygame.Rect(
            cx - 13, int(cy - 15), 26, 29
        )

        pygame.draw.ellipse(
            surface, (75, 20, 40),
            body.inflate(4, 4)
        )

        # Animated body
        pygame.draw.ellipse(
            surface, (185, 45, 65), body
        )

        pygame.draw.ellipse(
            surface, (235, 85, 95),
            (cx - 9, int(cy - 13), 17, 10)
        )

        # Face
        eye_y = int(cy - 5)
        eye_x = cx + e.dir * 4

        pygame.draw.circle(
            surface, (255, 235, 215),
            (eye_x, eye_y), 5
        )

        pygame.draw.circle(
            surface, (30, 15, 25),
            (eye_x + e.dir, eye_y), 3
        )

        # Mouth
        pygame.draw.line(
            surface, (70, 15, 30),
            (cx - 4, int(cy + 6)),
            (cx + 4, int(cy + 6)), 2
        )

        # Small horns
        pygame.draw.polygon(
            surface, (130, 35, 55),
            [(cx - 8, int(cy - 12)),
             (cx - 12, int(cy - 21)),
             (cx - 2, int(cy - 14))]
        )

        pygame.draw.polygon(
            surface, (130, 35, 55),
            [(cx + 8, int(cy - 12)),
             (cx + 12, int(cy - 21)),
             (cx + 2, int(cy - 14))]
        )

    def draw_coin(self, surface, coin, ox, oy):
        t = self.anim_time

        # Dropped coins bounce less over time
        bob = math.sin(t * 5 + coin.rect.x * 0.1) * 4

        if coin.drop:
            bob *= 0.35

        cx = coin.rect.centerx - ox
        cy = coin.rect.centery - oy + bob

        # Spinning width
        width = max(2, int(13 * abs(math.cos(t * 5))))

        # Glow
        glow = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.circle(
            glow, (255, 210, 55, 35), (16, 16), 15
        )
        surface.blit(glow, (cx - 16, cy - 16))

        # Coin body
        coin_rect = pygame.Rect(
            cx - width // 2, cy - 9, width, 18
        )

        pygame.draw.ellipse(
            surface, (150, 95, 15), coin_rect.inflate(2, 2)
        )
        pygame.draw.ellipse(
            surface, (255, 195, 35), coin_rect
        )

        # Inner highlight
        if width > 5:
            pygame.draw.ellipse(
                surface, (255, 235, 125),
                (cx - width // 3, cy - 6,
                 max(2, width // 3), 12)
            )

    def draw_checkpoint(self, surface, cp, ox, oy):
        t = self.anim_time
        r = cp.rect.move(-ox, -oy)

        cx = r.centerx
        top = r.y

        # Pole
        pygame.draw.rect(
            surface, (75, 65, 60),
            (cx - 3, top, 6, r.h)
        )

        pygame.draw.circle(
            surface, (205, 185, 130),
            (cx, top), 5
        )

        # Animated flag
        wave = math.sin(t * 5) * 4

        color = (
            (60, 225, 145) if cp.on
            else (205, 75, 80)
        )

        points = [
            (cx, top + 5),
            (cx + 12, top + 9 + wave),
            (cx + 25, top + 16 - wave),
            (cx + 12, top + 23 + wave),
            (cx, top + 23)
        ]

        pygame.draw.polygon(surface, color, points)
        pygame.draw.lines(
            surface, (255, 230, 190),
            False, points, 1
        )

        if cp.on:
            # Activated checkpoint glow
            pulse = int(35 + 20 * math.sin(t * 4))

            glow = pygame.Surface(
                (64, 64), pygame.SRCALPHA
            )

            pygame.draw.circle(
                glow, (60, 255, 160, pulse),
                (32, 32), 25
            )

            surface.blit(
                glow, (cx - 32, top - 20)
            )

            # Floating particles
            for i in range(5):
                angle = t * 2 + i * math.tau / 5
                px = cx + math.cos(angle) * 17
                py = top + 15 + math.sin(angle) * 15

                pygame.draw.circle(
                    surface, (120, 255, 185),
                    (int(px), int(py)), 2
                )

    def draw_goal(self, surface, goal, ox, oy):
        t = self.anim_time
        r = goal.move(-ox, -oy)

        cx, cy = r.center

        pulse = 1 + math.sin(t * 3) * 0.08

        width = int(r.w * pulse)
        height = int(r.h * pulse)

        portal = pygame.Rect(
            cx - width // 2,
            cy - height // 2,
            width, height
        )

        # Outer glow
        glow = pygame.Surface(
            (r.w + 50, r.h + 50), pygame.SRCALPHA
        )

        pygame.draw.ellipse(
            glow, (255, 185, 50, 35),
            glow.get_rect()
        )

        surface.blit(
            glow, (cx - glow.get_width() // 2,
                   cy - glow.get_height() // 2)
        )

        # Portal frame
        pygame.draw.ellipse(
            surface, (115, 70, 25),
            portal.inflate(10, 10)
        )

        pygame.draw.ellipse(
            surface, (255, 190, 55), portal, 4
        )

        pygame.draw.ellipse(
            surface, (255, 240, 150),
            portal.inflate(-8, -8), 2
        )

        # Rotating energy particles
        for i in range(8):
            angle = t * 2 + i * math.tau / 8

            px = cx + math.cos(angle) * 20
            py = cy + math.sin(angle) * 27

            pygame.draw.circle(
                surface, (255, 225, 115),
                (int(px), int(py)), 3
            )

    def draw_spike(self, surface, rect, ox, oy):
        x = rect.x - ox
        y = rect.y - oy

        points = [
            (x, y + rect.h),
            (x + rect.w // 2, y),
            (x + rect.w, y + rect.h)
        ]

        pygame.draw.polygon(
            surface, (125, 140, 160), points
        )

        pygame.draw.polygon(
            surface, (225, 235, 245), points, 2
        )

        # Moving metallic highlight
        shine = (math.sin(self.anim_time * 3 + rect.x) + 1) / 2
        shine_x = int(x + rect.w * shine)

        pygame.draw.line(
            surface, (255, 255, 255),
            (shine_x, y + 7),
            (shine_x - 3, y + rect.h - 4), 2
        )

    def draw_panel(self, surface, rect, alpha=210):
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            panel, (12, 18, 32, alpha),
            panel.get_rect(), border_radius=12
        )
        pygame.draw.rect(
            panel, (90, 115, 155, 230),
            panel.get_rect(), width=2, border_radius=12
        )
        surface.blit(panel, rect.topleft)


    def draw(self, s):
        T = C["tile"]
        sw, sh = C["screen_w"], C["screen_h"]
        ox, oy = int(self.cam[0]), int(self.cam[1])
        w, p = self.world, self.player

        # --------------------------------------------------
        # BACKGROUND
        # --------------------------------------------------
        s.fill((20, 27, 48))

        # Atmospheric gradient
        for i in range(55):
            x = (i * 173) % sw
            y = (i * 97) % (sh - 100)

            brightness = int(
                90 + 100 * (
                    (math.sin(self.anim_time * 2 + i) + 1) / 2
                )
            )

            radius = 1 if i % 3 else 2

            pygame.draw.circle(
                s,
                (brightness, brightness, min(255, brightness + 25)),
                (x, y),
                radius
            )

        # Background stars
        for i in range(55):
            x = (i * 173) % sw
            y = (i * 97) % (sh - 100)
            pygame.draw.circle(s, (100, 115, 145), (x, y), 1)

        # --------------------------------------------------
        # SOLID TILES
        # --------------------------------------------------
        for cx in range(ox // T, (ox + sw) // T + 1):
            for cy in range(oy // T, (oy + sh) // T + 1):
                r = w.solids.get((cx, cy))

                if not r:
                    continue

                x, y = r.x - ox, r.y - oy

                # Shadow
                pygame.draw.rect(
                    s, (12, 16, 25),
                    (x + 3, y + 4, T, T)
                )

                # Main block
                pygame.draw.rect(
                    s, (91, 77, 83),
                    (x, y, T, T)
                )

                # Top highlight
                pygame.draw.rect(
                    s, (120, 165, 105),
                    (x, y, T, 5)
                )

                # Bottom shading
                pygame.draw.line(
                    s, (55, 47, 56),
                    (x, y + T - 1),
                    (x + T, y + T - 1), 2
                )

                # Border
                pygame.draw.rect(
                    s, (55, 51, 65),
                    (x, y, T, T), 1
                )

        # --------------------------------------------------
        # SPIKES
        # --------------------------------------------------
        for r in w.spikes:
            self.draw_spike(s, r, ox, oy)

        # --------------------------------------------------
        # CHECKPOINTS
        # --------------------------------------------------
        for cp in w.checkpoints:
            self.draw_checkpoint(s, cp, ox, oy)

        # --------------------------------------------------
        # GOAL
        # --------------------------------------------------
        if w.goal:
            self.draw_goal(s, w.goal, ox, oy)

        # --------------------------------------------------
        # COINS
        # --------------------------------------------------
        for c in self.coins:
            self.draw_coin(s, c, ox, oy)

        # --------------------------------------------------
        # ENEMIES
        # --------------------------------------------------
        for e in self.enemies:
            self.draw_enemy(s, e, ox, oy)

        # --------------------------------------------------
        # PLAYER
        # --------------------------------------------------
        if p.invuln <= 0 or int(p.invuln * 10) % 2:
            self.draw_player(s, p, ox, oy)
            # r = p.rect.move(-ox, -oy)

            # pygame.draw.rect(
            #     s, (15, 20, 45),
            #     r.inflate(4, 4), border_radius=5
            # )

            # pygame.draw.rect(
            #     s, (65, 115, 230),
            #     r, border_radius=5
            # )

            # pygame.draw.rect(
            #     s, (120, 170, 255),
            #     (r.x + 3, r.y + 3, r.w - 6, 7),
            #     border_radius=3
            # )

            # eye_x = r.centerx + p.facing * 5

            # pygame.draw.circle(
            #     s, (255, 255, 255),
            #     (eye_x, r.y + 11), 4
            # )

            # pygame.draw.circle(
            #     s, (20, 25, 45),
            #     (eye_x + p.facing, r.y + 11), 2
            # )

        # --------------------------------------------------
        # SWORD SLASH
        # --------------------------------------------------
        if p.slash_t > 0:
            r = p.slash_rect().move(-ox, -oy)

            slash = pygame.Surface(r.size, pygame.SRCALPHA)
            slash.fill((170, 210, 255, 85))
            s.blit(slash, r.topleft)

            pygame.draw.rect(
                s, (220, 240, 255), r, 2
            )

        # --------------------------------------------------
        # HUD - LIVES
        # --------------------------------------------------
        self.draw_panel(s, pygame.Rect(15, 12, 190, 54))

        self.draw_label(
            s, "LIVES", (27, 18), 19,
            (180, 200, 230)
        )

        for i in range(C["lives"]):
            x = 90 + i * 21
            color = (
                (245, 75, 95) if i < p.lives
                else (75, 75, 90)
            )

            pygame.draw.circle(s, color, (x - 4, 43), 6)
            pygame.draw.circle(s, color, (x + 4, 43), 6)
            pygame.draw.polygon(
                s, color,
                [(x - 10, 44), (x + 10, 44), (x, 55)]
            )

        # --------------------------------------------------
        # HUD - SCORE AND COINS
        # --------------------------------------------------
        self.draw_panel(s, pygame.Rect(sw - 235, 12, 220, 54))

        self.draw_label(
            s, f"SCORE  {self.score:06d}",
            (sw - 220, 20), 25,
            (255, 225, 130)
        )

        self.draw_label(
            s, f"COINS  {self.coin_total}",
            (sw - 220, 43), 18,
            (255, 220, 90)
        )

        # --------------------------------------------------
        # LEVEL PROGRESS
        # --------------------------------------------------
        progress = min(
            1.0,
            max(0.0, p.rect.centerx / max(1, w.width))
        )

        bar_width = 260
        bar_x = (sw - bar_width) // 2

        self.draw_panel(
            s, pygame.Rect(bar_x - 12, sh - 32,
                           bar_width + 24, 22), 180
        )

        pygame.draw.rect(
            s, (55, 65, 85),
            (bar_x, sh - 25, bar_width, 8),
            border_radius=4
        )

        pygame.draw.rect(
            s, (80, 220, 155),
            (bar_x, sh - 25,
             int(bar_width * progress), 8),
            border_radius=4
        )

        # --------------------------------------------------
        # PAUSE / GAME OVER / VICTORY
        # --------------------------------------------------
        if self.state != "play":

            shade = pygame.Surface((sw, sh), pygame.SRCALPHA)
            shade.fill((5, 8, 20, 195))
            s.blit(shade, (0, 0))

            panel = pygame.Rect(
                sw // 2 - 190,
                sh // 2 - 150,
                380, 300
            )

            self.draw_panel(s, panel, 245)

            mid_x = sw // 2
            mid_y = sh // 2

            if self.state == "menu":

                self.draw_label(
                    s, "PAUSED",
                    (mid_x, mid_y - 105),
                    54, (255, 220, 120), True
                )

                for i, name in enumerate(MENU):
                    selected = i == self.menu_i

                    if selected:
                        pygame.draw.rect(
                            s, (55, 85, 125),
                            (mid_x - 125,
                             mid_y - 48 + i * 48,
                             250, 39),
                            border_radius=8
                        )

                    self.draw_label(
                        s,
                        ("> " if selected else "  ") + name,
                        (mid_x, mid_y - 28 + i * 48),
                        29,
                        (255, 255, 255) if selected
                        else (160, 175, 195),
                        True
                    )

                self.draw_label(
                    s, "UP / DOWN to navigate",
                    (mid_x, mid_y + 112),
                    18, (140, 155, 180), True
                )

            else:
                victory = self.state == "win"

                title = (
                    "LEVEL COMPLETE!" if victory
                    else "GAME OVER"
                )

                color = (
                    (100, 245, 165) if victory
                    else (255, 90, 100)
                )

                self.draw_label(
                    s, title,
                    (mid_x, mid_y - 65),
                    48, color, True
                )

                self.draw_label(
                    s, f"FINAL SCORE: {self.score}",
                    (mid_x, mid_y),
                    29, (245, 235, 210), True
                )

                self.draw_label(
                    s, "PRESS SPACE TO PLAY AGAIN",
                    (mid_x, mid_y + 65),
                    22, (170, 195, 225), True
                )

    # def draw(self, s):
    #     T, sw, sh = C["tile"], C["screen_w"], C["screen_h"]
    #     ox, oy = int(self.cam[0]), int(self.cam[1])
    #     w, p = self.world, self.player
    #     s.fill((30, 34, 50))
    #     for cx in range(ox // T, (ox + sw) // T + 1):
    #         for cy in range(oy // T, (oy + sh) // T + 1):
    #             r = w.solids.get((cx, cy))
    #             if r:
    #                 pygame.draw.rect(s, (96, 72, 56), r.move(-ox, -oy))
    #                 if (cx, cy - 1) not in w.solids:
    #                     pygame.draw.rect(s, (130, 160, 90), (r.x - ox, r.y - oy, T, 4))
    #     for r in w.spikes:
    #         pts = [(r.left - ox, r.bottom - oy), (r.centerx - ox, r.top - oy),
    #                (r.right - ox, r.bottom - oy)]
    #         pygame.draw.polygon(s, (210, 210, 220), pts)
    #     for cp in w.checkpoints:
    #         r = cp.rect.move(-ox, -oy)
    #         pygame.draw.rect(s, (120, 90, 60), (r.centerx - 3, r.y, 6, r.h))
    #         pygame.draw.rect(s, (255, 170, 50) if cp.on else (110, 110, 110),
    #                          (r.x + 6, r.y, 20, 20))
    #     if w.goal:
    #         pygame.draw.rect(s, (240, 200, 60), w.goal.move(-ox, -oy))
    #     for c in self.coins:
    #         pygame.draw.circle(s, (250, 220, 60), c.rect.move(-ox, -oy).center, 7)
    #     for e in self.enemies:
    #         r = e.rect.move(-ox, -oy)
    #         pygame.draw.rect(s, (190, 50, 50), r)
    #         pygame.draw.rect(s, (255, 255, 255), (r.centerx + e.dir * 5 - 2, r.y + 8, 4, 4))
    #     if p.slash_t > 0:
    #         pygame.draw.rect(s, (230, 230, 255), p.slash_rect().move(-ox, -oy))
    #     if p.invuln <= 0 or int(p.invuln * 10) % 2:
    #         r = p.rect.move(-ox, -oy)
    #         pygame.draw.rect(s, (50, 80, 160), r)
    #         pygame.draw.rect(s, (255, 255, 255), (r.centerx + p.facing * 5 - 2, r.y + 8, 4, 4))
    #     # HUD
    #     for i in range(C["lives"]):
    #         pos = (24 + i * 28, 24)
    #         pygame.draw.circle(s, (220, 60, 70), pos, 10, 0 if i < p.lives else 2)
    #     self.text(s, "Score %d   Coins %d" % (self.score, self.coin_total), (16, 46))
    #     if self.state != "play":
    #         shade = pygame.Surface((sw, sh), pygame.SRCALPHA)
    #         shade.fill((0, 0, 0, 160))
    #         s.blit(shade, (0, 0))
    #         mid = (sw // 2, sh // 2)
    #         if self.state == "menu":
    #             for i, name in enumerate(MENU):
    #                 label = ("> " if i == self.menu_i else "  ") + name
    #                 self.text(s, label, (mid[0] - 80, mid[1] - 40 + i * 40))
    #         else:
    #             title = "GAME OVER" if self.state == "gameover" else "LEVEL COMPLETE"
    #             self.text(s, title, (mid[0], mid[1] - 40), self.big, True)
    #             self.text(s, "Score %d   Press Space" % self.score, (mid[0], mid[1] + 20), None, True)


def main():
    pygame.init()
    screen = pygame.display.set_mode((C["screen_w"], C["screen_h"]))
    pygame.display.set_caption("Ryuma Run")
    clock = pygame.time.Clock()
    game = Game()
    while not game.quit:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                game.quit = True
            game.handle(ev)
        dt = min(clock.tick(C["fps"]) / 1000.0, 0.033)

        game.update(dt, pygame.key.get_pressed())
        game.draw(screen)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()