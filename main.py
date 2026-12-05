#!/usr/bin/env python3
"""Draw the Cutest Puppy -- a program that draws ONE cute puppy image
with pure Python (stdlib only, no PIL, no network) and writes it to
/output/entry.png (1024x1024 PNG).

Design: an original cream puppy with floppy caramel ears, huge dark
glossy eyes with bright highlights, a pink nose and a happy little
smile, sitting in a soft pastel meadow with a butterfly and small
flowers. Everything is drawn with code: gradients, circles, ellipses
and polygons, with a hand-written PNG encoder (zlib via stdlib).

Deterministic: no randomness, no time, no input -- the same bytes
every run.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT, "entry.png")


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color, alpha=1.0):
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        if alpha >= 1.0:
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]
        else:
            self.px[i] = int(self.px[i] * (1 - alpha) + color[0] * alpha)
            self.px[i + 1] = int(self.px[i + 1] * (1 - alpha) + color[1] * alpha)
            self.px[i + 2] = int(self.px[i + 2] * (1 - alpha) + color[2] * alpha)

    def blend(self, x, y, color, alpha):
        self.set(x, y, color, alpha)

    def vgrad(self, y0, y1, top, bottom):
        """Vertical gradient over rows y0..y1 (inclusive)."""
        span = max(1, y1 - y0)
        for y in range(y0, min(y1, self.h - 1) + 1):
            t = (y - y0) / span
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            base = y * self.w * 3
            for x in range(self.w):
                i = base + x * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        """Filled ellipse with 2x2 subpixel edge antialiasing."""
        x0 = max(0, int(cx - rx - 1))
        x1 = min(self.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                inside = 0
                for sy in (0.25, 0.75):
                    for sx in (0.25, 0.75):
                        dx = (x + sx - cx) / rx
                        dy = (y + sy - cy) / ry
                        if dx * dx + dy * dy <= 1.0:
                            inside += 1
                if inside:
                    self.blend(x, y, color, alpha * inside / 4.0)

    def poly(self, pts, color, alpha=1.0):
        """Filled polygon (convex or concave) with scanline fill."""
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(self.h - 1, int(max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            yy = y + 0.5
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= yy < y2p) or (y2p <= yy < y1p):
                    t = (yy - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k])))
                xb = min(self.w - 1, int(math.floor(xs[k + 1])))
                for x in range(xa, xb + 1):
                    self.blend(x, y, color, alpha)

    def thick_line(self, x1, y1, x2, y2, width, color, alpha=1.0):
        """A line drawn as a chain of circles (round caps)."""
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        steps = max(1, int(dist / (width * 0.4)))
        r = width / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + dx * t, y1 + dy * t, r, color, alpha)

    def arc(self, cx, cy, r, a0, a1, width, color, alpha=1.0):
        """Arc (angles in radians) drawn as a chain of circles."""
        steps = max(4, int(abs(a1 - a0) * r / (width * 0.5)))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2.0, color, alpha)


# ---------------------------------------------------------------- PNG out
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- colours
CREAM = (252, 240, 214)
CREAM_DARK = (240, 222, 186)
CARAMEL = (198, 138, 78)
CARAMEL_DARK = (172, 112, 58)
CARAMEL_LIGHT = (216, 164, 104)
PINK = (244, 150, 168)
PINK_SOFT = (248, 178, 190)
PINK_NOSE = (226, 106, 132)
DARK = (52, 38, 32)
WHITE = (255, 255, 255)
SKY_TOP = (176, 221, 245)
SKY_BOT = (255, 238, 214)
GRASS_TOP = (172, 216, 143)
GRASS_BOT = (120, 188, 108)
SUN = (255, 224, 130)
LEAF = (96, 168, 88)


def rot_ellipse_pts(cx, cy, rx, ry, angle_deg, n=48):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = rx * math.cos(t)
        y = ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def flower(c, x, y, petal, center, r=13):
    for k in range(5):
        a = 2 * math.pi * k / 5 - math.pi / 2
        c.ellipse(x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a),
                  r * 0.52, r * 0.52, petal)
    c.circle(x, y, r * 0.42, center)


def cloud(c, x, y, s):
    c.ellipse(x, y, 62 * s, 30 * s, WHITE, 0.95)
    c.ellipse(x - 42 * s, y + 10 * s, 42 * s, 22 * s, WHITE, 0.95)
    c.ellipse(x + 46 * s, y + 10 * s, 46 * s, 24 * s, WHITE, 0.95)
    c.ellipse(x + 6 * s, y - 18 * s, 40 * s, 24 * s, WHITE, 0.95)


def draw(c):
    # ---- sky, sun, clouds
    c.vgrad(0, 1023, SKY_TOP, SKY_BOT)
    for r, a in ((150, 0.16), (110, 0.22), (72, 0.35), (44, 0.55)):
        c.circle(148, 138, r, SUN, a)
    c.circle(148, 138, 40, (255, 236, 160))
    cloud(c, 760, 118, 1.0)
    cloud(c, 880, 230, 0.7)
    cloud(c, 170, 300, 0.8)
    cloud(c, 420, 90, 0.55)

    # ---- meadow (rolling hill) and soft ground shadow
    c.ellipse(512, 1180, 980, 540, GRASS_TOP)
    c.vgrad(820, 1023, (150, 203, 124), GRASS_BOT)
    c.ellipse(512, 940, 250, 34, (88, 150, 82), 0.28)  # puppy's shadow

    # ---- grass blades + flowers (deterministic positions)
    for (x, y, h) in [(90, 700, 26), (150, 760, 30), (240, 690, 24),
                      (880, 720, 28), (940, 800, 30), (60, 880, 30),
                      (960, 900, 26), (330, 980, 28), (700, 990, 30),
                      (180, 950, 26), (830, 950, 28)]:
        c.thick_line(x, y, x + 6, y - h, 5, LEAF)
        c.thick_line(x + 12, y, x + 16, y - h + 6, 5, LEAF)
    flower(c, 130, 850, (255, 255, 255), (255, 205, 80))
    flower(c, 250, 900, (255, 183, 197), (255, 205, 80))
    flower(c, 890, 860, (255, 255, 255), (255, 205, 80))
    flower(c, 780, 920, (196, 160, 235), (255, 205, 80))
    flower(c, 60, 760, (255, 183, 197), (255, 205, 80))
    flower(c, 950, 740, (255, 255, 255), (255, 205, 80))
    flower(c, 400, 960, (255, 255, 255), (255, 205, 80))
    flower(c, 640, 970, (255, 183, 197), (255, 205, 80))

    # ---- tail (curled, behind body, right side)
    c.arc(688, 800, 52, -1.2, 1.4, 34, CREAM_DARK)
    c.arc(688, 800, 52, -1.2, 1.4, 20, CREAM)

    # ---- body (sitting) + chest + back paws
    c.ellipse(512, 800, 185, 148, CREAM)
    c.ellipse(512, 800, 185, 148, CREAM_DARK, 0.0)  # keep shape crisp
    c.ellipse(512, 815, 118, 108, (253, 247, 232))  # light chest
    c.ellipse(340, 900, 62, 34, CREAM_DARK)         # left haunch
    c.ellipse(684, 900, 62, 34, CREAM_DARK)         # right haunch

    # ---- floppy caramel ears (behind head)
    c.poly(rot_ellipse_pts(330, 505, 72, 158, 24), CARAMEL)
    c.poly(rot_ellipse_pts(694, 505, 72, 158, -24), CARAMEL)
    c.poly(rot_ellipse_pts(345, 540, 40, 108, 24), CARAMEL_DARK)
    c.poly(rot_ellipse_pts(679, 540, 40, 108, -24), CARAMEL_DARK)

    # ---- head
    c.circle(512, 520, 208, CREAM)
    # forehead tuft
    c.poly([(470, 330), (512, 288), (554, 330), (533, 348), (512, 322),
            (491, 348)], CREAM_DARK)
    # little daisy tucked by the right ear
    flower(c, 640, 348, WHITE, (255, 205, 80), r=11)

    # ---- cheeks + blush
    c.ellipse(392, 592, 44, 28, PINK_SOFT, 0.55)
    c.ellipse(632, 592, 44, 28, PINK_SOFT, 0.55)

    # ---- muzzle
    c.ellipse(512, 608, 96, 58, (253, 247, 232))
    # nose (soft heart shape)
    c.circle(492, 572, 17, PINK_NOSE)
    c.circle(532, 572, 17, PINK_NOSE)
    c.poly([(477, 574), (547, 574), (512, 606)], PINK_NOSE)
    c.ellipse(500, 566, 9, 5, (255, 255, 255), 0.65)  # nose shine
    # mouth: two small smile arcs + tongue
    c.arc(496, 606, 22, 0.15, 1.45, 6, DARK)
    c.arc(528, 606, 22, 1.7, 2.99, 6, DARK)
    c.ellipse(512, 648, 26, 20, PINK)
    c.thick_line(512, 634, 512, 660, 5, PINK_NOSE)

    # ---- huge glossy eyes
    for ex in (428, 596):
        c.circle(ex, 498, 44, DARK)
        c.circle(ex, 498, 44, (30, 20, 18), 0.0)
        c.circle(ex - 15, 482, 15, WHITE)
        c.circle(ex + 13, 512, 6, WHITE, 0.9)
        c.arc(ex, 498, 30, 3.4, 5.6, 4, (120, 90, 80), 0.5)
    # eyebrows (soft caramel arcs)
    c.arc(428, 440, 34, 3.6, 5.8, 8, CARAMEL_LIGHT)
    c.arc(596, 440, 34, 3.6, 5.8, 8, CARAMEL_LIGHT)

    # ---- front paws + toe lines
    for px in (436, 588):
        c.ellipse(px, 884, 52, 42, CREAM)
        c.ellipse(px, 884, 52, 42, CREAM_DARK, 0.0)
        c.thick_line(px - 14, 868, px - 14, 896, 4, CREAM_DARK)
        c.thick_line(px + 14, 868, px + 14, 896, 4, CREAM_DARK)

    # ---- butterfly by the right ear
    bx, by = 800, 372
    c.poly(rot_ellipse_pts(bx - 26, by - 18, 30, 20, -30), (255, 170, 60))
    c.poly(rot_ellipse_pts(bx + 26, by - 18, 30, 20, 30), (255, 170, 60))
    c.poly(rot_ellipse_pts(bx - 20, by + 16, 20, 13, 25), (255, 205, 90))
    c.poly(rot_ellipse_pts(bx + 20, by + 16, 20, 13, -25), (255, 205, 90))
    c.ellipse(bx, by, 7, 22, DARK)
    c.arc(bx - 4, by - 22, 14, 3.6, 4.9, 3, DARK)
    c.arc(bx + 4, by - 22, 14, 4.5, 5.8, 3, DARK)
    # tiny sparkles around the butterfly
    for (sx, sy) in [(742, 330), (856, 330), (830, 420)]:
        c.circle(sx, sy, 4, WHITE, 0.85)
        c.circle(sx, sy, 2, (255, 230, 140), 0.9)


def main():
    c = Canvas(W, H)
    draw(c)
    n = write_png(c, OUT_PATH)
    print(f"wrote {OUT_PATH} ({n} bytes)")


if __name__ == "__main__":
    main()
