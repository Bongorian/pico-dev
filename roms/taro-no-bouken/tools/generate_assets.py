#!/usr/bin/env python3
"""Generate Taro's ROM artwork, Storyware spreads, PDF and geometry headers."""
import argparse
import math
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT_FILES = {}


def find_font(family, weight, font_dir):
    stem = f"Noto{family}CJK"
    if font_dir:
        for candidate in (f"{stem}-{weight}.ttc", f"{stem}jp-{weight}.otf", f"{stem}JP-{weight}.otf"):
            path = font_dir / candidate
            if path.is_file():
                return path, 0
    else:
        try:
            found = subprocess.run(["fc-match", "-f", "%{family}\n%{file}\n%{index}",
                                    f"Noto {family} CJK JP:style={weight}"],
                                   check=True, capture_output=True, text=True).stdout.splitlines()
            matched, path, index = found
            if f"Noto {family} CJK JP" in matched and Path(path).is_file():
                return Path(path), int(index)
        except (OSError, ValueError, subprocess.CalledProcessError):
            pass
    raise ValueError(f"Noto {family} CJK JP {weight} was not found. Install it or pass --font-dir.")


@lru_cache(maxsize=64)
def font(family, weight, px):
    path, index = FONT_FILES[family, weight]
    return ImageFont.truetype(str(path), px, index=index)


def serif_b(px): return font("Serif", "Bold", px)
def serif_r(px): return font("Serif", "Regular", px)
def sans_r(px): return font("Sans", "Regular", px)
def sans_b(px): return font("Sans", "Bold", px)

# ------------------------------------------------------------- ROM palette
NAVY   = (0x18, 0x20, 0x38)
WHITE  = (0xF8, 0xF8, 0xF8)
SKY    = (0x40, 0xB8, 0xF8)
WATER  = (0x20, 0x78, 0xD0)
GRASS  = (0x40, 0xC8, 0x58)
DGREEN = (0x18, 0x90, 0x38)
YELLOW = (0xF8, 0xD8, 0x38)
ORANGE = (0xF8, 0x90, 0x28)
RED    = (0xE8, 0x40, 0x60)
BROWN  = (0xA0, 0x68, 0x38)
CREAM  = (0xF0, 0xC8, 0x98)
GRAY   = (0x90, 0x90, 0xA0)
CAVE   = (0x50, 0x40, 0x80)
PINK   = (0xF8, 0xA8, 0xC8)
CYAN   = (0x70, 0xE0, 0xE8)
SAND   = (0xE0, 0xB8, 0x70)
FUR    = (0xEF, 0xE3, 0xCC)
FUR_D  = (0xD9, 0xC6, 0xA2)
FACE   = (0xFD, 0xF4, 0xDD)
EYE    = (0x2A, 0x26, 0x22)
SHARED = [WHITE, SKY, WATER, GRASS, DGREEN, YELLOW, ORANGE, RED, BROWN,
          CREAM, GRAY, CAVE, PINK, CYAN, SAND]
ROM_BG = [SKY, SKY, SKY, CAVE, SKY, (0xF8, 0xB0, 0x50), NAVY]

# ------------------------------------------------------------- book style
INK    = (0x38, 0x33, 0x2B)
INK2   = (0x4A, 0x44, 0x3A)
MUTE   = (0x97, 0x83, 0x5F)
RULE   = (0xB4, 0x9B, 0x6B)
PAPER  = (0xF8, 0xF1, 0xDE)
PANEL  = (0xFC, 0xF6, 0xE3)
VERMIL = (0xC8, 0x50, 0x3C)
GOLD   = (0xE9, 0xB8, 0x3C)

# canvas colours: (name romaji, RGB) - index in list + 2 = VDP palette index
CANVAS_COLORS = [
    ("SUMI",     (0x3A, 0x36, 0x30)),
    ("AKA",      (0xD9, 0x4F, 0x3D)),
    ("ORENJI",   (0xE8, 0x86, 0x2E)),
    ("KIIRO",    (0xF0, 0xBE, 0x3C)),
    ("MIDORI",   (0x4E, 0x9A, 0x51)),
    ("MIZU",     (0x2E, 0x8C, 0x82)),
    ("AO",       (0x3D, 0x6F, 0xB8)),
    ("MURASAKI", (0x7A, 0x5F, 0xA0)),
    ("PINKU",    (0xE8, 0x8B, 0xB0)),
    ("CHA",      (0x96, 0x61, 0x3C)),
]
CV_PAPER_RGB = (0xFB, 0xF3, 0xDC)

def vdp(rgb):
    r, g, b = (v >> 5 for v in rgb)
    return (r << 1) | (g << 5) | (b << 9)

# tool layout on the book's last page (normalised 0..1), single source
TOOL_COLOR_X = [0.585, 0.665, 0.745, 0.825, 0.905]
TOOL_COLOR_Y = [0.36, 0.54]
TOOL_ERASER = (0.625, 0.74)
TOOL_PEN_X = [0.775, 0.845, 0.915]
TOOL_PEN_Y = 0.74

ROM_STAR_POS = [(0.50, 0.50), (0.80, 0.70), (0.30, 0.66), (0.72, 0.52),
                (0.53, 0.20), (0.70, 0.38), (0.36, 0.26)]
BOOK_STAR_POS = [(0.50, 0.50), (0.80, 0.68), (0.24, 0.66), (0.74, 0.50),
                 (0.70, 0.20), (0.80, 0.60), (0.40, 0.26)]
BOOK_TARO_POS = [(0.70, 0.72), (0.70, 0.82), (0.30, 0.58), (0.26, 0.84),
                 (0.72, 0.80), (0.64, 0.66), (0.26, 0.82)]
BOOK_TARO_SCALE = [1.5, 1.3, 1.15, 1.3, 1.25, 1.1, 1.25]
CARD_SIDE = [None, "L", "R", "R", "L", "L", None]
GUTTER = (0.44, 0.56)

# ---------------------------------------------------------------- helpers
class Ctx:
    def __init__(self, w, h):
        self.w, self.h = w, h
    def x(self, v): return v * self.w / 320.0
    def y(self, v): return v * self.h / 224.0
    def s(self, v): return v * self.w / 320.0

def star(d, cx, cy, r, fill=YELLOW, outline=NAVY, width=2):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    if outline is None:
        d.polygon(pts, fill=fill)
    else:
        d.polygon(pts, fill=fill, outline=outline, width=max(1, width))

def vgrad(size, top, bottom):
    w, h = size
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = np.array(top, dtype=np.float32)[None, None, :]
    b = np.array(bottom, dtype=np.float32)[None, None, :]
    arr = (a * (1 - t) + b * t).astype(np.uint8)
    return Image.fromarray(np.repeat(arr, w, axis=1), "RGB")

def grain(img, sigma=5.0, seed=7):
    rng = np.random.default_rng(seed)
    arr = np.asarray(img).astype(np.int16)
    noise = rng.normal(0, sigma, arr.shape[:2])[..., None]
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8))

def soft_ellipse(base, box, color=(0, 0, 0), alpha=70, blur=18):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=color + (alpha,))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))

def glow(base, cx, cy, r, color=(255, 240, 190), alpha=110):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r * 0.55)))

def sparkle(d, cx, cy, r, color=(255, 255, 255), width=2):
    d.line([cx - r, cy, cx + r, cy], fill=color, width=width)
    d.line([cx, cy - r, cx, cy + r], fill=color, width=width)
    r2 = r * 0.38
    d.line([cx - r2, cy - r2, cx + r2, cy + r2], fill=color, width=max(1, width - 1))
    d.line([cx - r2, cy + r2, cx + r2, cy - r2], fill=color, width=max(1, width - 1))

def tracked(d, xy, text, font, fill, tracking=0):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + tracking
    return x - tracking

def text_w(d, text, font, tracking=0):
    return sum(d.textlength(c, font=font) for c in text) + tracking * (len(text) - 1)

# ------------------------------------------------------------- soft Taro
def taro_soft(base, cx, feet, h_px, flip=False, pencil=False):
    """Jolly, rendered softly. h_px = body height in pixels."""
    s = h_px / 38.0
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    def X(v): return cx + (-v if flip else v) * s
    def Y(v): return feet - v * s
    soft_ellipse(base, [cx - 15 * s, feet - 2.5 * s, cx + 15 * s, feet + 1.5 * s],
                 alpha=64, blur=int(6 * s))
    # backpack
    d.rounded_rectangle([X(-19), Y(25), X(-9), Y(6)], 3 * s, fill=(0xD9, 0x5A, 0x44, 255))
    # feet + body
    d.ellipse([X(-11), Y(4), X(-1), Y(0)], fill=(0xD9, 0xC6, 0xA2, 255))
    d.ellipse([X(1), Y(4), X(11), Y(0)], fill=(0xD9, 0xC6, 0xA2, 255))
    d.rounded_rectangle([X(-15), Y(38), X(15), Y(1)], 13 * s, fill=FUR + (255,))
    # gentle bottom shade, clipped to the body by redrawing the body mask
    d.ellipse([X(-13.5), Y(13), X(13.5), Y(1.5)], fill=(0xE3, 0xD3, 0xB4, 255))
    # arms
    d.ellipse([X(-18), Y(22), X(-12), Y(8)], fill=FUR + (255,))
    d.ellipse([X(12), Y(22), X(18), Y(8)], fill=FUR + (255,))
    # face
    d.ellipse([X(-11), Y(36), X(11), Y(18)], fill=FACE + (255,))
    for ex in (-4.2, 4.2):
        e = -ex if flip else ex
        d.ellipse([X(e - 1.7), Y(28.5), X(e + 1.7), Y(25)], fill=EYE + (255,))
        d.ellipse([X(e - 1.0), Y(28.2), X(e + 0.1), Y(27.1)], fill=(255, 255, 255, 255))
    d.arc([X(-3), Y(24.5), X(3), Y(19.5)], 20, 160, fill=EYE + (255,), width=max(1, int(1.6 * s)))
    cheek = Image.new("RGBA", base.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(cheek)
    dc.ellipse([X(-10.5), Y(23.5), X(-6), Y(20.5)], fill=(0xF2, 0xA0, 0xB5, 200))
    dc.ellipse([X(6), Y(23.5), X(10.5), Y(20.5)], fill=(0xF2, 0xA0, 0xB5, 200))
    layer.alpha_composite(cheek.filter(ImageFilter.GaussianBlur(max(1, int(1.2 * s)))))
    if pencil:
        px, py = X(17), Y(10)
        d.polygon([(px, py), (px + 9 * s, py - 13 * s), (px + 12.5 * s, py - 9.5 * s),
                   (px + 3.5 * s, py + 3.5 * s)], fill=(0xE8, 0x86, 0x2E, 255))
        d.polygon([(px, py), (px + 2.6 * s, py - 3.8 * s), (px + 3.8 * s, py - 2.6 * s)],
                  fill=EYE + (255,))
    base.alpha_composite(layer)

# ------------------------------------------------- ROM scenes (from v2, unchanged)
def cloud(d, c, cx, cy, sc=1.0, col=WHITE):
    s = c.s(sc)
    d.ellipse([cx-22*s, cy-8*s, cx+2*s, cy+8*s], fill=col)
    d.ellipse([cx-8*s, cy-13*s, cx+16*s, cy+7*s], fill=col)
    d.ellipse([cx+4*s, cy-7*s, cx+24*s, cy+7*s], fill=col)

def tree(d, c, cx, base, sc=1.0):
    s = c.s(sc)
    d.rectangle([cx-3*s, base-16*s, cx+3*s, base], fill=BROWN, outline=NAVY, width=1)
    d.ellipse([cx-15*s, base-44*s, cx+15*s, base-12*s], fill=DGREEN, outline=NAVY, width=max(1, int(1.5*s)))
    d.ellipse([cx-10*s, base-54*s, cx+10*s, base-26*s], fill=GRASS, outline=NAVY, width=max(1, int(1.5*s)))

def house(d, c, hx, base, sc=1.0, night=False):
    s = c.s(sc)
    wall = CREAM if not night else (0xC8, 0xA8, 0x78)
    d.rectangle([hx, base-44*s, hx+64*s, base], fill=wall, outline=NAVY, width=max(1, int(2*s)))
    d.polygon([(hx-6*s, base-44*s), (hx+32*s, base-66*s), (hx+70*s, base-44*s)], fill=RED, outline=NAVY, width=max(1, int(2*s)))
    d.rectangle([hx+26*s, base-24*s, hx+40*s, base], fill=BROWN, outline=NAVY, width=max(1, int(2*s)))
    win = YELLOW if night else CYAN
    d.rectangle([hx+6*s, base-36*s, hx+18*s, base-24*s], fill=win, outline=NAVY, width=max(1, int(2*s)))
    d.rectangle([hx+46*s, base-36*s, hx+58*s, base-24*s], fill=win, outline=NAVY, width=max(1, int(2*s)))

# ------------------------------------------------- scenes (320x224 space)
# Scenery only: no Taro (ROM uses the sprite; the book draws its own Taro),
# stars only where the caller asks (ROM scenes use ROM_STAR_POS).

def scene(page, w, h, show_star=False):
    c = Ctx(w, h)
    img = Image.new("RGB", (w, h), SKY)
    d = ImageDraw.Draw(img)
    X, Y, S = c.x, c.y, c.s
    sp = ROM_STAR_POS[page]
    if page == 0:
        d.rectangle([0, Y(150), w, h], fill=GRASS)
        d.ellipse([X(258), Y(14), X(302), Y(58)], fill=YELLOW, outline=NAVY, width=2)
        cloud(d, c, X(60), Y(36)); cloud(d, c, X(180), Y(24), 0.7)
        house(d, c, X(36), Y(152), 1.15)
        d.polygon([(X(150), Y(224)), (X(196), Y(224)), (X(120), Y(150)), (X(150), Y(150))], fill=SAND)
        tree(d, c, X(268), Y(154), 1.1)
        if show_star: star(d, X(288), Y(120), S(10))
    elif page == 1:
        d.rectangle([0, Y(160), w, h], fill=DGREEN)
        d.rectangle([0, Y(150), w, Y(168)], fill=GRASS)
        for tx, ts in [(30, 1.3), (84, 1.0), (238, 1.25), (292, 0.95), (196, 0.8)]:
            tree(d, c, X(tx), Y(158), ts)
        d.polygon([(X(120), Y(224)), (X(190), Y(224)), (X(140), Y(158)), (X(168), Y(158))], fill=SAND)
        mx, my = X(256), Y(196)
        d.rectangle([mx-S(5), my-S(14), mx+S(5), my], fill=CREAM, outline=NAVY, width=2)
        d.pieslice([mx-S(15), my-S(30), mx+S(15), my-S(6)], 180, 360, fill=RED, outline=NAVY, width=2)
        if show_star: star(d, sp[0]*w, sp[1]*h, S(11))
        for fx, fy in [(52, 200), (110, 208), (286, 214)]:
            d.ellipse([X(fx)-S(3), Y(fy)-S(3), X(fx)+S(3), Y(fy)+S(3)], fill=PINK)
    elif page == 2:
        d.rectangle([0, Y(140), w, h], fill=WATER)
        d.rectangle([0, Y(132), w, Y(146)], fill=GRASS)
        d.rectangle([0, Y(206), w, h], fill=SAND)
        cloud(d, c, X(70), Y(30)); cloud(d, c, X(230), Y(20), 0.8)
        d.polygon([(X(96), Y(150)), (X(224), Y(150)), (X(236), Y(164)), (X(84), Y(164))], fill=BROWN, outline=NAVY, width=2)
        for bx in range(100, 224, 16):
            d.line([X(bx), Y(150), X(bx-4), Y(138)], fill=BROWN, width=max(2, int(S(3))))
        fx, fy = X(96), Y(168)
        d.ellipse([fx-S(14), fy-S(6), fx+S(10), fy+S(6)], fill=ORANGE, outline=NAVY, width=2)
        d.polygon([(fx+S(10), fy), (fx+S(20), fy-S(7)), (fx+S(20), fy+S(7))], fill=ORANGE, outline=NAVY, width=2)
        d.ellipse([fx-S(8), fy-S(2), fx-S(4), fy+S(2)], fill=NAVY)
        if show_star: star(d, sp[0]*w, sp[1]*h, S(11))
        for wx in (36, 150, 268):
            d.arc([X(wx), Y(182), X(wx+34), Y(196)], 0, 180, fill=CYAN, width=max(2, int(S(3))))
    elif page == 3:
        img = Image.new("RGB", (w, h), CAVE)
        d = ImageDraw.Draw(img)
        d.polygon([(0, h), (0, Y(60)), (X(60), Y(26)), (X(150), Y(48)), (X(230), Y(20)), (w, Y(56)), (w, h)], fill=(0x38, 0x2C, 0x60))
        d.polygon([(0, h), (0, Y(196)), (X(90), Y(178)), (X(210), Y(190)), (w, Y(176)), (w, h)], fill=(0x30, 0x24, 0x50))
        for sx, sy in [(50, 60), (120, 40), (272, 74), (200, 30)]:
            star(d, X(sx), Y(sy), S(4), fill=WHITE, outline=None, width=0)
        cxp, cyp = X(230), Y(150)
        d.polygon([(cxp-S(16), cyp+S(18)), (cxp-S(6), cyp-S(20)), (cxp+S(2), cyp-S(30)), (cxp+S(14), cyp-S(8)), (cxp+S(18), cyp+S(18))], fill=CYAN, outline=NAVY, width=2)
        d.polygon([(cxp-S(6), cyp+S(18)), (cxp-S(2), cyp-S(26)), (cxp+S(6), cyp+S(18))], fill=WHITE)
        if show_star: star(d, sp[0]*w, sp[1]*h, S(12))
    elif page == 4:
        d.polygon([(0, h), (0, Y(150)), (X(90), Y(52)), (X(160), Y(120)), (X(215), Y(38)), (X(300), Y(140)), (w, Y(128)), (w, h)], fill=GRAY, outline=NAVY, width=2)
        d.polygon([(X(196), Y(66)), (X(215), Y(38)), (X(234), Y(66)), (X(224), Y(58)), (X(215), Y(68)), (X(205), Y(58))], fill=WHITE)
        d.polygon([(X(76), Y(74)), (X(90), Y(52)), (X(104), Y(74)), (X(96), Y(66)), (X(90), Y(76)), (X(83), Y(66))], fill=WHITE)
        d.rectangle([0, Y(196), w, h], fill=GRASS)
        cloud(d, c, X(52), Y(30), 0.8); cloud(d, c, X(282), Y(52), 0.65)
        fx = X(215)
        d.line([fx, Y(38), fx, Y(8)], fill=NAVY, width=max(2, int(S(3))))
        d.polygon([(fx, Y(8)), (fx+S(20), Y(13)), (fx, Y(19))], fill=RED, outline=NAVY, width=1)
        if show_star: star(d, sp[0]*w, sp[1]*h, S(11))
        pts = [(X(30), Y(218)), (X(90), Y(186)), (X(66), Y(162)), (X(140), Y(128)), (X(168), Y(104)), (X(206), Y(52))]
        d.line(pts, fill=SAND, width=max(3, int(S(6))))
    elif page == 5:
        img = Image.new("RGB", (w, h), (0xF8, 0xB0, 0x50))
        d = ImageDraw.Draw(img)
        d.rectangle([0, Y(120), w, h], fill=WATER)
        d.ellipse([X(226), Y(58), X(286), Y(118)], fill=ORANGE, outline=NAVY, width=2)
        d.rectangle([0, Y(112), w, Y(122)], fill=(0xF8, 0xD8, 0x78))
        cloud(d, c, X(60), Y(34), 0.9, col=(0xF8, 0xE0, 0xB0)); cloud(d, c, X(160), Y(20), 0.6, col=(0xF8, 0xE0, 0xB0))
        for wx in (20, 120, 230):
            d.arc([X(wx), Y(150), X(wx+44), Y(166)], 0, 180, fill=CYAN, width=max(2, int(S(3))))
            d.arc([X(wx+16), Y(182), X(wx+60), Y(198)], 0, 180, fill=CYAN, width=max(2, int(S(3))))
        bx, by = X(196), Y(150)
        d.polygon([(bx-S(38), by), (bx+S(38), by), (bx+S(26), by+S(16)), (bx-S(26), by+S(16))], fill=BROWN, outline=NAVY, width=2)
        d.line([bx, by, bx, by-S(44)], fill=NAVY, width=max(2, int(S(3))))
        d.polygon([(bx, by-S(44)), (bx, by-S(4)), (bx+S(30), by-S(4))], fill=WHITE, outline=NAVY, width=2)
        if show_star: star(d, sp[0]*w, sp[1]*h, S(11))
    else:
        img = Image.new("RGB", (w, h), NAVY)
        d = ImageDraw.Draw(img)
        d.rectangle([0, Y(150), w, h], fill=(0x28, 0x50, 0x30))
        d.ellipse([X(262), Y(16), X(296), Y(50)], fill=(0xF8, 0xF0, 0xC0), outline=NAVY, width=2)
        d.ellipse([X(252), Y(12), X(282), Y(44)], fill=NAVY)
        for sx, sy in [(30, 30), (90, 56), (150, 24), (200, 64), (120, 84), (286, 96)]:
            star(d, X(sx), Y(sy), S(4), fill=WHITE, outline=None, width=0)
        house(d, c, X(40), Y(152), 1.15, night=True)
        tree(d, c, X(272), Y(154), 1.0)
        if show_star: star(d, sp[0]*w, sp[1]*h, S(13))
        for i in range(6):
            star(d, X(120 + i*16), Y(96 - (i % 2)*10), S(5), fill=YELLOW, outline=None, width=0)
    return img


def indexed(img, bg):
    pal = [bg] + SHARED[:14] + [NAVY]
    flat = [v for col in pal for v in col] + [0] * (768 - 16 * 3)
    q = Image.new("P", (1, 1)); q.putpalette(flat)
    return img.quantize(palette=q, dither=Image.Dither.NONE)


def taro_sprite_frame(kind):
    """32x32 Jolly frame. kind: 0 walk A, 1 walk B, 2 jump, 3 wave."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    oy = -2 if kind == 2 else 0
    A = (255,)
    # backpack behind left side
    d.rounded_rectangle([1, 13+oy, 6, 23+oy], 2, fill=RED+A, outline=FUR_D+A)
    # feet (walk frames alternate)
    if kind == 0:
        d.ellipse([8, 27, 15, 31], fill=FUR_D+A); d.ellipse([17, 27, 24, 31], fill=FUR_D+A)
    elif kind == 1:
        d.ellipse([9, 28, 16, 31], fill=FUR_D+A); d.ellipse([16, 26, 23, 30], fill=FUR_D+A)
    elif kind == 2:
        d.ellipse([9, 24, 15, 27], fill=FUR_D+A); d.ellipse([17, 24, 23, 27], fill=FUR_D+A)
    else:
        d.ellipse([8, 27, 15, 31], fill=FUR_D+A); d.ellipse([17, 27, 24, 31], fill=FUR_D+A)
    # body blob
    d.rounded_rectangle([5, 3+oy, 27, 29+oy], 9, fill=FUR+A, outline=FUR_D+A)
    # arms
    if kind == 2:
        d.ellipse([1, 5+oy, 6, 14+oy], fill=FUR+A, outline=FUR_D+A)
        d.ellipse([26, 5+oy, 31, 14+oy], fill=FUR+A, outline=FUR_D+A)
    elif kind == 3:
        d.ellipse([1, 14+oy, 6, 23+oy], fill=FUR+A, outline=FUR_D+A)
        d.ellipse([26, 3+oy, 31, 12+oy], fill=FUR+A, outline=FUR_D+A)
    else:
        d.ellipse([1, 14+oy, 6, 23+oy], fill=FUR+A, outline=FUR_D+A)
        d.ellipse([26, 14+oy, 31, 23+oy], fill=FUR+A, outline=FUR_D+A)
    # face
    d.ellipse([9, 5+oy, 23, 19+oy], fill=FACE+A)
    d.ellipse([12, 10+oy, 15, 14+oy], fill=EYE+A)
    d.ellipse([18, 10+oy, 21, 14+oy], fill=EYE+A)
    d.rectangle([13, 10+oy, 14, 11+oy], fill=WHITE+A)
    d.rectangle([19, 10+oy, 20, 11+oy], fill=WHITE+A)
    d.arc([14, 12+oy, 19, 17+oy], 20, 160, fill=EYE+A, width=1)
    d.ellipse([9, 14+oy, 12, 16+oy], fill=PINK+A)
    d.ellipse([21, 14+oy, 24, 16+oy], fill=PINK+A)
    return img


# ------------------------------------------------- book illustrations (v3)
def soft_tree(base, cx, base_y, s, dark, mid, light):
    d = ImageDraw.Draw(base)
    d.rectangle([cx - 3.2 * s, base_y - 17 * s, cx + 3.2 * s, base_y], fill=(0x6B, 0x4A, 0x35, 255))
    d.ellipse([cx - 16 * s, base_y - 46 * s, cx + 16 * s, base_y - 13 * s], fill=dark + (255,))
    d.ellipse([cx - 12 * s, base_y - 55 * s, cx + 12 * s, base_y - 25 * s], fill=mid + (255,))
    d.ellipse([cx - 7 * s, base_y - 52 * s, cx + 5 * s, base_y - 33 * s], fill=light + (255,))

def book_scene(page, w, h):
    if page == 1:
        base = vgrad((w, h), (0xDC, 0xEA, 0xD9), (0xF4, 0xED, 0xD8)).convert("RGBA")
        d = ImageDraw.Draw(base, "RGBA")
        for i, bx in enumerate(range(-20, w + 20, 74)):
            d.ellipse([bx, h * 0.40, bx + 96, h * 0.60], fill=(0xA9, 0xC2, 0x9C, 200))
        base.paste(vgrad((w, h), (0x86, 0xAC, 0x72), (0x5C, 0x8A, 0x52)), (0, int(h * 0.55)),
                   Image.new("L", (w, h), 0).point(lambda v: 0))
        ground = vgrad((w, int(h * 0.45)), (0x86, 0xAC, 0x72), (0x5C, 0x8A, 0x52))
        base.paste(ground, (0, int(h * 0.55)))
        d = ImageDraw.Draw(base, "RGBA")
        d.polygon([(w * 0.30, h), (w * 0.52, h), (w * 0.44, h * 0.56), (w * 0.37, h * 0.56)],
                  fill=(0xE4, 0xD3, 0xA8, 255))
        soft_tree(base, w * 0.15, h * 0.62, h / 210, (0x3E, 0x6B, 0x45), (0x4E, 0x7D, 0x55), (0x67, 0x95, 0x5F))
        soft_tree(base, w * 0.94, h * 0.60, h / 240, (0x3E, 0x6B, 0x45), (0x4E, 0x7D, 0x55), (0x67, 0x95, 0x5F))
        soft_tree(base, w * 0.585, h * 0.575, h / 330, (0x4E, 0x7D, 0x55), (0x67, 0x95, 0x5F), (0x86, 0xAC, 0x72))
        d.ellipse([w * 0.735, h * 0.735, w * 0.865, h * 0.815], fill=(0x4E, 0x7D, 0x55, 255))
        for sx, sy in [(0.08, 0.18), (0.22, 0.30), (0.38, 0.14), (0.66, 0.22)]:
            sparkle(d, w * sx, h * sy, h * 0.016, color=(255, 255, 255, 170), width=max(1, h // 170))
        return base
    if page == 2:
        base = vgrad((w, h), (0xD9, 0xE9, 0xEC), (0xF6, 0xEF, 0xE0)).convert("RGBA")
        d = ImageDraw.Draw(base, "RGBA")
        d.rectangle([0, h * 0.42, w, h * 0.52], fill=(0x9D, 0xBE, 0x9F, 255))
        for bx in range(10, w, 130):
            d.ellipse([bx, h * 0.36, bx + 74, h * 0.50], fill=(0x8F, 0xB4, 0x92, 255))
        water = vgrad((w, int(h * 0.50)), (0x5E, 0x93, 0xA8), (0x39, 0x68, 0x7C))
        base.paste(water, (0, int(h * 0.50)))
        d = ImageDraw.Draw(base, "RGBA")
        for i, (lx, ly, ln) in enumerate([(0.08, 0.60, 0.10), (0.55, 0.68, 0.13), (0.30, 0.80, 0.09),
                                          (0.72, 0.86, 0.12), (0.12, 0.90, 0.08), (0.88, 0.72, 0.07)]):
            d.line([w * lx, h * ly, w * (lx + ln), h * ly], fill=(255, 255, 255, 70), width=max(2, h // 90))
        deck = []
        for i in range(25):
            t = i / 24
            deck.append((w * (0.16 + 0.68 * t), h * (0.62 - 0.06 * math.sin(math.pi * t))))
        d.line(deck, fill=(0xA9, 0x74, 0x3F, 255), width=max(4, int(h * 0.035)))
        rail = [(x, y - h * 0.055) for x, y in deck]
        d.line(rail, fill=(0x8A, 0x5A, 0x30, 255), width=max(2, int(h * 0.014)))
        for t in (0.06, 0.30, 0.54, 0.78, 0.96):
            x = w * (0.16 + 0.68 * t)
            y = h * (0.62 - 0.06 * math.sin(math.pi * t))
            d.line([x, y - h * 0.055, x, y + h * 0.05], fill=(0x8A, 0x5A, 0x30, 255), width=max(2, int(h * 0.012)))
        fx, fy = w * 0.20, h * 0.78
        d.ellipse([fx - w * 0.045, fy - h * 0.035, fx + w * 0.035, fy + h * 0.035], fill=(0xE0, 0x8A, 0x4C, 255))
        d.polygon([(fx + w * 0.032, fy), (fx + w * 0.062, fy - h * 0.038), (fx + w * 0.062, fy + h * 0.038)],
                  fill=(0xE0, 0x8A, 0x4C, 255))
        d.ellipse([fx - w * 0.026, fy - h * 0.012, fx - w * 0.014, fy + h * 0.002], fill=INK + (255,))
        for rr_ in (0.05, 0.085):
            d.arc([fx - w * rr_, fy - h * rr_ * 0.5, fx + w * rr_, fy + h * rr_ * 0.5],
                  20, 160, fill=(255, 255, 255, 130), width=max(1, h // 160))
        return base
    if page == 3:
        base = vgrad((w, h), (0x22, 0x1D, 0x42), (0x39, 0x31, 0x5F)).convert("RGBA")
        d = ImageDraw.Draw(base, "RGBA")
        d.polygon([(0, 0), (w * 0.36, 0), (w * 0.22, h * 0.30), (0, h * 0.42)], fill=(0x1B, 0x17, 0x36, 255))
        d.polygon([(w, 0), (w * 0.62, 0), (w * 0.80, h * 0.26), (w, h * 0.40)], fill=(0x1B, 0x17, 0x36, 255))
        d.polygon([(0, h), (0, h * 0.80), (w * 0.45, h * 0.74), (w, h * 0.82), (w, h)], fill=(0x2A, 0x24, 0x50, 255))
        glow(base, w * 0.74, h * 0.58, h * 0.17, color=(255, 230, 170), alpha=95)
        cxp, cyb, cyt = w * 0.74, h * 0.80, h * 0.38
        d.polygon([(cxp - w * 0.055, cyb), (cxp - w * 0.018, cyt + h * 0.10), (cxp, cyt),
                   (cxp + w * 0.030, cyt + h * 0.14), (cxp + w * 0.058, cyb)], fill=(0x9A, 0xD6, 0xCE, 255))
        d.polygon([(cxp - w * 0.018, cyb), (cxp, cyt), (cxp + w * 0.012, cyb)], fill=(0xD8, 0xF2, 0xEC, 255))
        d.polygon([(cxp + w * 0.012, cyb), (cxp + w * 0.030, cyt + h * 0.14), (cxp + w * 0.058, cyb)],
                  fill=(0x6F, 0xB3, 0xAC, 255))
        for sx, sy in [(0.14, 0.30), (0.34, 0.20), (0.55, 0.32)]:
            d.line([w * sx, h * (sy - 0.10), w * sx, h * sy], fill=(0xBD, 0xD8, 0xE8, 120), width=max(1, h // 200))
            d.ellipse([w * sx - 2, h * sy - 2, w * sx + 2, h * sy + 2], fill=(0xBD, 0xD8, 0xE8, 200))
        for sx, sy in [(0.10, 0.12), (0.45, 0.08), (0.88, 0.14)]:
            star(d, w * sx, h * sy, h * 0.014, fill=(255, 255, 255, 220), outline=None, width=0)
        soft_ellipse(base, [w * 0.13, h * 0.80, w * 0.39, h * 0.90], color=(255, 230, 170), alpha=36, blur=26)
        return base
    if page == 4:
        base = vgrad((w, h), (0xCF, 0xE0, 0xEA), (0xF2, 0xE9, 0xD8)).convert("RGBA")
        d = ImageDraw.Draw(base, "RGBA")
        d.polygon([(0, h * 0.58), (w * 0.14, h * 0.30), (w * 0.28, h * 0.50), (w * 0.40, h * 0.36),
                   (w * 0.50, h * 0.58)], fill=(0x9D, 0xB4, 0xC6, 255))
        d.polygon([(w * 0.52, h * 0.88), (w * 0.70, h * 0.14), (w * 0.90, h * 0.88)], fill=(0x7C, 0x8A, 0x99, 255))
        d.polygon([(w * 0.70, h * 0.14), (w * 0.90, h * 0.88), (w * 0.75, h * 0.88)], fill=(0x68, 0x7A, 0x8C, 255))
        d.polygon([(w * 0.652, h * 0.248), (w * 0.70, h * 0.14), (w * 0.748, h * 0.248),
                   (w * 0.722, h * 0.208), (w * 0.70, h * 0.262), (w * 0.678, h * 0.208)],
                  fill=(0xF4, 0xF1, 0xE6, 255))
        d.line([(w * 0.575, h * 0.80), (w * 0.66, h * 0.62), (w * 0.60, h * 0.50), (w * 0.685, h * 0.33)],
               fill=(0xE4, 0xD3, 0xA8, 170), width=max(2, int(h * 0.016)))
        fx = w * 0.70
        d.line([fx, h * 0.14, fx, h * 0.048], fill=(0x4A, 0x3A, 0x2A, 255), width=max(2, int(h * 0.008)))
        d.polygon([(fx, h * 0.048), (fx + w * 0.075, h * 0.075), (fx, h * 0.105)], fill=VERMIL + (255,))
        meadow = vgrad((w, int(h * 0.16)), (0x86, 0xAC, 0x72), (0x67, 0x95, 0x5F))
        base.paste(meadow, (0, int(h * 0.85)))
        d = ImageDraw.Draw(base, "RGBA")
        d.polygon([(w * 0.52, h * 0.88), (w * 0.70, h * 0.14), (w * 0.90, h * 0.88), (w, h * 0.88),
                   (w, h), (0, h), (0, h * 0.88), (w * 0.40, h * 0.88)], fill=None)
        return base
    if page == 5:
        base = vgrad((w, h), (0xF4, 0xBC, 0x85), (0xEE, 0x9A, 0x70)).convert("RGBA")
        glow(base, w * 0.815, h * 0.30, h * 0.17, color=(255, 214, 130), alpha=130)
        d = ImageDraw.Draw(base, "RGBA")
        d.ellipse([w * 0.815 - h * 0.075, h * 0.225, w * 0.815 + h * 0.075, h * 0.375], fill=(0xF6, 0xC4, 0x53, 255))
        sea = vgrad((w, int(h * 0.48)), (0x3E, 0x7C, 0x8C), (0x2A, 0x5A, 0x68))
        base.paste(sea, (0, int(h * 0.52)))
        d = ImageDraw.Draw(base, "RGBA")
        d.rectangle([0, h * 0.505, w, h * 0.535], fill=(0xF6, 0xD9, 0xA8, 160))
        for i, (ry, rl, ra) in enumerate([(0.58, 0.05, 120), (0.65, 0.075, 95), (0.73, 0.045, 80),
                                          (0.82, 0.065, 60), (0.91, 0.04, 45)]):
            cx = w * 0.815 + ((i % 3) - 1) * w * 0.012
            d.line([cx - w * rl / 2, h * ry, cx + w * rl / 2, h * ry],
                   fill=(0xF6, 0xD9, 0xA8, ra), width=max(2, int(h * 0.012)))
        bx = w * 0.68
        d.polygon([(bx - w * 0.095, h * 0.66), (bx + w * 0.095, h * 0.66),
                   (bx + w * 0.062, h * 0.745), (bx - w * 0.062, h * 0.745)], fill=(0x7A, 0x4A, 0x30, 255))
        d.line([bx - w * 0.005, h * 0.66, bx - w * 0.005, h * 0.40], fill=(0x4A, 0x3A, 0x2A, 255),
               width=max(2, int(h * 0.009)))
        d.polygon([(bx - w * 0.005, h * 0.40), (bx - w * 0.005, h * 0.635), (bx + w * 0.075, h * 0.635)],
                  fill=(0xFB, 0xF3, 0xDC, 255))
        d.polygon([(bx - w * 0.005, h * 0.40), (bx + w * 0.045, h * 0.435), (bx - w * 0.005, h * 0.445)],
                  fill=VERMIL + (255,))
        for wx, wy in [(0.10, 0.66), (0.30, 0.78), (0.88, 0.82), (0.16, 0.90)]:
            d.arc([w * wx, h * wy, w * (wx + 0.09), h * (wy + 0.05)], 0, 180,
                  fill=(255, 255, 255, 110), width=max(1, h // 130))
        return base
    raise ValueError(page)

BOOK_TEXT = [
    (),
    ("あさの もりは しずか。", "ひかりの なかに、", "ほしが ねむっていた。"),
    ("さらさら ながれる かわ。", "すいめんの ひかりが、", "ほしの かたち だった。"),
    ("まっくらな どうくつ。", "しずくの おとが する。", "ほしが めを さました。"),
    ("やまの てっぺんは、", "くもが 近い ばしょ。", "はたの そばに ほし。"),
    ("ゆうぐれの うみ。", "なみが ゆっくり うたう。", "ほしは ふねの そば。"),
    ("たびの おわりは、", "おえかきの ページ。", "いろと ふでを えらんで、", "ノートに じゆうに かこう。"),
]
BOOK_TITLE = ["", "１ もり", "２ かわ", "３ どうくつ", "４ やま", "５ うみ", "６ おえかき"]

def spine_shade(base):
    w, h = base.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(9):
        a = int(30 * (1 - abs(i - 4) / 4.5))
        x0 = w * 0.5 + (i - 4) * w * 0.006
        d.rectangle([x0, 0, x0 + w * 0.006, h], fill=(24, 20, 44, max(0, a)))
    base.alpha_composite(layer)

def book_star(base, page):
    w, h = base.size
    sx, sy = BOOK_STAR_POS[page]
    glow(base, sx * w, sy * h, h * 0.085, color=(255, 236, 170), alpha=105)
    d = ImageDraw.Draw(base, "RGBA")
    d.ellipse([sx * w - h * 0.072, sy * h - h * 0.072, sx * w + h * 0.072, sy * h + h * 0.072],
              outline=(255, 255, 255, 215), width=max(2, h // 130))
    star(d, sx * w, sy * h, h * 0.050, fill=GOLD + (255,), outline=(0x8A, 0x6D, 0x1F, 255),
         width=max(1, h // 160))

def text_panel(base, page):
    w, h = base.size
    side = CARD_SIDE[page]
    pw, ph = w * 0.405, h * 0.455
    x0 = w * 0.028 if side == "L" else w * 0.972 - pw
    y0 = h * 0.53
    soft_ellipse(base, [x0 + pw * 0.06, y0 + ph * 0.86, x0 + pw * 0.94, y0 + ph * 1.05],
                 alpha=44, blur=14)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=h * 0.028, fill=PANEL + (248,))
    base.alpha_composite(layer)
    d = ImageDraw.Draw(base)
    ix = x0 + w * 0.026
    d.text((ix, y0 + h * 0.024), BOOK_TITLE[page], font=serif_b(int(h * 0.080)), fill=INK)
    ry = y0 + h * 0.118
    d.line([ix, ry, ix + w * 0.125, ry], fill=RULE, width=max(2, h // 170))
    y = y0 + h * 0.142
    for ln in BOOK_TEXT[page]:
        d.text((ix, y), ln, font=serif_r(int(h * 0.054)), fill=INK2)
        y += h * 0.086
    hy = y0 + h * 0.40
    star(d, ix + h * 0.016, hy + h * 0.020, h * 0.016, fill=GOLD, outline=(0x8A, 0x6D, 0x1F), width=1)
    d.text((ix + h * 0.045, hy), "ほしを さわってね", font=sans_r(int(h * 0.040)), fill=MUTE)

def book_spread(page, w, h):
    base = book_scene(page, w, h)
    base = grain(base.convert("RGB"), 4.5, seed=page * 3 + 1).convert("RGBA")
    tx, ty = BOOK_TARO_POS[page]
    taro_soft(base, tx * w, ty * h, BOOK_TARO_SCALE[page] * h * 0.24)
    if page >= 1:
        book_star(base, page)
    spine_shade(base)
    text_panel(base, page)
    return base.convert("RGB")

# ------------------------------------------------- palette page (page 6)
def palette_page(w, h):
    base = Image.new("RGBA", (w, h), PAPER + (255,))
    d = ImageDraw.Draw(base, "RGBA")
    step = int(w * 0.055)
    for gy in range(step // 2, h, step):
        for gx in range(step // 2, w, step):
            d.ellipse([gx - 1.5, gy - 1.5, gx + 1.5, gy + 1.5], fill=(0xE3, 0xD7, 0xB8, 160))
    d = ImageDraw.Draw(base)
    d.text((w * 0.05, h * 0.045), BOOK_TITLE[6], font=serif_b(int(h * 0.092)), fill=INK)
    ry = h * 0.155
    d.line([w * 0.05, ry, w * 0.175, ry], fill=RULE, width=max(2, h // 170))
    y = h * 0.185
    for ln in BOOK_TEXT[6]:
        d.text((w * 0.05, y), ln, font=serif_r(int(h * 0.050)), fill=INK2)
        y += h * 0.082
    # tools, drawn exactly where draw_tools.h hit-tests them
    d.text((w * 0.56, h * 0.235), "いろ", font=sans_b(int(h * 0.048)), fill=INK2)
    for i, (name, rgb) in enumerate(CANVAS_COLORS):
        cx = TOOL_COLOR_X[i % 5] * w
        cy = TOOL_COLOR_Y[i // 5] * h
        r = h * 0.058
        soft_ellipse(base, [cx - r * 0.9, cy + r * 0.55, cx + r * 0.9, cy + r * 1.15], alpha=40, blur=8)
        d = ImageDraw.Draw(base)
        shade = tuple(max(0, v - 46) for v in rgb)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb + (255,), outline=shade + (255,),
                  width=max(1, h // 170))
        d.ellipse([cx - r * 0.55, cy - r * 0.62, cx - r * 0.05, cy - r * 0.18],
                  fill=(255, 255, 255, 90))
    d.text((w * 0.56, h * 0.612), "けしゴム", font=sans_b(int(h * 0.042)), fill=INK2)
    ex, ey = TOOL_ERASER[0] * w, TOOL_ERASER[1] * h
    ew, eh = w * 0.105, h * 0.125
    soft_ellipse(base, [ex - ew * 0.42, ey + eh * 0.30, ex + ew * 0.42, ey + eh * 0.52], alpha=40, blur=8)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([ex - ew / 2, ey - eh / 2, ex + ew / 2, ey + eh / 2], radius=h * 0.016,
                        fill=(0xE9, 0xD5, 0xCE, 255), outline=(0xC4, 0xA8, 0x9E, 255), width=max(1, h // 170))
    d.rounded_rectangle([ex - ew / 2, ey - eh / 2, ex + ew / 2, ey - eh * 0.08], radius=h * 0.016,
                        fill=(0xB9, 0xCB, 0xD6, 255))
    d.rectangle([ex - ew / 2, ey - eh * 0.22, ex + ew / 2, ey - eh * 0.08], fill=(0xB9, 0xCB, 0xD6, 255))
    d.text((w * 0.735, h * 0.612), "ふでの ふとさ", font=sans_b(int(h * 0.042)), fill=INK2)
    for i, lw in enumerate((0.006, 0.014, 0.026)):
        cx = TOOL_PEN_X[i] * w
        cy = TOOL_PEN_Y * h
        ln = w * 0.052
        wd = max(2, int(h * lw))
        d.line([cx - ln / 2, cy, cx + ln / 2, cy], fill=INK + (255,), width=wd)
        d.ellipse([cx - ln / 2 - wd / 2, cy - wd / 2, cx - ln / 2 + wd / 2, cy + wd / 2], fill=INK + (255,))
        d.ellipse([cx + ln / 2 - wd / 2, cy - wd / 2, cx + ln / 2 + wd / 2, cy + wd / 2], fill=INK + (255,))
    d.text((w * 0.56, h * 0.90), "タッチして えらんでね",
           font=sans_r(int(h * 0.036)), fill=MUTE)
    # Taro drawing, lower left, with his squiggle
    d.line([(w * 0.335, h * 0.815), (w * 0.36, h * 0.79), (w * 0.385, h * 0.825),
            (w * 0.41, h * 0.795), (w * 0.425, h * 0.815)], fill=INK + (255,), width=max(2, int(h * 0.008)))
    tx, ty = BOOK_TARO_POS[6]
    taro_soft(base, tx * w, ty * h, BOOK_TARO_SCALE[6] * h * 0.24, pencil=True)
    book_star(base, 6)
    spine_shade(base)
    return grain(base.convert("RGB"), 3.5, seed=42).convert("RGBA").convert("RGB")

# ------------------------------------------------- cover (single page)
def cover_art(w, h):
    base = Image.new("RGBA", (w, h), PAPER + (255,))
    d = ImageDraw.Draw(base, "RGBA")
    tracked(d, (52, 56), "ほしの かけらを さがす たび", sans_r(30), MUTE, tracking=6)
    acx, aw = w * 0.475, w * 0.52
    atop, abot = h * 0.115, h * 0.80
    d.rounded_rectangle([acx - aw / 2, atop + aw / 2, acx + aw / 2, abot], radius=0, fill=(0x2C, 0x31, 0x53, 255))
    d.ellipse([acx - aw / 2, atop, acx + aw / 2, atop + aw], fill=(0x2C, 0x31, 0x53, 255))
    rng = np.random.default_rng(11)
    for _ in range(46):
        sx = acx + rng.uniform(-aw / 2 + 26, aw / 2 - 26)
        sy = rng.uniform(atop + 30, abot - 150)
        if abs(sx - acx) < 66 and sy < h * 0.40:
            continue
        r = rng.uniform(1.2, 3.0)
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255, int(rng.uniform(120, 235))))
    glow(base, acx, h * 0.315, 74, color=(255, 226, 150), alpha=120)
    d = ImageDraw.Draw(base, "RGBA")
    star(d, acx, h * 0.315, 40, fill=GOLD + (255,), outline=(0x8A, 0x6D, 0x1F, 255), width=3)
    for sx, sy, sr in [(acx - aw * 0.30, h * 0.24, 13), (acx + aw * 0.31, h * 0.42, 11),
                       (acx - aw * 0.33, h * 0.47, 9)]:
        sparkle(d, sx, sy, sr, color=(255, 255, 255, 220), width=3)
    taro_soft(base, acx, h * 0.815, h * 0.345)
    # vertical title on the right
    d = ImageDraw.Draw(base)
    f = serif_b(84)
    tx = w * 0.885
    ty = h * 0.108
    for ch in "たろうのぼうけん":
        tw = d.textlength(ch, font=f)
        d.text((tx - tw / 2, ty), ch, font=f, fill=INK)
        ty += 97
    d.line([52, h * 0.905, w - 52, h * 0.905], fill=RULE, width=2)
    d.text((52, h * 0.922), "たろう さく", font=sans_r(27), fill=INK2)
    rt = "ピコの えほん"
    d.text((w - 52 - d.textlength(rt, font=sans_r(27)), h * 0.922), rt, font=sans_r(27), fill=INK2)
    return grain(base.convert("RGB"), 4.0, seed=3)

# ------------------------------------------------- main
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-dir", type=Path, help="directory with Noto CJK JP Regular and Bold fonts")
    args = parser.parse_args()
    try:
        for family in ("Sans", "Serif"):
            for weight in ("Regular", "Bold"):
                FONT_FILES[family, weight] = find_font(family, weight, args.font_dir)
    except ValueError as error:
        parser.error(str(error))

    (ROOT / "res/image").mkdir(parents=True, exist_ok=True)
    (ROOT / "res/sprite").mkdir(parents=True, exist_ok=True)
    (ROOT / "book/print").mkdir(parents=True, exist_ok=True)
    for p in range(6):
        indexed(scene(p, 320, 224, show_star=True), ROM_BG[p]).save(ROOT / f"res/image/scene{p}.png")
    for p in range(1, 6):
        book_spread(p, 904, 500).save(ROOT / f"book/print/spread{p}.png")
        book_spread(p, 452, 250).save(ROOT / f"book/spread{p}.png")
    palette_page(904, 500).save(ROOT / "book/print/spread6.png")
    palette_page(452, 250).save(ROOT / "book/spread6.png")
    cover = cover_art(904, 1000)
    cover.save(ROOT / "book/print/cover.png")
    cover.resize((226, 250), Image.Resampling.LANCZOS).save(ROOT / "book/cover.png")
    sheet = Image.new("RGBA", (128, 32), (0, 0, 0, 0))
    for i in range(4):
        sheet.paste(taro_sprite_frame(i), (i * 32, 0))
    spal = [(0, 0, 0), FUR_D, FUR, FACE, EYE, RED, PINK, WHITE]
    idx = Image.new("P", sheet.size)
    idx.putpalette([v for col in spal for v in col] + [0] * (768 - len(spal) * 3))
    px, out = sheet.load(), idx.load()
    lookup = {col: i for i, col in enumerate(spal)}
    for yy in range(sheet.height):
        for xx in range(sheet.width):
            r, g, b, a = px[xx, yy]
            out[xx, yy] = 0 if a < 128 else lookup[(r, g, b)]
    idx.save(ROOT / "res/sprite/taro.png")
    # headers
    lines = ["#ifndef _STAR_POS_H_", "#define _STAR_POS_H_", "",
             "/* normalised BOOK star position per page (x1000); pages 1..6 collectible.",
             "   Positions keep clear of the book's centre gutter (0.44..0.56). */",
             "static const u16 starX1000[7] = {" + ", ".join(str(int(x * 1000)) for x, _ in BOOK_STAR_POS) + "};",
             "static const u16 starY1000[7] = {" + ", ".join(str(int(y * 1000)) for _, y in BOOK_STAR_POS) + "};",
             "", "#endif"]
    (ROOT / "inc/star_pos.h").write_text("\n".join(lines) + "\n")
    taro_pos = [(168, 196), (140, 200), (160, 148), (88, 188), (120, 168), (194, 148), (170, 192)]
    lines = ["#ifndef _TARO_POS_H_", "#define _TARO_POS_H_", "",
             "static const s16 taroStartX[7] = {" + ", ".join(str(v[0]) for v in taro_pos) + "};",
             "static const s16 taroFeetY[7] = {" + ", ".join(str(v[1]) for v in taro_pos) + "};",
             "", "#endif"]
    (ROOT / "inc/taro_pos.h").write_text("\n".join(lines) + "\n")
    # draw_tools.h from the same tables the palette page is drawn from
    rows = []
    for i, (name, rgb) in enumerate(CANVAS_COLORS):
        cx = int(TOOL_COLOR_X[i % 5] * 1000)
        cy = int(TOOL_COLOR_Y[i // 5] * 1000)
        rows.append((cx - 38, cy - 75, cx + 38, cy + 75, 0, i + 2))
    ex, ey = int(TOOL_ERASER[0] * 1000), int(TOOL_ERASER[1] * 1000)
    rows.append((ex - 55, ey - 75, ex + 55, ey + 75, 1, 1))
    for i, px_ in enumerate(TOOL_PEN_X):
        cx = int(px_ * 1000)
        rows.append((cx - 32, ey - 75, cx + 32, ey + 75, 2, i))
    pal = [vdp(CV_PAPER_RGB)] + [vdp(rgb) for _, rgb in CANVAS_COLORS]
    lines = ["#ifndef _DRAW_TOOLS_H_", "#define _DRAW_TOOLS_H_", "",
             "/* Generated from the same tables that draw the book's last page",
             "   (tools/generate_assets.py) - do not edit by hand.",
             "   Canvas palette as VDP colours; book swatches use the same RGB. */"]
    names = ["paper", "ink", "red", "orange", "yellow", "green", "teal", "blue", "purple", "pink", "brown"]
    for i, v in enumerate(pal):
        lines.append(f"#define CV_COL_{i:<2} 0x{v:04X}   /* {names[i]} (palette index {i + 1}) */")
    lines += ["", "/* Tool hit rects on the book's last page, normalised 0..1000.",
              "   kind: 0 = colour (value = palette index), 1 = eraser, 2 = pen radius */",
              "typedef struct { u16 x0, y0, x1, y1; u8 kind, value; } DrawTool;",
              "static const DrawTool drawTools[] = {"]
    for r in rows:
        lines.append("    { %d, %d, %d, %d, %d, %d }," % r)
    lines += ["};", f"#define DRAW_TOOL_COUNT {len(rows)}", "", "#endif"]
    (ROOT / "inc/draw_tools.h").write_text("\n".join(lines) + "\n")
    # printable PDF: cover (single page), spreads 1-6, how-to
    pages = [cover]
    for p in range(1, 7):
        pages.append(Image.open(ROOT / f"book/print/spread{p}.png").convert("RGB"))
    howto = Image.new("RGB", (904, 500), PANEL)
    hd = ImageDraw.Draw(howto)
    hd.text((48, 36), "あそびかた", font=serif_b(46), fill=VERMIL)
    notes = [
        "１. ROM（Taro Adventure.BIN）と おなじ なまえの 本（.PBK）を",
        "　　SDカードの ROMS/PICO/ に いれてね。",
        "２. Picobrain で ROMを えらぶと、本が ひらきます。",
        "　　ページを めくると、がめんと おんがくが かわります。",
        "３. 本の ほしを ペンで さわると、かけらが あつまります。",
        "　　本と がめんの えは、おなじで なくても だいじょうぶ。",
        "４. さいごの ページは おえかき ページ。",
        "　　本の いろ・けしゴム・ふでの ふとさを ペンで えらんで、",
        "　　下の パッドで さわると、がめんの ノートに えが かけます。",
        "　　あかボタンで ノートを ぜんぶ けせます。",
        "５. あかボタン（おえかき 以外）で 曲を さいしょから、",
        "　　あおボタンで おんがく オン／オフ。",
        "",
        "おんげんは ピコの FM（YM2612）と PSG だけです。",
    ]
    y = 112
    for n in notes:
        hd.text((48, y), n, font=sans_r(27), fill=INK)
        y += 37
    pages.append(howto)
    pages[0].save(ROOT / "book/taro-no-bouken-book.pdf", save_all=True,
                  append_images=pages[1:], resolution=150.0)
    print("Regenerated Taro assets and geometry")

if __name__ == "__main__":
    main()
