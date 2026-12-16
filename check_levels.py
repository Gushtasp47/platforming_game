# Checks that every level can be finished using the game's own physics.
# Run: python tools/check_levels.py [level numbers]
import collections
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pygame
import ryuma_run as R

C = R.C
T = C["tile"]
DT = 1 / 60
BIND = C["keys"]


def load(n):
    w = R.World(os.path.join(R.HERE, C["levels"][n - 1]))
    w.set_door("X", False)
    # moving platforms count as static platforms at both ends and the middle
    plats = []
    for pl in w.plats:
        offs = [-C["plat_range"] * T, 0, C["plat_range"] * T] if pl.kind in "mn" else [0]
        for o in offs:
            q = R.Platform("s", (pl.home[0] // T, pl.home[1] // T))
            q.rect.topleft = (pl.home[0] + o, pl.home[1]) if pl.kind != "n" else (pl.home[0], pl.home[1] + o)
            plats.append(q)
    w.plats = plats
    return w


def unsafe(w, p):
    r = p.rect
    return (any(s.colliderect(r) for _, s in w.spikes) or any(v.colliderect(r) for v in w.voids)
            or r.top > w.height)


def sim(w, start, ab, d, hold, stop, wj, dash_at, jump=True, frames=150):
    p = R.Player()
    p.abilities = set(ab)
    p.respawn(start)
    p.on_ground = w.on_ground(p.rect)
    keys = collections.defaultdict(int)
    p.want_jump = 1 if jump else 0
    air = False
    for f in range(frames):
        side = 1 if w.blocked(p.rect.move(1, 0)) else -1 if w.blocked(p.rect.move(-1, 0)) else 0
        if wj and not p.on_ground and f > 2 and side:
            p.want_jump = 0.1  # wall jump, then head for the other wall
            d, stop = -side, 999
        keys[BIND["right"]] = d == 1 and f < stop
        keys[BIND["left"]] = d == -1 and f < stop
        if jump and f == hold and p.vy < 0:
            p.vy *= C["jump_cut"]
        if dash_at is not None and f == dash_at:
            p.start_dash()
        lives = p.lives
        p.update(DT, keys, w, BIND)
        if p.lives < lives or unsafe(w, p):
            return None
        if not p.on_ground:
            air = True
        elif air:
            return p.rect.topleft
    return None


def walk(w, start, d):
    p = R.Player()
    p.respawn(start)
    p.on_ground = w.on_ground(p.rect)
    keys = collections.defaultdict(int)
    keys[BIND["right" if d == 1 else "left"]] = 1
    out, air, still = [], False, 0
    for f in range(600):
        x0 = p.rect.x
        lives = p.lives
        p.update(DT, keys, w, BIND)
        if p.lives < lives or unsafe(w, p):
            break
        if not p.on_ground:
            air = True
        elif air or f % 2 == 0:
            out.append(p.rect.topleft)
            if air:
                break
        still = still + 1 if p.rect.x == x0 else 0
        if still > 3:
            break
    return out


def edge(w, pos):
    r = pygame.Rect(pos, (C["player_w"], C["player_h"]))
    return not w.on_ground(r.move(-6, 0)) or not w.on_ground(r.move(6, 0))


def reach(w, ab):
    seen = {}
    q = collections.deque()

    def add(pos):
        k = (pos[0] // 8, pos[1])
        if k not in seen:
            seen[k] = pos
            q.append(pos)
    add(w.start)
    variants = []
    for d in (-1, 0, 1):
        for hold in (12, 40):
            for stop in ((999,) if d == 0 else (999, 14)):
                for wj in ((False, True) if "wall" in ab else (False,)):
                    for dash in ((None, 6, 16) if "dash" in ab else (None,)):
                        variants.append((d, hold, stop, wj, dash))
    while q:
        pos = q.popleft()
        for d in (-1, 1):
            for n in walk(w, pos, d):
                add(n)
        if (pos[0] // 8) % 2 == 0 or edge(w, pos):
            for d, hold, stop, wj, dash in variants:
                n = sim(w, pos, ab, d, hold, stop, wj, dash)
                if n:
                    add(n)
    return list(seen.values())


def check(n):
    w = load(n)
    ab = C["unlock"][:n - 1]
    nodes = reach(w, ab)
    size = (C["player_w"], C["player_h"])
    rects = [pygame.Rect(p, size) for p in nodes]
    ok = True

    def goal(name, test):
        nonlocal ok
        hit = any(test(r) for r in rects)
        ok = ok and hit
        print("  %-18s %s" % (name, "reachable" if hit else "NOT REACHABLE"))
    for i, lt in enumerate(w.lanterns):
        goal("lantern %d" % (i + 1), lambda r, lt=lt: r.inflate(70, 40).colliderect(lt))
    if w.shrine:
        goal("shrine", lambda r: r.colliderect(w.shrine))
    goal("fight room", lambda r: w.room.collidepoint(r.center))
    goal("boss arena", lambda r: w.arena.collidepoint(r.center))
    for i, cp in enumerate(w.checkpoints):
        goal("checkpoint %d" % (i + 1), lambda r, cp=cp: r.colliderect(cp.rect))
    for i, (k, pos) in enumerate(w.items):
        if k != "coin":
            # an item counts if a jump from a reachable spot can touch it
            goal("%s at %s" % (k, (pos[0] // T, pos[1] // T)),
                 lambda r, pos=pos: abs(r.centerx - pos[0]) < 40 and 0 <= r.bottom - pos[1] <= 3.5 * T)
    print("level %d: %s (%d spots reached)" % (n, "OK" if ok else "FAILED", len(nodes)))
    return ok


if __name__ == "__main__":
    pygame.init()
    levels = [int(a) for a in sys.argv[1:]] or range(1, len(C["levels"]) + 1)
    results = [check(n) for n in levels]
    sys.exit(0 if all(results) else 1)