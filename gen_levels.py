# Writes the level text files. Run: python tools/gen_levels.py
import os

W, H = 150, 44
LOW, UP = 34, 14  # floor rows of the lower and upper corridors
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "levels")


class Lv:
    def __init__(s, name, theme, boss, room, arena):
        s.g = [["#"] * W for _ in range(H)]
        s.meta = dict(name=name, theme=theme, boss=boss, room=room, arena=arena)

    def carve(s, x0, x1, y0, y1):
        s.box(x0, x1, y0, y1, ".")

    def box(s, x0, x1, y0, y1, ch="#"):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                s.g[y][x] = ch

    def put(s, ch, *pts):
        for x, y in pts:
            s.g[y][x] = ch

    def corridor(s, x0, x1, f):
        s.carve(x0, x1, f - 11, f - 1)

    def pit(s, x0, x1, f):
        depth = 8 if f == LOW else 7
        s.carve(x0, x1, f, f + depth - 1)
        s.box(x0, x1, f + depth, f + depth, "V")

    def hops(s, x0, x1, f, plats):
        s.pit(x0, x1, f)
        for a, b, dy in plats:
            s.box(a, b, f - dy, f - dy)

    def dyn(s, ch, f, x0, x1, starts, w=2):
        # pit with moving / crumbling / blinking platforms level with the floor
        s.pit(x0, x1, f)
        for a in starts:
            s.box(a, a + w - 1, f, f, ch)

    def ladder(s, x):
        s.carve(x, x + 5, UP, LOW - 1)
        for k in range(1, 7):
            a = x if k % 2 else x + 4
            s.box(a, a + 1, LOW - 3 * k, LOW - 3 * k)

    def shaft(s, x):
        # 4 wide climb for wall jumps, doorways at the bottom
        s.carve(x, x + 3, UP, LOW - 1)
        s.box(x - 1, x - 1, LOW - 11, LOW - 4)
        s.box(x + 4, x + 4, LOW - 11, LOW - 4)

    def pads(s, ch, starts, w=2):
        for a, y in starts:
            s.box(a, a + w - 1, y, y, ch)

    def door(s, ch, x, f):
        s.box(x, x, f - 11, f - 1, ch)

    def save(s, n):
        with open(os.path.join(OUT, "level%d.txt" % n), "w") as f:
            f.write("\n".join("%s=%s" % kv for kv in s.meta.items()) + "\n---\n")
            f.write("\n".join("".join(r) for r in s.g) + "\n")


def level1():
    L = Lv("Bamboo Forest", "bamboo", "oni", "115,3,139,13", "137,23,148,33")
    L.corridor(1, 148, LOW)
    L.corridor(1, 139, UP)
    # lower corridor: start, first pit, spikes, ladder A, pit hops, enemies, wall, ladder B, boss
    L.put("P", (3, 33))
    L.put("E", (12, 33), (37, 33), (83, 33), (90, 33), (99, 33), (118, 33), (125, 33))
    L.put("o", (8, 31), (9, 31), (10, 31), (50, 30), (55, 28), (66, 28), (71, 30), (100, 30))
    L.put("S", (60, 26))
    L.pit(25, 27, LOW)
    L.put("^", (32, 33), (33, 33), (86, 33), (87, 33))
    L.put("C", (38, 33), (77, 33), (103, 33), (133, 33))
    L.ladder(40)
    L.hops(47, 75, LOW, [(49, 51, 2), (54, 56, 4), (59, 61, 6), (66, 67, 4), (71, 72, 2)])
    L.box(95, 96, 31, 33)
    L.ladder(106)
    L.box(120, 122, 31, 31)
    L.put("H", (121, 30))
    L.door("X", 136, LOW)
    L.put("Y", (145, 33))
    L.put("1", (138, 33), (147, 33))
    L.put("3", (140, 25), (145, 25))
    L.box(139, 141, 31, 31)
    L.box(144, 146, 31, 31)
    # upper corridor: lantern chamber (left), platform challenge (middle), fight room (right)
    L.put("C", (3, 13), (47, 13), (88, 13))
    L.put("l", (6, 13), (13, 9), (21, 13), (31, 4), (36, 13))
    L.box(9, 10, 12, 12)
    L.box(12, 13, 10, 10)
    L.box(24, 25, 11, 11)
    L.box(27, 28, 8, 8)
    L.box(30, 31, 5, 5)
    L.put("^", (18, 13), (19, 13), (65, 13), (66, 13))
    L.put("E", (9, 13), (26, 13), (90, 13))
    L.put("L", (33, 13))
    L.put("B", (15, 7), (28, 5))
    L.put("o", (22, 11), (38, 13), (56, 10), (72, 12), (80, 12), (96, 9))
    L.dyn("m", UP, 49, 62, [54], 3)
    L.dyn("c", UP, 69, 86, [70, 74, 78, 82])
    L.hops(93, 100, UP, [(94, 95, 2), (99, 100, 3)])
    L.put("K", (103, 13))
    L.door("D", 114, UP)
    L.put("1", (122, 13), (130, 13))
    L.put("2", (136, 13))
    L.put("3", (125, 6), (133, 6))
    L.box(120, 121, 12, 12)
    L.put("S", (120, 11))
    L.put("H", (138, 13))
    L.save(1)


def level2():
    L = Lv("Mountain Temple", "temple", "ninja", "127,23,147,33", "130,3,148,13")
    L.corridor(1, 148, LOW)
    L.corridor(1, 148, UP)
    # lower: start, lantern chamber, ladder, blinking pads, wall-jump shaft, fight room
    L.put("P", (3, 33))
    L.put("E", (11, 33), (33, 33), (107, 33))
    L.put("L", (54, 33), (110, 33))
    L.put("A", (46, 33))
    L.put("W", (40, 25))
    L.put("B", (52, 27))
    L.pit(23, 25, LOW)
    L.put("l", (29, 33), (36, 33), (44, 27), (50, 30), (58, 33))
    L.put("^", (31, 33), (32, 33), (55, 33))
    L.put("v", (45, 23), (46, 23))
    L.box(40, 41, 31, 31)
    L.box(43, 44, 28, 28)
    L.box(49, 50, 31, 31)
    L.put("C", (27, 33), (59, 33), (103, 33), (120, 33))
    L.put("o", (10, 31), (38, 30), (60, 31), (101, 31), (104, 31))
    L.ladder(62)
    L.pit(70, 100, LOW)
    L.pads("d", [(72, 34), (77, 33), (82, 32), (87, 33), (92, 34), (97, 33)])
    L.shaft(114)
    L.put("S", (123, 13))
    L.door("D", 126, LOW)
    L.put("1", (131, 33), (140, 33))
    L.put("2", (136, 33))
    L.put("4", (133, 26), (143, 26))
    L.box(130, 132, 31, 31)
    L.box(138, 140, 31, 31)
    L.box(144, 146, 31, 31)
    L.put("H", (139, 30))
    L.put("S", (145, 30))
    # upper: shrine (left), crumbles, moving bridge, ladder top, hops, boss door (right)
    L.put("K", (3, 13))
    L.put("C", (6, 13), (58, 13), (95, 13), (120, 13))
    L.dyn("c", UP, 10, 23, [12, 16, 20])
    L.put("L", (26, 13), (73, 13), (104, 13))
    L.put("A", (33, 13), (100, 13))
    L.put("^", (29, 13), (30, 13))
    L.dyn("m", UP, 38, 53, [44], 3)
    L.put("E", (70, 13), (108, 13))
    L.hops(76, 92, UP, [(78, 80, 2), (83, 85, 3), (88, 90, 2)])
    L.put("W", (84, 6), (90, 8), (98, 6), (106, 6))
    L.put("o", (45, 11), (79, 10), (84, 9), (89, 10), (60, 13), (112, 13))
    L.put("H", (110, 13))
    L.put("S", (14, 11), (105, 13))
    L.door("X", 129, UP)
    L.put("Y", (145, 13))
    L.put("1", (132, 13), (147, 13))
    L.put("3", (135, 5), (143, 5))
    L.box(134, 136, 11, 11)
    L.box(141, 143, 11, 11)
    L.save(2)


def level3():
    L = Lv("Snowy Pass", "snow", "dragon", "101,3,139,13", "1,23,20,33")
    L.corridor(1, 148, LOW)
    L.corridor(1, 139, UP)
    # upper: start, lantern chamber, ladder, dash gap, fight room
    L.put("P", (3, 13))
    L.put("E", (10, 13))
    L.put("R", (20, 13), (94, 13))
    L.put("^", (14, 13), (15, 13))
    L.put("v", (25, 3), (26, 3))
    L.put("C", (28, 13), (66, 13), (89, 13))
    L.put("l", (34, 13), (41, 13), (48, 7), (52, 10), (57, 7), (64, 13))
    L.box(44, 45, 11, 11)
    L.box(47, 48, 8, 8)
    L.box(51, 52, 11, 11)
    L.box(56, 57, 8, 8)
    L.put("A", (38, 13), (97, 13))
    L.put("L", (60, 13))
    L.put("W", (46, 5))
    L.put("B", (54, 5))
    L.put("o", (9, 11), (36, 11), (82, 10), (92, 13))
    L.ladder(70)
    L.pit(79, 86, UP)
    L.put("H", (92, 13))
    L.door("D", 100, UP)
    L.put("1", (110, 13), (120, 13))
    L.put("2", (130, 13))
    L.put("3", (115, 6), (125, 6))
    L.put("5", (136, 13))
    L.box(106, 108, 11, 11)
    L.box(116, 118, 11, 11)
    L.put("S", (107, 10), (117, 10))
    # lower: boss arena (left), blinking pads, ladder bottom, elevators, dash gap, crumbles, shrine
    L.door("X", 21, LOW)
    L.put("Y", (4, 33))
    L.put("1", (3, 33), (18, 33))
    L.put("3", (6, 25), (15, 25))
    L.box(7, 9, 31, 31)
    L.box(12, 14, 31, 31)
    L.put("C", (24, 33), (55, 33), (103, 33), (122, 33), (145, 33))
    L.put("E", (27, 33))
    L.put("R", (30, 33), (60, 33))
    L.put("A", (36, 33), (65, 33))
    L.put("L", (48, 33), (108, 33))
    L.put("^", (33, 33), (34, 33), (125, 33), (126, 33))
    L.pit(41, 52, LOW)
    L.pads("d", [(43, 34), (48, 33)])
    L.dyn("n", LOW, 81, 100, [83, 89, 95], 3)
    L.pit(113, 120, LOW)
    L.dyn("c", LOW, 129, 143, [131, 135, 139], 2)
    L.put("K", (147, 33))
    L.put("o", (45, 31), (49, 30), (105, 31), (124, 31), (132, 31), (146, 31))
    L.put("S", (78, 33), (110, 33))
    L.put("H", (76, 33), (127, 33))
    L.put("W", (104, 25), (140, 26))
    L.save(3)


def level4():
    L = Lv("Burning Castle", "castle", "shogun", "85,3,119,13", "1,3,21,13")
    L.corridor(1, 148, LOW)
    L.corridor(1, 119, UP)
    L.corridor(122, 148, UP)
    # lower: start, lantern chamber, ladder, blinking pads, dash gap, wall-jump shaft, side room
    L.put("P", (3, 33))
    L.put("E", (10, 33), (28, 33))
    L.put("L", (15, 33), (46, 33), (100, 33))
    L.pit(20, 23, LOW)
    L.put("l", (28, 33), (35, 33), (44, 26), (50, 29), (56, 33), (41, 30))
    L.put("^", (31, 33), (32, 33), (58, 33))
    L.put("v", (45, 23), (46, 23), (47, 23))
    L.box(40, 41, 31, 31)
    L.box(43, 44, 28, 28)
    L.box(47, 48, 32, 32)
    L.box(49, 50, 30, 30)
    L.put("R", (38, 33), (96, 33), (138, 33))
    L.put("A", (53, 33), (144, 33), (104, 33))
    L.put("W", (45, 24), (100, 26))
    L.put("B", (55, 27))
    L.put("C", (26, 33), (60, 33), (95, 33), (119, 33), (133, 33))
    L.ladder(62)
    L.pit(72, 92, LOW)
    L.pads("d", [(74, 34), (79, 33), (84, 32), (89, 33)])
    L.pit(110, 117, LOW)
    L.shaft(126)
    L.put("^", (112, 33), (136, 33), (137, 33))
    L.put("H", (140, 33))
    L.put("S", (146, 33), (125, 13))
    L.put("o", (10, 31), (65, 31), (98, 31), (121, 31), (134, 31), (142, 31))
    # upper: boss arena (left), crumbles, moving bridge, ladder top, fight room, shrine alcove (right)
    L.door("X", 22, UP)
    L.put("Y", (4, 13))
    L.put("1", (3, 13), (19, 13))
    L.put("3", (6, 5), (16, 5))
    L.box(8, 10, 11, 11)
    L.box(13, 15, 11, 11)
    L.put("C", (24, 13), (57, 13), (70, 13), (123, 13), (142, 13))
    L.put("L", (28, 13), (74, 13))
    L.put("^", (30, 13), (31, 13), (131, 13), (132, 13), (144, 13), (145, 13))
    L.put("W", (35, 6), (78, 6), (138, 6))
    L.dyn("m", UP, 41, 55, [47], 3)
    L.put("R", (76, 13), (80, 13))
    L.put("A", (66, 13))
    L.door("D", 84, UP)
    L.put("1", (90, 13), (100, 13))
    L.put("2", (95, 13), (110, 13))
    L.put("4", (92, 5), (105, 5))
    L.put("3", (98, 6), (108, 6))
    L.put("5", (115, 13))
    L.box(94, 96, 11, 11)
    L.box(104, 106, 11, 11)
    L.box(112, 114, 11, 11)
    L.put("S", (95, 10), (105, 10))
    L.pit(134, 141, UP)
    L.put("K", (147, 13))
    L.put("H", (124, 13))
    L.put("o", (28, 11), (50, 10), (123, 11), (137, 9), (146, 11))
    L.save(4)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (level1, level2, level3, level4):
        f()