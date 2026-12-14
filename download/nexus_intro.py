#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Intro terminal cho Sakura Tool (NEXUS Optimizer) — chỉ dùng thư viện chuẩn.

    python nexus_intro.py
    python nexus_intro.py --run sakura_cmd.py           # intro xong mở tool (patch: hỗ trợ cả file .py)
    python nexus_intro.py --run nexus-optimizer.exe     # intro xong mở tool
    python nexus_intro.py --quick

Ctrl+C để bỏ qua.

[Patch 4.6.0-cmd1] --run giờ nhận cả file .py (chạy bằng chính Python đang dùng)
thay vì chỉ mở bằng app mặc định của Windows.
"""
import argparse, math, os, random, shutil, subprocess, sys, time, unicodedata


ESC = "\033["


TAU = 2.0 * math.pi


BG = (3, 4, 12)


MAX_COLS, MAX_ROWS = 200, 56      # --hq lớn hơn, --lite nếu giật


def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def smooth(a, b, x):
    t = clamp01((x - a) / float(b - a))
    return t * t * (3.0 - 2.0 * t)


def ease_io(t):
    t = clamp01(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2.0


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c0, c1, t):
    return (c0[0] + (c1[0] - c0[0]) * t,
            c0[1] + (c1[1] - c0[1]) * t,
            c0[2] + (c1[2] - c0[2]) * t)


def mul(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


def palette(stops, t):
    t = clamp01(t) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    return mix(stops[i], stops[i + 1], t - i)


class Canvas:
    """w x h điểm ảnh (h = 2 lần số dòng terminal) + lớp chữ đè lên."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [BG] * (w * h)
        self.txt = {}

    def set(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = c

    def add(self, x, y, c, k=1.0):
        """Cộng sáng — dùng cho hào quang, tia, hạt."""
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            i = y * self.w + x
            o = self.px[i]
            self.px[i] = (min(255, o[0] + c[0] * k),
                          min(255, o[1] + c[1] * k),
                          min(255, o[2] + c[2] * k))

    def text(self, row, s, col, x=None):
        if x is None:
            x = (self.w - len(s)) // 2
        for i, ch in enumerate(s):
            if ch != " " and 0 <= x + i < self.w and 0 <= row < self.h // 2:
                self.txt[(x + i, row)] = (ch, col)


class Noise:
    """Nhiễu giá trị, nối liền theo kinh tuyến."""

    def __init__(self, seed):
        rng = random.Random(seed)
        self.g = [rng.random() for _ in range(4096)]

    def at(self, u, v, f):
        x, y = u * f, v * f * 0.5
        xi, yi = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        g = self.g
        x0, x1 = xi % f, (xi + 1) % f
        y0, y1 = (yi * 131) & 4095, ((yi + 1) * 131) & 4095
        a, b = g[(y0 + x0) & 4095], g[(y0 + x1) & 4095]
        c, d = g[(y1 + x0) & 4095], g[(y1 + x1) & 4095]
        top = a + (b - a) * fx
        return top + (c + (d - c) * fx - top) * fy

    def fbm(self, u, v, f, octaves):
        s, amp, tot = 0.0, 1.0, 0.0
        for _ in range(octaves):
            s += self.at(u, v, f) * amp
            tot += amp
            amp *= 0.55
            f *= 2
        return s / tot


_LAND = {}


def cached(name, w, h, build):
    key = (name, w, h)
    if key not in _LAND:
        _LAND[key] = build(w, h)
    return _LAND[key]


def gradient(w, h, stops, y0=0, y1=None):
    y1 = h if y1 is None else y1
    px = []
    for y in range(h):
        px.extend([palette(stops, (y - y0) / float(max(1, y1 - y0)))] * w)
    return px


def ellipse(cv, cx, cy, rx, ry, col):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                cv.set(x, y, col)


def glow(cv, cx, cy, r, col, k=1.0):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / r
            if d < 1.0:
                cv.add(x, y, col, (1.0 - d) ** 2 * k)


def rect(cv, x0, y0, x1, y1, col):
    for y in range(max(0, int(y0)), min(cv.h, int(y1))):
        for x in range(max(0, int(x0)), min(cv.w, int(x1))):
            cv.px[y * cv.w + x] = col


def capsule(cv, x0, y0, x1, y1, r0, r1, col, light=0.45):
    """Thanh tròn đầu, có khối sáng tối — thân cây, ngón tay, mình rồng."""
    dx, dy = x1 - x0, y1 - y0
    ll = dx * dx + dy * dy or 1e-9
    big = max(r0, r1) + 1
    for y in range(int(min(y0, y1) - big), int(max(y0, y1) + big) + 1):
        for x in range(int(min(x0, x1) - big), int(max(x0, x1) + big) + 1):
            f = clamp01(((x + 0.5 - x0) * dx + (y + 0.5 - y0) * dy) / ll)
            r = r0 + (r1 - r0) * f
            ex, ey = x + 0.5 - (x0 + dx * f), y + 0.5 - (y0 + dy * f)
            if ex * ex + ey * ey <= r * r:
                k = 1.0 - light * (ex * 0.5 + ey * 0.9) / max(0.8, r)
                cv.set(x, y, (min(255, col[0] * k), min(255, col[1] * k), min(255, col[2] * k)))


def water_mirror(cv, hz, t, tint, deep=0.34, squash=1.15):
    """Mặt nước soi bóng mọi thứ phía trên đường hz, có gợn sóng."""
    w, h, px = cv.w, cv.h, cv.px
    hz = int(hz)
    for y in range(hz, h):
        d = y - hz
        src = max(0, hz - 1 - int(d * squash)) * w
        shift = int(round(math.sin(y * 0.95 - t * 3.0) * (0.45 + d * 0.06)))
        k = min(0.92, deep + 0.45 * d / float(max(1, h - hz)))
        if (y + int(t * 6)) % 5 == 0:
            k *= 0.82
        row = y * w
        tr, tg, tb = tint
        for x in range(w):
            c = px[src + min(w - 1, max(0, x + shift))]
            px[row + x] = (c[0] + (tr - c[0]) * k, c[1] + (tg - c[1]) * k, c[2] + (tb - c[2]) * k)


def _font():
    raw = {
        "A": "01110 10001 10001 11111 10001 10001 10001",
        "B": "11110 10001 10001 11110 10001 10001 11110",
        "C": "01111 10000 10000 10000 10000 10000 01111",
        "D": "11110 10001 10001 10001 10001 10001 11110",
        "E": "11111 10000 10000 11110 10000 10000 11111",
        "F": "11111 10000 10000 11110 10000 10000 10000",
        "G": "01111 10000 10000 10111 10001 10001 01111",
        "H": "10001 10001 10001 11111 10001 10001 10001",
        "I": "11111 00100 00100 00100 00100 00100 11111",
        "J": "00111 00010 00010 00010 00010 10010 01100",
        "K": "10001 10010 10100 11000 10100 10010 10001",
        "L": "10000 10000 10000 10000 10000 10000 11111",
        "M": "10001 11011 10101 10101 10001 10001 10001",
        "N": "10001 11001 11001 10101 10011 10011 10001",
        "O": "01110 10001 10001 10001 10001 10001 01110",
        "P": "11110 10001 10001 11110 10000 10000 10000",
        "Q": "01110 10001 10001 10001 10101 10010 01101",
        "R": "11110 10001 10001 11110 10100 10010 10001",
        "S": "01111 10000 10000 01110 00001 00001 11110",
        "T": "11111 00100 00100 00100 00100 00100 00100",
        "U": "10001 10001 10001 10001 10001 10001 01110",
        "V": "10001 10001 10001 10001 10001 01010 00100",
        "W": "10001 10001 10001 10101 10101 11011 10001",
        "X": "10001 10001 01010 00100 01010 10001 10001",
        "Y": "10001 10001 01010 00100 00100 00100 00100",
        "Z": "11111 00001 00010 00100 01000 10000 11111",
        "0": "01110 10001 10011 10101 11001 10001 01110",
        "1": "00100 01100 00100 00100 00100 00100 01110",
        "2": "01110 10001 00001 00010 00100 01000 11111",
        "3": "11110 00001 00001 01110 00001 00001 11110",
        "4": "00010 00110 01010 10010 11111 00010 00010",
        "5": "11111 10000 11110 00001 00001 10001 01110",
        "6": "01110 10000 10000 11110 10001 10001 01110",
        "7": "11111 00001 00010 00100 01000 01000 01000",
        "8": "01110 10001 10001 01110 10001 10001 01110",
        "9": "01110 10001 10001 01111 00001 00001 01110",
        "_": "00000 00000 00000 00000 00000 00000 11111",
        "-": "00000 00000 00000 11111 00000 00000 00000",
        " ": "00000 00000 00000 00000 00000 00000 00000",
    }
    return {k: v.split() for k, v in raw.items()}


FONT = _font()


class Screen:
    """Chỉ ghi lại những ô thay đổi để mượt, không nháy."""

    def __init__(self, truecolor=True, color=True, ascii_only=False):
        self.truecolor, self.color, self.ascii = truecolor, color, ascii_only
        self.prev = {}
        self._codes = {}
        self.thr = 4                   # ngưỡng đổi màu, tự tăng khi máy chậm
        self.lag = 0.0

    def reset(self):
        self.prev = {}

    def code(self, c, base):
        r, g, b = (min(255, max(0, int(v)) + 2) & 0xFC for v in c)
        key = (r, g, b, base)
        s = self._codes.get(key)
        if s is None:
            if self.truecolor:
                s = "%d;2;%d;%d;%d" % (base, r, g, b)
            else:
                if max(r, g, b) - min(r, g, b) < 14:
                    gray = (r + g + b) // 3
                    idx = 16 if gray < 8 else min(255, 232 + gray * 24 // 256)
                else:
                    q = [0 if v < 48 else (1 if v < 114 else (v - 35) // 40) for v in (r, g, b)]
                    idx = 16 + 36 * q[0] + 6 * q[1] + q[2]
                s = "%d;5;%d" % (base, idx)
            if len(self._codes) > 60000:
                self._codes.clear()
            self._codes[key] = s
        return s

    def cell(self, cv, x, y):
        top = cv.px[2 * y * cv.w + x]
        bot = cv.px[(2 * y + 1) * cv.w + x]
        t = cv.txt.get((x, y))
        half = self.color and not self.ascii
        if t:
            ch, col = t
            if self.ascii:
                ch = ch if ord(ch) < 128 else "*"
            if not self.color:
                return ("", ch)
            style = self.code(col, 38)
            if half:
                style += ";" + self.code(mix(top, bot, 0.5), 48)
            return (style, ch)
        if half:
            a, b = self.code(top, 38), self.code(bot, 38)
            if a == b:
                return ("4" + a[1:], " ")
            return (a + ";4" + b[1:], "▀")
        c = mix(top, bot, 0.5)
        lum = (c[0] * 0.35 + c[1] * 0.5 + c[2] * 0.15) / 255.0
        ramp = " .:-=+*#%@"
        ch = " " if lum < 0.07 else ramp[max(1, min(9, int(lum ** 0.75 * 11)))]
        if not self.color:
            return ("", ch)
        return (self.code((min(255, c[0] * 1.5), min(255, c[1] * 1.5),
                           min(255, c[2] * 1.5)), 38), ch)

    def draw(self, cv, ox, oy):
        """Bỏ qua ô gần như không đổi và chỉ gửi mã màu khi màu thật sự khác."""
        out = []
        fg = bg = None
        cx = cy = -1
        w, px, prev, txt = cv.w, cv.px, self.prev, cv.txt
        thr = self.thr
        for y in range(cv.h // 2):
            top_row, bot_row = 2 * y * w, (2 * y + 1) * w
            for x in range(w):
                a, b, t = px[top_row + x], px[bot_row + x], txt.get((x, y))
                old = prev.get((x, y))
                if (old is not None and old[2] == t
                        and abs(a[0] - old[0][0]) < thr and abs(a[1] - old[0][1]) < thr
                        and abs(a[2] - old[0][2]) < thr + 2 and abs(b[0] - old[1][0]) < thr
                        and abs(b[1] - old[1][1]) < thr and abs(b[2] - old[1][2]) < thr + 2):
                    continue
                prev[(x, y)] = (a, b, t)
                style, ch = self.cell(cv, x, y)
                if cy != y:
                    out.append("%s%d;%dH" % (ESC, oy + y + 1, ox + x + 1))
                elif cx != x:
                    out.append("%s%dC" % (ESC, x - cx))
                if style:
                    parts = style.split(";")
                    n = 5 if self.truecolor else 3
                    codes = []
                    for k in range(0, len(parts), n):
                        one = ";".join(parts[k:k + n])
                        if one[0] == "3":
                            if one != fg:
                                fg = one
                                codes.append(one)
                        elif one != bg:
                            bg = one
                            codes.append(one)
                    if codes:
                        out.append(ESC + ";".join(codes) + "m")
                out.append(ch)
                cx, cy = x + 1, y
        if not out:
            return ""
        return ESC + "?2026h" + ESC + "0m" + "".join(out) + ESC + "0m" + ESC + "?2026l"


def setup_console():
    """Bật ANSI + UTF-8 trên Windows. Trả về True nếu dùng được màu."""
    ok = True
    if os.name == "nt":
        try:
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.SetConsoleOutputCP(65001)
            handle = k32.GetStdHandle(-11)
            mode = ctypes.c_uint32()
            if k32.GetConsoleMode(handle, ctypes.byref(mode)):
                ok = bool(k32.SetConsoleMode(handle, mode.value | 0x0004))
            else:
                ok = False
        except Exception:
            ok = False
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    return ok


def supports_truecolor():
    env = os.environ
    if env.get("COLORTERM", "").lower() in ("truecolor", "24bit"):
        return True
    if env.get("WT_SESSION") or os.name == "nt":
        return True
    return env.get("TERM_PROGRAM", "") in ("iTerm.app", "vscode", "WezTerm", "ghostty")


def canvas_size(force_w=None, force_h=None):
    """Trả về (rộng, cao điểm ảnh, lề trái, lề trên, số dòng)."""
    s = shutil.get_terminal_size(fallback=(110, 32))
    cols = force_w or s.columns
    rows = force_h or s.lines
    w = max(40, min(MAX_COLS, cols - 1))
    r = max(16, min(MAX_ROWS, rows - 1))
    return w, r * 2, max(0, (cols - w) // 2), max(0, (rows - r) // 2), rows


# =========================================================================== #
# Cảnh intro
# =========================================================================== #
TITLE = "SAKURA TOOL"
SUB = "N E X U S   O P T I M I Z E R"
MODULES = ["Tổng quan", "Dọn dẹp", "Gaming Mode", "Tinh chỉnh", "App Optimizer",
           "Fixes", "Dịch vụ", "Tiến trình", "Mạng", "Sao lưu"]
DURATION = 10.0


def _scenery(w, h):
    cv = Canvas(w, h)
    hz = int(h * 0.74)
    cv.px = gradient(w, h, [(14, 6, 30), (46, 18, 62), (120, 44, 98), (232, 120, 150)], 0, hz)
    rng = random.Random(8)
    for _ in range(w * h // 110):
        cv.add(rng.randrange(w), rng.randrange(int(h * 0.45)), (255, 225, 240), rng.uniform(0.15, 0.8))
    mx, my, mr = w * 0.76, h * 0.22, h * 0.13
    glow(cv, mx, my, mr * 3.0, (255, 150, 190), 0.6)
    ellipse(cv, mx, my, mr, mr, (255, 232, 228))
    for dx, dy, r in ((-0.35, -0.2, 0.22), (0.3, 0.3, 0.17), (0.2, -0.4, 0.11)):
        ellipse(cv, mx + dx * mr, my + dy * mr, r * mr, r * mr, (240, 205, 214))
    noise = Noise(12)
    for base, amp, col in ((0.66, 0.24, (96, 48, 100)), (0.74, 0.18, (56, 26, 68))):
        for x in range(w):
            top = int(h * (base - amp * (noise.fbm(x / float(w), base, 5, 4) - 0.3)))
            rect(cv, x, top, x + 1, hz, col)

    rng = random.Random(2026)
    u = h / 84.0

    def bunch(x, y, spread, count):
        for _ in range(count):
            px_, py_ = x + rng.gauss(0, spread * u), y + rng.gauss(0, spread * u * 0.7)
            c = rng.choice(((255, 126, 182), (255, 183, 213), (226, 80, 146), (255, 222, 236)))
            for ox, oy in ((0, 0), (1, 0), (0, 1)):
                cv.set(px_ + ox, py_ + oy, c)

    def branch(x, y, ang, length, thick, depth):
        x1, y1 = x + math.cos(ang) * length, y + math.sin(ang) * length
        capsule(cv, x, y, x1, y1, thick, thick * 0.68, (58, 26, 36), 0.35)
        if depth <= 2:
            bunch((x + x1) / 2.0, (y + y1) / 2.0, 2.6, 16)
        if depth == 0:
            bunch(x1, y1, 3.0, 26)
            return
        for turn in (-0.5, 0.5):
            branch(x1, y1, ang + turn + rng.uniform(-0.25, 0.25), length * rng.uniform(0.70, 0.84),
                   max(0.5, thick * 0.64), depth - 1)

    branch(-2, h * 0.96, -1.30, h * 0.21, h * 0.032, 4)
    branch(w + 2, h * 0.06, 2.85, h * 0.17, h * 0.022, 3)
    return cv.px


def petals(cv, t):
    w, h = cv.w, cv.h
    rng = random.Random(41)
    for i in range(w // 3):
        x0, y0, sp = rng.random() * w, rng.random(), rng.uniform(0.06, 0.16)
        y = ((y0 + t * sp) % 1.0) * h
        x = (x0 + t * rng.uniform(2, 7) + math.sin(t * 1.8 + i) * 2.5) % w
        c = ((255, 126, 182), (255, 183, 213), (255, 225, 238))[i % 3]
        cv.set(x, y, c)
        if i % 3 == 0:
            cv.set(x + (1 if math.sin(t * 5 + i) > 0 else -1), y, mul(c, 0.8))


def _order():
    """Thứ tự lộn xộn và các lần đổi chỗ để xếp lại (bỏ qua khoảng trắng)."""
    slots = [i for i, ch in enumerate(TITLE) if ch != " "]
    rng = random.Random(3)
    perm = slots[:]
    for _ in range(60):
        rng.shuffle(perm)
        if all(a != b for a, b in zip(perm, slots)):
            break
    now = dict(zip(slots, perm))              # ô -> chữ đang đứng đó
    start, swaps = dict(now), []
    for s in slots:
        if now[s] != s:
            other = next(k for k in slots if now[k] == s)
            swaps.append((s, other))
            now[s], now[other] = now[other], now[s]
    return slots, start, swaps


def title(cv, t):
    w, h = cv.w, cv.h
    n = len(TITLE)
    cols = n * 6 - 1
    sc = max(1, min(int(w * 0.75) // cols, h // 40))
    x0, y0 = (w - cols * sc) / 2.0, h * 0.40
    slots, start, swaps = _order()
    slot = {li: s for s, li in start.items()}              # chữ -> ô
    hop = dict.fromkeys(slots, 0.0)
    for k, (a, b) in enumerate(swaps):
        p = clamp01((t - 4.0 - k * 0.32) / 0.3)
        if p <= 0:
            break
        la = next(li for li in slots if slot[li] == a)
        lb = next(li for li in slots if slot[li] == b)
        e = ease_io(p)
        hop[la], hop[lb] = -9 * sc * math.sin(math.pi * p), 9 * sc * math.sin(math.pi * p)
        slot[la], slot[lb] = (b, a) if p >= 1 else (lerp(a, b, e), lerp(b, a, e))
    rng = random.Random(17)
    for li in slots:
        fx, fy, delay = rng.uniform(0.05, 0.92) * w, rng.uniform(0.05, 0.68) * h, rng.uniform(0, 0.6)
        a = ease_io((t - 1.6 - delay) / 1.5)               # bay từ ngoài vào hàng
        if t < 0.8 + delay:
            continue
        x = lerp(fx + math.sin(t * 2 + li) * 3, x0 + slot[li] * 6 * sc, a)
        y = lerp(fy + math.cos(t * 1.7 + li) * 3, y0, a) + hop[li]
        right = t >= 4.0 and abs(slot[li] - li) < 0.01
        appear = smooth(0.8 + delay, 1.5 + delay, t)
        dots = [(rx, ry) for ry, row in enumerate(FONT[TITLE[li]])
                for rx, bit in enumerate(row) if bit == "1"]
        for rx, ry in dots:                                 # bóng đổ cho chữ rõ
            rect(cv, x + rx * sc + 1, y + ry * sc + 1, x + (rx + 1) * sc + 1,
                 y + (ry + 1) * sc + 1, (34, 8, 34))
        for rx, ry in dots:
            c = mix((255, 255, 255), (255, 126, 182), ry / 6.0) if right else (176, 150, 180)
            for yy in range(int(y + ry * sc), int(y + (ry + 1) * sc)):
                for xx in range(int(x + rx * sc), int(x + (rx + 1) * sc)):
                    cv.add(xx, yy, (0, 0, 0))
                    if 0 <= xx < w and 0 <= yy < h:
                        o = cv.px[yy * w + xx]
                        cv.px[yy * w + xx] = mix(o, c, appear)
    return int(y0 + 7 * sc)


def render(t, w, h, version, ascii_only=False):
    cv = Canvas(w, h)
    cv.px = cached("scenery", w, h, _scenery)[:]
    water_mirror(cv, h * 0.74, t, (36, 14, 48), 0.20)
    bottom = title(cv, t)
    petals(cv, t)
    row = bottom // 2 + 2
    text = SUB if len(SUB) < w - 2 else "NEXUS OPTIMIZER"
    shown = int(max(0.0, t - 6.0) * 30)
    cv.text(row, text[:shown], (255, 222, 236), x=(w - len(text)) // 2)
    if t > 7.2:
        cv.text(row + 2, "v" + version, (255, 160, 200))
    if t > 7.6:                                             # lướt qua các mục của tool
        i = min(len(MODULES) - 1, int((t - 7.6) / 0.2))
        name = MODULES[i]
        if ascii_only:
            name = unicodedata.normalize("NFD", name.replace("ị", "i")).encode("ascii", "ignore").decode()
        cv.text(h // 2 - 2, "·  %s  ·" % name if not ascii_only else "-  %s  -" % name, (255, 210, 230))
    fade = smooth(0.0, 1.2, t)
    if fade < 1.0:
        cv.px = [mul(c, fade) for c in cv.px]
    return cv


def play(screen, version, speed=1.0, fps=24):
    out = sys.stdout
    out.write(ESC + "?25l" + ESC + "0m" + ESC + "2J")
    size, rows = None, 24
    start = time.time()
    try:
        while True:
            now = time.time()
            t = min(DURATION, (now - start) * speed)
            w, h, ox, oy, rows = canvas_size()
            if (w, h, ox, oy) != size:
                size = (w, h, ox, oy)
                screen.reset()
                out.write(ESC + "0m" + ESC + "2J")
            out.write(screen.draw(render(t, w, h, version, screen.ascii), ox, oy))
            out.flush()
            if t >= DURATION:
                break
            time.sleep(max(0.0, 1.0 / fps - (time.time() - now)))
        time.sleep(0.6)
    except KeyboardInterrupt:                 # Ctrl+C = bỏ qua intro
        pass
    finally:
        out.write(ESC + "0m" + ESC + "%d;1H\n" % rows + ESC + "?25h")
        out.flush()
        time.sleep(0.4)                        # giữ khung kết một nhịp rồi mới clear
        out.write(ESC + "2J" + ESC + "H")      # chạy xong intro -> tự clear màn hình
        out.flush()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Intro Sakura Tool / NEXUS Optimizer")
    ap.add_argument("--run", metavar="EXE", help="mở tool sau khi intro xong (nhận cả file .py)")
    ap.add_argument("--version", default="4.6.0")
    ap.add_argument("--quick", action="store_true", help="nhanh gấp 1.6 lần")
    ap.add_argument("--256", dest="c256", action="store_true")
    ap.add_argument("--ascii", action="store_true")
    a = ap.parse_args(argv)
    if a.run and not os.path.isfile(a.run):
        sys.stderr.write("Không tìm thấy file: %s\n" % a.run)
        return 2
    size_ = shutil.get_terminal_size(fallback=(110, 32))
    if sys.stdout.isatty() and setup_console() and size_.columns >= 72 and size_.lines >= 24:
        screen = Screen(truecolor=not a.c256 and supports_truecolor(), ascii_only=a.ascii)
        play(screen, a.version, 1.6 if a.quick else 1.0)
    else:
        sys.stderr.write("Bỏ qua intro: cần Windows Terminal, cửa sổ tối thiểu 72x24.\n")
    if a.run:
        target = os.path.abspath(a.run)
        # [Patch] file .py -> chạy bằng chính Python đang dùng; file khác -> mở trực tiếp
        if target.lower().endswith(".py"):
            subprocess.Popen([sys.executable, target])
        else:
            subprocess.Popen([target])
    return 0


if __name__ == "__main__":
    sys.exit(main())
