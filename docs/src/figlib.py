# -*- coding: utf-8 -*-
"""Small Pillow-based drawing toolkit for enterprise-grade diagrams.

All coordinates in the helper functions are given in *final* pixels; the
canvas is created at SS times that size and downsampled once at save time,
which yields clean edges for lines and rounded corners.
"""
from __future__ import annotations

import os
from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor

# ----------------------------------------------------------------- palette
NAVY = (17, 32, 56)
NAVY_2 = (30, 48, 78)
BLUE = (26, 115, 232)
BLUE_D = (21, 87, 176)
SKY = (79, 195, 247)
LBLUE = (233, 241, 253)
LBLUE_2 = (214, 231, 252)
GREY = (100, 116, 139)
GREY_L = (148, 163, 184)
LGREY = (241, 245, 249)
MGREY = (226, 232, 240)
WHITE = (255, 255, 255)
TEXT = (30, 41, 59)
TEXT_L = (71, 85, 105)
GREEN = (5, 150, 105)
GREEN_L = (236, 253, 245)
AMBER = (217, 119, 6)
AMBER_L = (255, 251, 235)
RED = (220, 38, 38)
DARK_BG = (15, 17, 26)
CARD_BG = (26, 31, 58)

FONT_DIR = r"C:\Windows\Fonts"
_FONTS: dict[tuple[int, bool], ImageFont.FreeTypeFont] = {}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold)
    if key not in _FONTS:
        name = "msyhbd.ttc" if bold else "msyh.ttc"
        _FONTS[key] = ImageFont.truetype(
            os.path.join(FONT_DIR, name), size, index=0
        )
    return _FONTS[key]


def mono_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    key = (size, bold, "mono")
    if key not in _FONTS:
        name = "consolab.ttf" if bold else "consola.ttf"
        _FONTS[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    return _FONTS[key]


class Canvas:
    def __init__(self, w: int, h: int, bg=WHITE, font_scale=1.0):
        self.w, self.h = w, h
        self.fs = font_scale
        self.img = Image.new("RGB", (w * SS, h * SS), bg)
        self.d = ImageDraw.Draw(self.img)

    # ---------------------------------------------------------------- utils
    def _s(self, v):
        return v * SS

    def _box(self, box):
        return [int(round(v * SS)) for v in box]

    def text(self, xy, s, size=28, color=TEXT, bold=False, anchor="la",
             align="left", spacing=1.25, font_obj=None):
        f = font_obj or font(size * SS * self.fs, bold)
        self.d.multiline_text(
            (xy[0] * SS, xy[1] * SS), s, font=f, fill=color,
            anchor=anchor, align=align, spacing=int(size * SS * (spacing - 1))
        )

    def text_w(self, s, size=28, bold=False):
        f = font(size * SS * self.fs, bold)
        return self.d.textlength(s, font=f) / SS

    def mixed(self, xy, segments, size=16, color=TEXT, anchor="lm"):
        """Draw a line made of (text, kind) segments; kind is 'mono' or 'cjk'."""
        x, y = xy
        if anchor == "lm":
            cy = y
        else:
            cy = y
        for text, kind in segments:
            f = (mono_font(size * SS * self.fs) if kind == "mono" else font(size * SS * self.fs))
            self.d.text((x * SS, cy * SS), text, font=f, fill=color,
                        anchor="lm")
            x += self.d.textlength(text, font=f) / SS
        return x

    def rrect(self, box, r=14, fill=WHITE, outline=None, width=2, shadow=False):
        b = self._box(box)
        if shadow:
            off = int(5 * SS)
            sh = [b[0] + off, b[1] + off, b[2] + off, b[3] + off]
            self.d.rounded_rectangle(sh, radius=int(r * SS),
                                     fill=(226, 232, 240))
        self.d.rounded_rectangle(b, radius=int(r * SS), fill=fill,
                                 outline=outline,
                                 width=int(width * SS) if outline else 0)

    def line(self, pts, color=GREY, width=2, dash=None):
        p = [(x * SS, y * SS) for x, y in pts]
        if dash:
            self._dashed(p, color, width, dash)
        else:
            self.d.line(p, fill=color, width=int(width * SS), joint="curve")

    def _dashed(self, p, color, width, dash):
        on, off = dash
        for i in range(len(p) - 1):
            x1, y1 = p[i]
            x2, y2 = p[i + 1]
            dist = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            if dist == 0:
                continue
            ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
            t = 0.0
            while t < dist:
                a = t
                b = min(t + on * SS, dist)
                self.d.line([(x1 + ux * a, y1 + uy * a),
                             (x1 + ux * b, y1 + uy * b)],
                            fill=color, width=int(width * SS))
                t += (on + off) * SS

    def arrow(self, p1, p2, color=BLUE, width=2.5, head=11, dash=None,
              start_dot=False):
        import math
        if dash:
            self.line([p1, p2], color, width, dash)
        else:
            self.line([p1, p2], color, width)
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        h = head
        left = (p2[0] - h * math.cos(ang - 0.42),
                p2[1] - h * math.sin(ang - 0.42))
        right = (p2[0] - h * math.cos(ang + 0.42),
                 p2[1] - h * math.sin(ang + 0.42))
        self.d.polygon([(p2[0] * SS, p2[1] * SS),
                        (left[0] * SS, left[1] * SS),
                        (right[0] * SS, right[1] * SS)], fill=color)
        if start_dot:
            r = 3.2
            self.d.ellipse([(p1[0] - r) * SS, (p1[1] - r) * SS,
                            (p1[0] + r) * SS, (p1[1] + r) * SS], fill=color)

    def dot(self, xy, r=5, color=BLUE):
        self.d.ellipse([(xy[0] - r) * SS, (xy[1] - r) * SS,
                        (xy[0] + r) * SS, (xy[1] + r) * SS], fill=color)

    def circle_num(self, xy, n, r=15, fill=BLUE, fg=WHITE, size=20):
        self.d.ellipse([(xy[0] - r) * SS, (xy[1] - r) * SS,
                        (xy[0] + r) * SS, (xy[1] + r) * SS],
                       fill=fill, outline=WHITE, width=int(1.4 * SS))
        self.text(xy, str(n), size=size, color=fg, bold=True, anchor="mm")

    def save(self, path, quality=100):
        out = self.img.resize((self.w, self.h), Image.LANCZOS)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        out.save(path, quality=quality, dpi=(220, 220))
        return path


def badge(c: Canvas, xy, s, color=BLUE, fg=WHITE, size=18, padx=10, pady=4):
    w = c.text_w(s, size, True) + padx * 2
    h = size + pady * 2
    c.rrect([xy[0], xy[1], xy[0] + w, xy[1] + h], r=h / 2, fill=color)
    c.text((xy[0] + w / 2, xy[1] + h / 2 + 0.5), s, size=size, color=fg,
           bold=True, anchor="mm")
    return w, h
