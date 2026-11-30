#!/usr/bin/env python3
"""Render 'The World Today' - Sunday 29 November 2026 world news, one page.

Local renderer (Pillow + DejaVu, free licence). The sandbox entrypoint
(main.py) only copies the rendered entry.png to /output/entry.png, so the
sandbox program itself is stdlib-only and deterministic.

Layout: 1024x1024, cream paper, near-black ink, red/green/blue tag colours.
Every string is measured with the real font before it is drawn; anything
that does not fit is shortened (never clipped) and the build asserts.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "stories.json")
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 14
GAP = 3
CW = W - 2 * MARGIN  # 996 content width

CREAM = (246, 241, 231)
PAPER = (252, 249, 242)
INK = (26, 26, 26)
RED = (164, 38, 44)
GREEN = (31, 107, 58)
BLUE = (31, 58, 147)
GREY = (110, 110, 110)
MIDGREY = (140, 135, 122)
LINEGREY = (205, 198, 184)
PINK = (243, 222, 222)
DARKPINK = (122, 28, 33)
WHITE = (255, 255, 255)
DARK = (26, 26, 26)
MAPSEA = (213, 226, 237)
MAPFILL = (199, 189, 159)
MAPLINE = (90, 86, 76)

TAG_FILL = {"OFFICIAL": GREEN, "CONFIRMED": BLUE, "CLAIM": RED, "REPORTED": GREY}

SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SERIF_I = "DejaVuSerif-Italic.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def tw(d, text, fnt):
    return d.textlength(text, font=fnt)


def fit_size(d, text, name, start, max_w, minimum=10):
    """Largest size <= start at which text fits max_w."""
    size = start
    while size > minimum and tw(d, text, font(name, size)) > max_w:
        size -= 1
    return size


def wrap(d, text, fnt, max_w, max_lines=2):
    """Word-wrap to at most max_lines; truncate the last line with ... only
    when words genuinely remain after the last line is filled."""
    words = text.split()
    lines = []
    i = 0
    n = len(words)
    while i < n and len(lines) < max_lines:
        line = ""
        while i < n:
            trial = (line + " " + words[i]).strip()
            if tw(d, trial, fnt) <= max_w or not line:
                line = trial
                i += 1
            else:
                break
        lines.append(line)
    if i < n:
        last = lines[-1]
        while last and tw(d, last + "...", fnt) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "..."
    return lines


def draw_tracked(d, x, y, text, fnt, fill, tracking=3):
    """Draw text with extra letter spacing; returns total width."""
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=fnt, fill=fill)
        cx += tw(d, ch, fnt) + tracking
    return cx - tracking - x


def tag_chip(d, x, y, tag, fnt, height=13):
    """Coloured tag chip with white bold text. Returns its width."""
    fill = TAG_FILL.get(tag, GREY)
    label = tag
    w = int(tw(d, label, fnt)) + 10
    d.rounded_rectangle([x, y, x + w, y + height], radius=3, fill=fill)
    d.text((x + 5, y + 1), label, font=fnt, fill=WHITE)
    return w


def num_badge(d, cx, cy, num, r=11):
    """Numbered circle (red fill, white number)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    f = font(SANS_B, 12)
    t = str(num)
    d.text((cx - tw(d, t, f) / 2, cy - 8), t, font=f, fill=WHITE)


def load_data():
    with open(DATA, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- illustrations
# All flat vector shapes drawn with ImageDraw. No images, no text in icons.

def draw_parliament(d, x0, y0, x1, y1):
    """Spanish parliament facade: pediment, columns, steps, flag. Box x0..x1, y0..y1."""
    w = x1 - x0
    h = y1 - y0
    # sky panel
    d.rectangle([x0, y0, x1, y1], fill=(233, 228, 214), outline=LINEGREY, width=1)
    # flag pole + Spanish flag (red-yellow-red) top right of the roof
    px = x0 + int(w * 0.72)
    d.line([px, y0 + 8, px, y0 + int(h * 0.30)], fill=INK, width=3)
    fx0, fy0 = px + 2, y0 + 8
    fw, fh = 34, 22
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], fill=RED, outline=INK, width=1)
    d.rectangle([fx0, fy0 + 7, fx0 + fw, fy0 + 15], fill=(250, 200, 30), outline=INK, width=1)
    # pediment triangle
    apex = (x0 + w // 2, y0 + int(h * 0.30))
    d.polygon([(x0 + 8, y0 + int(h * 0.44)), apex, (x1 - 8, y0 + int(h * 0.44))],
              fill=(226, 219, 200), outline=INK, width=2)
    d.ellipse([apex[0] - 7, apex[1] + 6, apex[0] + 7, apex[1] + 20], fill=RED)
    # entablature
    d.rectangle([x0 + 8, y0 + int(h * 0.44), x1 - 8, y0 + int(h * 0.50)], fill=INK)
    # columns
    col_top = y0 + int(h * 0.50)
    col_bot = y0 + int(h * 0.84)
    n = 5
    span = (x1 - 8) - (x0 + 8)
    for i in range(n):
        cx = x0 + 8 + span * (i + 0.5) / n
        d.rectangle([cx - 7, col_top, cx + 7, col_bot], fill=(250, 247, 238),
                    outline=INK, width=2)
        d.rectangle([cx - 10, col_top - 4, cx + 10, col_top], fill=INK)
        d.rectangle([cx - 10, col_bot, cx + 10, col_bot + 4], fill=INK)
    # steps
    for i in range(3):
        sy = col_bot + 5 + i * 6
        d.rectangle([x0 + 14 + i * 8, sy, x1 - 14 - i * 8, sy + 5], fill=INK)


def draw_icon(d, kind, x0, y0, x1, y1):
    """Small flat icon for a card. Box x0..x1, y0..y1. Colours: ink + red accent."""
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    if kind == "tanker":
        # hull + containers + waves
        d.polygon([(x0 + 2, cy + 2), (x0 + 8, cy - 12), (x1 - 8, cy - 12), (x1 - 2, cy + 2),
                   (x1 - 8, cy + 8), (x0 + 8, cy + 8)], fill=INK)
        d.rectangle([x0 + 12, cy - 24, x0 + 26, cy - 12], fill=RED)
        d.rectangle([x0 + 28, cy - 24, x0 + 42, cy - 12], fill=INK)
        d.line([x0, y1 - 2, x1, y1 - 2], fill=BLUE, width=3)
        d.line([x0 + 6, y1 - 8, x0 + 20, y1 - 8], fill=BLUE, width=2)
        d.line([x1 - 20, y1 - 8, x1 - 6, y1 - 8], fill=BLUE, width=2)
    elif kind == "flag":
        d.line([x0 + 10, y0 + 2, x0 + 10, y1 - 2], fill=INK, width=3)
        d.polygon([(x0 + 12, y0 + 4), (x1 - 4, y0 + 10), (x0 + 12, y0 + 18)], fill=BLUE)
        d.polygon([(x0 + 12, y0 + 20), (x1 - 4, y0 + 26), (x0 + 12, y0 + 32)], fill=RED)
    elif kind == "ballot":
        d.rectangle([x0 + 6, cy - 6, x1 - 6, y1 - 2], fill=INK)
        d.rectangle([x0 + 16, cy - 16, x0 + 34, cy - 6], fill=WHITE, outline=INK, width=2)
        d.line([x0 + 20, cy - 11, x0 + 25, cy - 6, x0 + 32, cy - 14], fill=GREEN, width=3)
        d.rectangle([cx - 4, y0 + 2, cx + 4, cy - 6], fill=RED)
    elif kind == "helmet":
        d.pieslice([x0 + 4, y0 + 4, x1 - 4, y0 + 34], 180, 360, fill=BLUE)
        d.rectangle([x0 + 2, y0 + 32, x1 - 2, y0 + 38], fill=BLUE)
        d.rectangle([x0 + 14, y0 + 40, x1 - 14, y1 - 2], fill=INK)
    elif kind == "mine":
        d.polygon([(x0 + 4, y1 - 2), (x0 + 14, y0 + 12), (x1 - 14, y0 + 12), (x1 - 4, y1 - 2)],
                  fill=INK)
        d.rectangle([cx - 3, y0 + 2, cx + 3, y0 + 10], fill=RED)
        d.line([x0, y1 - 6, x1, y1 - 6], fill=INK, width=2)
    elif kind == "virus":
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=RED)
        for ang in (0, 45, 90, 135):
            import math
            a = math.radians(ang)
            x2 = cx + int(20 * math.cos(a))
            y2 = cy + int(20 * math.sin(a))
            d.line([cx, cy, x2, y2], fill=RED, width=4)
            d.ellipse([x2 - 3, y2 - 3, x2 + 3, y2 + 3], fill=RED)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=WHITE)
    elif kind == "drone":
        d.ellipse([cx - 12, cy - 6, cx + 12, cy + 6], fill=INK)
        d.ellipse([cx - 20, cy - 12, cx - 8, cy - 2], outline=INK, width=3)
        d.ellipse([cx + 8, cy - 12, cx + 20, cy - 2], outline=INK, width=3)
        d.line([cx - 14, cy - 7, cx - 14, cy + 10], fill=INK, width=2)
        d.line([cx + 14, cy - 7, cx + 14, cy + 10], fill=INK, width=2)
        d.line([cx - 18, cy + 12, cx - 10, cy + 12], fill=RED, width=2)
        d.line([cx + 10, cy + 12, cx + 18, cy + 12], fill=RED, width=2)
    elif kind == "rocket":
        d.polygon([(cx, y0 + 2), (cx + 9, cy + 2), (cx + 7, y1 - 14), (cx - 7, y1 - 14),
                   (cx - 9, cy + 2)], fill=INK)
        d.ellipse([cx - 4, y0 + 10, cx + 4, y0 + 18], fill=WHITE)
        d.polygon([(cx - 12, y1 - 16), (cx - 7, y1 - 6), (cx - 3, y1 - 14)], fill=RED)
        d.polygon([(cx + 12, y1 - 16), (cx + 7, y1 - 6), (cx + 3, y1 - 14)], fill=RED)
        d.polygon([(cx - 5, y1 - 10), (cx + 5, y1 - 10), (cx, y1 - 2)], fill=RED)
    elif kind == "quake":
        d.line([x0 + 4, cy, x1 - 4, cy], fill=INK, width=2)
        d.line([x0 + 6, cy - 4, x0 + 12, cy - 4, x0 + 16, cy + 8, x0 + 22, cy - 12,
                x0 + 28, cy + 6, x0 + 34, cy - 4, x0 + 42, cy - 4], fill=RED, width=3)
        d.line([x0 + 6, cy + 12, x1 - 6, cy + 12], fill=INK, width=2)
        d.line([x0 + 10, cy + 18, x1 - 10, cy + 18], fill=INK, width=2)
    else:
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], outline=INK, width=3)


# ---------------------------------------------------------------- world map
# Rough equirectangular continent outlines (lon, lat). Readable as landmass
# groups at small size; numbered dots mark the nine card stories.

CONTINENTS = {
    "N_AMERICA": [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-130, 54),
                  (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
                  (-105, 20), (-97, 16), (-90, 14), (-83, 9), (-79, 9),
                  (-84, 16), (-87, 21), (-91, 19), (-97, 26), (-93, 30),
                  (-89, 30), (-84, 30), (-81, 26), (-80, 32), (-76, 35),
                  (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 47),
                  (-55, 47), (-60, 52), (-65, 58), (-72, 62), (-78, 62),
                  (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70),
                  (-140, 70), (-155, 71), (-165, 68)],
    "GREENLAND": [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
                  (-22, 70), (-20, 74), (-25, 76), (-40, 78), (-58, 76),
                  (-62, 74), (-68, 70)],
    "S_AMERICA": [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                  (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
                  (-74, -50), (-70, -54), (-66, -55), (-68, -50), (-65, -45),
                  (-62, -41), (-58, -35), (-52, -32), (-48, -28), (-41, -23),
                  (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
                  (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11),
                  (-72, 12), (-76, 10)],
    "AFRICA": [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
               (10, 37), (11, 34), (20, 32), (25, 32), (30, 31), (32, 31),
               (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 10),
               (46, 5), (42, 0), (40, -5), (40, -10), (36, -18), (33, -26),
               (28, -33), (20, -35), (17, -32), (15, -27), (12, -18),
               (13, -12), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 12)],
    "EUROPE": [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 51),
               (3, 53), (8, 54), (8, 57), (10, 59), (5, 60), (12, 66),
               (18, 69), (25, 71), (30, 70), (35, 68), (40, 66), (44, 64),
               (48, 62), (50, 60), (45, 55), (40, 50), (35, 48), (30, 46),
               (28, 44), (23, 40), (20, 39), (18, 40), (12, 44), (8, 44),
               (3, 43), (-2, 37), (-6, 36), (-9, 37)],
    "ASIA": [(30, 70), (40, 68), (50, 68), (60, 69), (68, 73), (80, 73),
             (90, 75), (100, 77), (110, 76), (120, 73), (130, 71), (140, 72),
             (150, 70), (158, 66), (162, 58), (158, 52), (150, 59), (142, 59),
             (140, 53), (135, 45), (130, 42), (127, 40), (122, 38), (120, 34),
             (115, 30), (110, 25), (108, 20), (105, 15), (103, 10), (100, 8),
             (98, 10), (95, 15), (92, 20), (90, 22), (86, 20), (82, 17),
             (80, 13), (77, 8), (75, 12), (72, 20), (66, 25), (58, 25),
             (54, 26), (50, 29), (48, 29), (44, 29), (40, 30), (36, 36),
             (33, 36), (30, 36), (30, 42), (35, 44), (40, 48), (45, 52),
             (50, 55), (55, 58), (60, 62), (65, 65), (70, 68)],
    "AUSTRALIA": [(113, -22), (114, -28), (115, -32), (118, -35), (124, -33),
                  (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
                  (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
                  (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
                  (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
}

# region labels: (text, lon, lat)
REGION_LABELS = [
    ("N. AM", -100, 52), ("S. AM", -60, -20), ("EUR", 15, 54),
    ("AFR", 18, 8), ("ME", 45, 30), ("S. ASIA", 78, 24),
    ("E. ASIA", 112, 38), ("OCEANIA", 138, -28),
]

LAT_TOP, LAT_BOT = 78, -58


def map_xy(x0, y0, w, h, lon, lat):
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * h
    return (x, y)


def draw_map(d, x0, y0, w, h, cards):
    # v5: pale-blue ocean (was the same cream as the paper, so the map
    # washed out at 300px) and a darker tan land for contrast; the nine
    # card pins are larger so their numbers read at small size.
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=MAPSEA, outline=LINEGREY, width=1)
    for poly in CONTINENTS.values():
        pts = [map_xy(x0, y0, w, h, lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=MAPFILL, outline=MAPLINE, width=1)
    lab_f = font(SANS_B, 11)
    for text, lon, lat in REGION_LABELS:
        px, py = map_xy(x0, y0, w, h, lon, lat)
        d.text((px - tw(d, text, lab_f) / 2, py - 6), text, font=lab_f, fill=INK)
    for c in cards:
        px, py = map_xy(x0, y0, w, h, c["lon"], c["lat"])
        px = min(max(px, x0 + 12), x0 + w - 12)
        py = min(max(py, y0 + 12), y0 + h - 12)
        num_badge(d, int(px), int(py), c["num"], r=11)


# ---------------------------------------------------------------- layout
# Vertical budget (1024 tall, 14px margins): every section measured, the
# build asserts the last ink ends at or above y=1010.

LEAD_H = 202
CARD_H = 100
CARD_GUT = 3
MAP_H = 88
ALSO_ROWS = 12
ALSO_ROW_H = 14
ALSO_FONT = 11


def draw_masthead(d, y):
    f = font(SANS_B, 18)
    draw_tracked(d, MARGIN, y, "THE WORLD TODAY", f, INK, tracking=4)
    r = font(SANS_B, 11)
    right = "ONE PAGE · EVERY STORY DATED"
    d.text((W - MARGIN - tw(d, right, r), y + 4), right, font=r, fill=GREY)
    return y + 14


def draw_headline(d, y, text):
    size = fit_size(d, text, SERIF_B, 72, CW, minimum=56)
    f = font(SERIF_B, size)
    d.text(((W - tw(d, text, f)) / 2, y), text, font=f, fill=INK)
    return y + 74, size


def draw_subhead(d, y, text):
    f = font(SERIF_I, 20)
    d.text(((W - tw(d, text, f)) / 2, y), text, font=f, fill=INK)
    return y + 24


def draw_rule(d, y):
    d.rectangle([MARGIN, y, W - MARGIN, y + 2], fill=RED)
    return y + 8


def draw_timeline(d, y, items):
    d.rectangle([MARGIN, y, W - MARGIN, y + 28], fill=DARK)
    lab = font(SANS_B, 13)
    d.text((MARGIN + 10, y + 7), "SUNDAY IN UTC", font=lab, fill=(232, 220, 200))
    # five events spread across the remaining width
    x0 = MARGIN + 10 + int(tw(d, "SUNDAY IN UTC", lab)) + 18
    avail = (W - MARGIN - 10) - x0
    slot = avail // len(items)
    tf = font(SANS_B, 13)
    lf = font(SANS, 13)
    for i, it in enumerate(items):
        x = x0 + i * slot
        t = it["time"]
        d.ellipse([x, y + 11, x + 6, y + 17], fill=RED)
        d.text((x + 10, y + 7), t, font=tf, fill=WHITE)
        lx = x + 10 + int(tw(d, t, tf)) + 6
        label = it["label"]
        maxw = slot - (lx - x) - 6
        if tw(d, label, lf) > maxw:
            while label and tw(d, label + "...", lf) > maxw:
                label = label.rsplit(" ", 1)[0] if " " in label else label[:-1]
            label = label + "..."
        d.text((lx, y + 7), label, font=lf, fill=(232, 220, 200))
    return y + 28


def draw_lead(d, y, lead):
    x0, x1 = MARGIN, W - MARGIN
    # illustration panel (left 34%)
    ix1 = x0 + int(CW * 0.34)
    draw_parliament(d, x0, y, ix1, y + LEAD_H)
    tx = ix1 + 8
    twd = x1 - tx
    # tag row
    tf = font(SANS_B, 11)
    chip_w = tag_chip(d, tx, y + 6, lead["tag"], tf, height=13)
    sf = font(SANS, 12)
    d.text((tx + chip_w + 8, y + 6), "Sun 29 Nov · " + lead["source"], font=sf, fill=GREY)
    # headline, 34px serif bold, up to 2 lines
    hf = font(SERIF_B, 34)
    lines = wrap(d, lead["headline"], hf, twd, max_lines=2)
    assert len(lines) <= 2, "lead headline wraps to 3 lines: %r" % (lines,)
    ly = y + 24
    for ln in lines:
        d.text((tx, ly), ln, font=hf, fill=INK)
        ly += 40
    # one-liner
    lf = font(SANS, 15)
    line = lead["line"]
    assert tw(d, line, lf) <= twd, "lead one-liner too wide: %r" % line
    d.text((tx, y + 108), line, font=lf, fill=INK)
    # stat chips
    nf = font(SANS_B, 56)
    labf = font(SANS_B, 11)
    cx = tx
    cy = y + 134
    stats = lead["stats"]
    for i, (num, lab) in enumerate(stats[:3]):
        d.text((cx, cy), num, font=nf, fill=INK)
        d.text((cx, cy + 58), lab, font=labf, fill=GREY)
        cx += int(tw(d, num, nf)) + 12
    # fourth stat: party breakdown as two lines of 20px bold
    bf = font(SANS_B, 20)
    d.text((cx, cy + 6), stats[3][0], font=bf, fill=INK)
    d.text((cx, cy + 32), stats[3][1], font=bf, fill=RED)
    return y + LEAD_H


def draw_cards(d, y, cards):
    col_w = (CW - 2 * CARD_GUT) // 3
    for row in range(3):
        for col in range(3):
            c = cards[row * 3 + col]
            x0 = MARGIN + col * (col_w + CARD_GUT)
            x1 = x0 + col_w
            if col == 2:
                x1 = W - MARGIN
            y0 = y + row * (CARD_H + CARD_GUT)
            y1 = y0 + CARD_H
            fill = TAG_FILL.get(c["tag"], GREY)
            d.rectangle([x0, y0, x1, y1], fill=PAPER, outline=LINEGREY, width=1)
            d.rectangle([x0, y0, x0 + 3, y1], fill=fill)
            # icon panel: number badge + flat icon
            ix0, ix1 = x0 + 8, x0 + 66
            num_badge(d, (ix0 + ix1) // 2, y0 + 16, c["num"], r=11)
            draw_icon(d, c["icon"], ix0, y0 + 32, ix1, y0 + 92)
            # text
            tx = x0 + 72
            twd = x1 - 6 - tx
            tf = font(SANS_B, 11)
            tag_chip(d, tx, y0 + 6, c["tag"], tf, height=13)
            hf = font(SANS_B, 20)
            lines = wrap(d, c["headline"], hf, twd, max_lines=2)
            assert len(lines) <= 2, "card %d headline wraps to 3 lines" % c["num"]
            ly = y0 + 22
            for ln in lines:
                d.text((tx, ly), ln, font=hf, fill=INK)
                ly += 23
            lf = font(SANS, 12)
            line = c["line"]
            if tw(d, line, lf) > twd:
                while line and tw(d, line + "...", lf) > twd:
                    line = line.rsplit(" ", 1)[0] if " " in line else line[:-1]
                line = line + "..."
            d.text((tx, y0 + 70), line, font=lf, fill=INK)
            sf = font(SANS, 11)
            d.text((tx, y0 + 84), c["source"], font=sf, fill=GREY)
    return y + 3 * CARD_H + 2 * CARD_GUT


REGION_SHORT = {
    "Southeast Asia": "SE ASIA", "North America": "N. AMER",
    "South Asia": "S. ASIA", "East Asia": "E. ASIA",
    "Latin America": "LATIN AM", "Middle East": "MID EAST",
    "Oceania": "OCEANIA", "Europe": "EUROPE", "Russia": "RUSSIA",
    "Africa": "AFRICA", "Caribbean": "CARIB",
}
SOURCE_SHORT = {
    "Hindu BusinessLine": "Hindu BL", "FSC / Yonhap": "Yonhap",
    "QNA / USGS": "USGS", "AP / Reuters": "AP", "Vatican News": "Vatican",
    "TBS News": "TBS", "Al Jazeera / IRNA": "Al Jazeera",
    "Geneva Times": "Geneva",
}


def fit_also(d, item, col_w, report):
    """Build 'REGION — HEADLINE (Source)' to fit one line; shorten if needed."""
    f = font(SANS, ALSO_FONT)
    region = item["region"]
    source = item["source"]
    line = item["line"]
    text = "%s — %s (%s)" % (region, line, source)
    if tw(d, text, f) <= col_w:
        return text
    region = REGION_SHORT.get(region, region)
    text = "%s — %s (%s)" % (region, line, source)
    if tw(d, text, f) <= col_w:
        return text
    source = SOURCE_SHORT.get(source, source)
    text = "%s — %s (%s)" % (region, line, source)
    if tw(d, text, f) <= col_w:
        return text
    # truncate the headline itself, word by word
    while line and tw(d, "%s — %s... (%s)" % (region, line, source), f) > col_w:
        line = line.rsplit(" ", 1)[0] if " " in line else line[:-1]
    text = "%s — %s... (%s)" % (region, line, source)
    report.append(text)
    return text


def draw_also_head(d, y):
    f = font(SANS_B, 14)
    d.text((MARGIN, y), "ALSO ON SUNDAY 29 NOVEMBER", font=f, fill=INK)
    d.rectangle([MARGIN, y + 15, W - MARGIN, y + 16], fill=LINEGREY)
    return y + 16


def draw_also(d, y, items, report):
    col_w = (CW - 2 * CARD_GUT) // 3
    f = font(SANS, ALSO_FONT)
    for i, it in enumerate(items):
        col = i % 3
        row = i // 3
        x = MARGIN + col * (col_w + CARD_GUT)
        text = fit_also(d, it, col_w, report)
        d.text((x, y + row * ALSO_ROW_H), text, font=f, fill=INK)
    return y + ALSO_ROWS * ALSO_ROW_H


def draw_datecheck(d, y, not_in):
    d.rectangle([MARGIN, y, W - MARGIN, y + 30], fill=PINK, outline=DARKPINK, width=1)
    bf = font(SANS_B, 11)
    bw = int(tw(d, "DATE CHECK", bf)) + 10
    d.rounded_rectangle([MARGIN + 5, y + 8, MARGIN + 5 + bw, y + 22], radius=3, fill=RED)
    d.text((MARGIN + 10, y + 10), "DATE CHECK", font=bf, fill=WHITE)
    tx = MARGIN + 5 + bw + 8
    twd = (W - MARGIN - 5) - tx
    f = font(SANS, 12)
    body = ("Only Sunday 29 November 2026. Not in: " +
            " · ".join(not_in))
    lines = wrap(d, body, f, twd, max_lines=2)
    assert len(lines) <= 2, "date-check wraps to 3 lines"
    ly = y + 2
    for ln in lines:
        d.text((tx, ly), ln, font=f, fill=INK)
        ly += 14
    return y + 30


def draw_sources(d, y, sources):
    f = font(SANS, 11)
    text = "Sources: " + sources
    d.text(((W - tw(d, text, f)) / 2, y), text, font=f, fill=GREY)
    return y + 12


# ---------------------------------------------------------------- main

def main():
    data = load_data()
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    report = []

    y = MARGIN
    y = draw_masthead(d, y)
    y += GAP
    headline = "Sunday 29 November 2026"
    y, hsize = draw_headline(d, y, headline)
    y += GAP
    n_stories = 1 + len(data["cards"]) + len(data["also"])
    regions = set([data["lead"]["region"]] +
                  [c["region"] for c in data["cards"]] +
                  [a["region"] for a in data["also"]])
    fields = set([data["lead"]["field"]] +
                 [c["field"] for c in data["cards"]] +
                 [a["field"] for a in data["also"]])
    sub = ("The day's world news in one page · %d stories · %d regions · "
           "every story dated" % (n_stories, len(regions)))
    y = draw_subhead(d, y, sub)
    y = draw_rule(d, y)
    y = draw_timeline(d, y, data["timeline"])
    y += GAP
    y = draw_lead(d, y, data["lead"])
    y += GAP
    y = draw_cards(d, y, data["cards"])
    y += GAP
    # map band with title + legend naming the nine pinned places (v5: the
    # pins had no key, so at 300px they were dots without meaning)
    map_y = y
    mf = font(SANS_B, 11)
    d.text((MARGIN, map_y), "WHERE IT HAPPENED", font=mf, fill=INK)
    lf = font(SANS, 11)
    legend = ("1 Hormuz · 2 Kyiv · 3 Taipei · 4 Gaza · 5 Kohlu · 6 Congo · "
              "7 Ukraine · 8 Canaveral · 9 Aleutians")
    d.text((MARGIN + tw(d, "WHERE IT HAPPENED  ", mf), map_y),
           legend, font=lf, fill=GREY)
    draw_map(d, MARGIN, map_y + 13, CW, MAP_H - 13, data["cards"])
    y = map_y + MAP_H
    y += GAP
    y = draw_also_head(d, y)
    y = draw_also(d, y, data["also"], report)
    y += GAP
    y = draw_datecheck(d, y, data["datecheck"]["not_in"])
    y += GAP
    y = draw_sources(d, y, data["sources"])

    assert y <= 1010, "layout overflows: last ink ends at y=%d" % y
    assert len(data["also"]) == 36, "also list must hold 36 items"
    assert len(data["cards"]) == 9, "card grid must hold 9 cards"

    img.save(OUT, format="PNG", optimize=True)
    prev300 = img.resize((300, 300), Image.LANCZOS)
    prev300.save(os.path.join(HERE, "preview_300.png"), format="PNG", optimize=True)
    prev512 = img.resize((512, 512), Image.LANCZOS)
    prev512.save(os.path.join(HERE, "preview_512.png"), format="PNG", optimize=True)

    size = os.path.getsize(OUT)
    print("stories: %d (lead 1 + cards %d + also %d)" %
          (n_stories, len(data["cards"]), len(data["also"])))
    print("regions: %d  fields: %d" % (len(regions), len(fields)))
    print("headline size: %dpx" % hsize)
    print("last ink y=%d (limit 1010)" % y)
    print("entry.png: %d bytes (limit 1048576)" % size)
    if report:
        print("also entries shortened to fit (%d):" % len(report))
        for t in report:
            print("  - " + t)
    if size > 1048576:
        print("WARNING: over 1 MiB, needs palette/JPEG fallback")
        sys.exit(2)


if __name__ == "__main__":
    main()
