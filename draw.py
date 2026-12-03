#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news image: SEVEN WINDOWS ON ONE DAY.

A night-time building facade with seven lit windows. Each window is one
story of Thursday 3 December 2026: a drawn scene plus a short caption.
The roof carries the date; the pavement carries an ALSO TODAY ticker.

Deterministic: no clock, no randomness, no network. Running this file
always writes the same entry.png (1024x1024) next to it.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
SKY_TOP = (11, 22, 38)
SKY_BOT = (24, 44, 71)
FACADE = (30, 44, 61)
FACADE_LINE = (52, 68, 90)
FRAME = (16, 24, 38)
GOLD = (255, 211, 77)
CREAM = (245, 239, 224)
WHITE = (255, 255, 255)
CAPTION_BG = (13, 25, 44)
SUB_GREY = (216, 222, 232)
TICKER_BG = (8, 17, 30)
RED = (206, 43, 43)
BLUE = (38, 92, 164)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 46)
F_SUBTITLE = font("DejaVuSans-Bold.ttf", 20)
F_HEAD = font("DejaVuSans-Bold.ttf", 19)
F_BODY = font("DejaVuSans.ttf", 14)
F_TICK = font("DejaVuSans.ttf", 15)
F_TICK_B = font("DejaVuSans-Bold.ttf", 15)
F_BIG = font("DejaVuSans-Bold.ttf", 44)


def vgrad(draw, box, top, bottom):
    """Fill box with a vertical gradient from top colour to bottom."""
    x0, y0, x1, y1 = box
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / span
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, y), (x1, y)], fill=col)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text, shrinking the font until it fits max_lines lines."""
    size = fnt.size
    while size > 10:
        f = font("DejaVuSans-Bold.ttf" if "Bold" in fnt.getname()[0]
                 else "DejaVuSans.ttf", size)
        lines = wrap(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return lines, f
        size -= 1
    return wrap(draw, text, f, max_w), f


def draw_star(draw, cx, cy, r, fill):
    """A simple five-pointed star centred at (cx, cy)."""
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def star_field(draw):
    """Fixed stars: positions from a simple deterministic formula."""
    for i in range(46):
        x = (i * 173 + 41) % 1024
        y = (i * 97 + 13) % 112
        r = 1 if i % 3 else 2
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(200, 210, 230))


def window_frame(draw, box):
    """Outer frame + warm lit interior; returns the inner scene box."""
    draw.rounded_rectangle(box, radius=10, fill=FRAME, outline=GOLD, width=3)
    x0, y0, x1, y1 = box
    inner = (x0 + 5, y0 + 5, x1 - 5, y1 - 5)
    return inner


def window_caption(draw, box, headline, sub):
    """Scene area on top, caption band at the bottom of a window box."""
    x0, y0, x1, y1 = box
    cap_h = 92
    scene = (x0, y0, x1, y1 - cap_h)
    cap = (x0, y1 - cap_h, x1, y1)
    vgrad(draw, scene, (255, 233, 168), (244, 196, 92))
    draw.rectangle(cap, fill=CAPTION_BG)
    draw.line([(x0, y1 - cap_h), (x1, y1 - cap_h)], fill=GOLD, width=2)
    pad = 12
    max_w = x1 - x0 - 2 * pad
    head_lines, hf = fit_lines(draw, headline, F_HEAD, max_w, 2)
    sub_lines, sf = fit_lines(draw, sub, F_BODY, max_w, 2)
    y = cap[1] + 9
    for line in head_lines:
        draw.text((x0 + pad, y), line, font=hf, fill=GOLD)
        y += hf.size + 2
    for line in sub_lines:
        draw.text((x0 + pad, y), line, font=sf, fill=SUB_GREY)
        y += sf.size + 3
    return scene


# --- scenes ----------------------------------------------------------------
def scene_flags(draw, box):
    """Two flags on poles over a red carpet: Beijing summit."""
    x0, y0, x1, y1 = box
    mid = (x0 + x1) // 2
    # carpet
    draw.polygon([(x0 + 30, y1), (x1 - 30, y1),
                  (x1 - 90, y1 - 34), (x0 + 90, y1 - 34)], fill=RED)
    draw.line([(x0 + 30, y1), (x1 - 30, y1)], fill=(150, 20, 20), width=2)
    # poles
    for px in (x0 + 110, x1 - 110):
        draw.line([(px, y0 + 26), (px, y1 - 30)], fill=(90, 60, 20), width=5)
        draw.ellipse([px - 5, y0 + 20, px + 5, y0 + 30], fill=GOLD)
    # China flag (left): red field, five gold stars as dots
    draw.rectangle([x0 + 115, y0 + 26, x0 + 235, y0 + 82], fill=RED)
    draw.ellipse([x0 + 128, y0 + 38, x0 + 140, y0 + 50], fill=GOLD)
    for sx, sy in ((158, 34), (172, 44), (172, 60), (158, 68)):
        draw.ellipse([x0 + sx, y0 + sy, x0 + sx + 7, y0 + sy + 7], fill=GOLD)
    # North Korea flag (right): blue-white-red-white-blue bands, star
    fx0, fy0, fx1, fy1 = x1 - 235, y0 + 26, x1 - 115, y0 + 82
    draw.rectangle([fx0, fy0, fx1, fy1], fill=(30, 70, 160))
    draw.rectangle([fx0, fy0 + 12, fx1, fy1 - 12], fill=WHITE)
    draw.rectangle([fx0, fy0 + 18, fx1, fy1 - 18], fill=RED)
    cx, cy = (fx0 + fx1) // 2, (fy0 + fy1) // 2
    draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=WHITE)
    draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED)
    # handshake: a gold star between the flags marks the agreement
    draw_star(draw, mid, y0 + 100, 16, GOLD)
    draw_star(draw, mid, y0 + 100, 8, (255, 230, 140))


def scene_parliament(draw, box):
    """Parliament dome, columns and a ballot box marked 850."""
    x0, y0, x1, y1 = box
    base = y1 - 26
    # building
    draw.rectangle([x0 + 40, base - 58, x1 - 40, base], fill=(58, 74, 110))
    draw.polygon([(x0 + 40, base - 58), (x1 - 40, base - 58),
                  ((x0 + x1) // 2, base - 108)], fill=(72, 92, 132))
    draw.ellipse([(x0 + x1) // 2 - 16, base - 116,
                  (x0 + x1) // 2 + 16, base - 94], fill=(72, 92, 132))
    for cx in range(x0 + 62, x1 - 50, 34):
        draw.rectangle([cx, base - 52, cx + 12, base], fill=(230, 220, 190))
    # ballot box
    bx0, by0 = x1 - 118, base - 96
    draw.rectangle([bx0, by0, bx0 + 74, by0 + 62], fill=(250, 250, 245),
                   outline=(40, 40, 40), width=2)
    draw.line([(bx0 + 12, by0 + 10), (bx0 + 62, by0 + 10)],
              fill=(40, 40, 40), width=3)
    draw.text((bx0 + 10, by0 + 20), "850", font=font("DejaVuSans-Bold.ttf", 26),
              fill=RED)


def scene_candle(draw, box):
    """A lit candle beside a rising chart, and the number 96."""
    x0, y0, x1, y1 = box
    # rising chart line with arrow
    pts = [(x0 + 24, y1 - 52), (x0 + 70, y1 - 78), (x0 + 116, y1 - 66),
           (x0 + 162, y1 - 100), (x0 + 208, y1 - 116)]
    draw.line(pts, fill=(34, 120, 60), width=5, joint="curve")
    draw.polygon([(x0 + 208, y1 - 116), (x0 + 188, y1 - 112),
                  (x0 + 204, y1 - 96)], fill=(34, 120, 60))
    # candle
    cx = x1 - 78
    draw.rectangle([cx - 16, y0 + 56, cx + 16, y1 - 26], fill=(250, 246, 235),
                   outline=(150, 130, 90), width=2)
    draw.polygon([(cx, y0 + 12), (cx - 15, y0 + 50), (cx + 15, y0 + 50)],
                 fill=(255, 170, 30))
    draw.ellipse([cx - 8, y0 + 26, cx + 8, y0 + 46], fill=(255, 220, 90))
    # big 96
    draw.text((x0 + 22, y0 + 12), "96", font=F_BIG, fill=(90, 50, 10))


def scene_phone(draw, box):
    """A telephone handset over a small government building."""
    x0, y0, x1, y1 = box
    base = y1 - 26
    # building
    draw.rectangle([x0 + 30, base - 52, x0 + 150, base], fill=(58, 74, 110))
    draw.polygon([(x0 + 30, base - 52), (x0 + 150, base - 52),
                  (x0 + 90, base - 88)], fill=(72, 92, 132))
    for cx in range(x0 + 44, x0 + 140, 26):
        draw.rectangle([cx, base - 46, cx + 10, base], fill=(230, 220, 190))
    # flag: blue-white with star of david hint (two triangles)
    draw.line([(x0 + 90, base - 88), (x0 + 90, base - 112)],
              fill=(90, 60, 20), width=3)
    draw.rectangle([x0 + 90, base - 112, x0 + 116, base - 98],
                   fill=WHITE, outline=BLUE, width=2)
    draw.polygon([(x0 + 100, base - 108), (x0 + 106, base - 100),
                  (x0 + 94, base - 100)], fill=BLUE)
    # handset: curved bar with two smaller earpieces, plus a cord
    hx0, hy0 = x1 - 150, y0 + 34
    draw.arc([hx0, hy0, hx0 + 110, hy0 + 60], 180, 360, fill=(30, 30, 30),
             width=10)
    draw.ellipse([hx0 - 4, hy0 + 38, hx0 + 22, hy0 + 62], fill=(30, 30, 30))
    draw.ellipse([hx0 + 88, hy0 + 38, hx0 + 114, hy0 + 62], fill=(30, 30, 30))
    draw.line([(hx0 + 110, hy0 + 58), (hx0 + 118, hy0 + 96),
               (hx0 + 104, hy0 + 118)], fill=(30, 30, 30), width=3,
              joint="curve")
    # signal arcs
    for r in (26, 44):
        draw.arc([hx0 + 55 - r, hy0 - 6 - r, hx0 + 55 + r, hy0 - 6 + r],
                 300, 360, fill=RED, width=4)
        draw.arc([hx0 + 55 - r, hy0 - 6 - r, hx0 + 55 + r, hy0 - 6 + r],
                 180, 240, fill=RED, width=4)


def scene_tents(draw, box):
    """Protest tents and placards before an official building."""
    x0, y0, x1, y1 = box
    base = y1 - 24
    # official building behind
    draw.rectangle([x0 + 18, base - 78, x1 - 18, base], fill=(96, 84, 66))
    for cx in range(x0 + 34, x1 - 30, 40):
        draw.rectangle([cx, base - 70, cx + 14, base], fill=(230, 220, 190))
    draw.rectangle([x0 + 18, base - 86, x1 - 18, base - 78], fill=(70, 60, 46))
    # tents
    for tx, col in ((x0 + 44, (214, 90, 60)), (x0 + 150, (60, 120, 90)),
                    (x1 - 128, (90, 90, 170))):
        draw.polygon([(tx, base - 44), (tx + 34, base - 84),
                      (tx + 68, base - 44)], fill=col)
        draw.line([(tx + 34, base - 84), (tx + 34, base - 100)],
                  fill=(60, 40, 20), width=3)
    # placards on sticks
    for px, txt in ((x0 + 96, "NO"), (x1 - 96, "NO")):
        draw.line([(px, base - 40), (px, base - 88)], fill=(60, 40, 20),
                  width=3)
        draw.rectangle([px - 22, base - 112, px + 22, base - 88],
                       fill=WHITE, outline=(40, 40, 40), width=2)
        draw.text((px - 11, base - 110), txt,
                  font=font("DejaVuSans-Bold.ttf", 15), fill=RED)


def scene_tanker(draw, box):
    """A tanker at sea with a helicopter fast-roping above it."""
    x0, y0, x1, y1 = box
    # sky + sea
    draw.rectangle([x0, y0, x1, y0 + 58], fill=(170, 205, 235))
    draw.rectangle([x0, y0 + 58, x1, y1], fill=(28, 90, 150))
    for wy in (y0 + 74, y0 + 92, y0 + 110):
        for wx in range(x0 + 10, x1 - 20, 46):
            draw.arc([wx, wy, wx + 34, wy + 12], 180, 360,
                     fill=(190, 220, 245), width=3)
    # tanker hull
    hy = y0 + 96
    draw.polygon([(x0 + 30, hy), (x1 - 30, hy), (x1 - 62, hy + 34),
                  (x0 + 62, hy + 34)], fill=(40, 40, 44))
    draw.rectangle([x0 + 40, hy - 26, x1 - 120, hy], fill=(180, 60, 50))
    draw.rectangle([x1 - 116, hy - 40, x1 - 44, hy], fill=(240, 240, 235))
    for cx in range(x0 + 48, x1 - 130, 30):
        draw.rectangle([cx, hy - 20, cx + 20, hy - 2], fill=(255, 200, 60))
    # helicopter
    hx, hy2 = (x0 + x1) // 2, y0 + 16
    draw.ellipse([hx - 34, hy2, hx + 34, hy2 + 22], fill=(40, 44, 52))
    draw.line([(hx - 52, hy2 + 4), (hx + 52, hy2 + 4)], fill=(40, 44, 52),
              width=4)
    draw.line([(hx + 34, hy2 + 10), (hx + 56, hy2 + 2)], fill=(40, 44, 52),
              width=4)
    # rope down to the deck
    draw.line([(hx, hy2 + 22), (hx, hy)], fill=(230, 230, 220), width=2)
    draw.ellipse([hx - 5, hy - 14, hx + 5, hy - 4], fill=(30, 30, 30))


def scene_yen(draw, box):
    """A big yen figure with a rising arrow chart."""
    x0, y0, x1, y1 = box
    draw.text((x0 + 18, y0 + 8), "¥160", font=font("DejaVuSans-Bold.ttf", 52),
              fill=(90, 50, 10))
    pts = [(x0 + 24, y1 - 44), (x0 + 110, y1 - 66), (x0 + 190, y1 - 52),
           (x0 + 280, y1 - 92), (x0 + 370, y1 - 108)]
    draw.line(pts, fill=(34, 120, 60), width=6, joint="curve")
    draw.polygon([(x0 + 370, y1 - 108), (x0 + 348, y1 - 104),
                  (x0 + 364, y1 - 84)], fill=(34, 120, 60))
    # dollar coins
    for cx, cy in ((x1 - 120, y0 + 30), (x1 - 72, y0 + 62)):
        draw.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=GOLD,
                     outline=(160, 110, 20), width=2)
        draw.text((cx - 8, cy - 16), "$", font=font("DejaVuSans-Bold.ttf", 26),
                  fill=(120, 80, 10))


WINDOWS = [
    # (box, scene fn, headline, sub)
    ((24, 138, 660, 378), scene_flags,
     "XI & KIM DRAW CLOSER",
     "Beijing summit: jointly defend sovereignty"),
    ((684, 138, 1000, 378), scene_parliament,
     "INDIA ENLARGES PARLIAMENT",
     "Rajya Sabha votes today: 850 seats, 33% for women"),
    ((24, 402, 340, 642), scene_candle,
     "BUFFETT, 96, DIES",
     "\u201cOracle of Omaha\u201d; tributes pour in"),
    ((354, 402, 670, 642), scene_phone,
     "EISENKOT NEARS POWER",
     "First call with Trump; deadline 6 Dec"),
    ((684, 402, 1000, 642), scene_tents,
     "MEXICO: CAMP AT ELECTION OFFICE",
     "Lawmakers protest; rallies called for 6 Dec"),
    ((24, 666, 500, 906), scene_tanker,
     "EU BOARDS \u201cSHADOW FLEET\u201d TANKER",
     "Soufia 1 off Oman: flagless, released"),
    ((524, 666, 1000, 906), scene_yen,
     "DOLLAR AT 19-MONTH HIGH",
     "Past \u00a5160; Fed hike pressure grows"),
]

TICKER = ("ALSO TODAY:  Ford recalls 704,000 cars  \u2022  Spotify Wrapped: "
          "Bad Bunny tops again  \u2022  UK bans smart glasses  "
          "\u2022  Paraguay charges ex-first lady  \u2022  7 deported migrants "
          "hurt in CAR fire  \u2022  Amazon ends Kindle sales in India")


def build():
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    vgrad(draw, (0, 0, W, H), SKY_TOP, SKY_BOT)
    star_field(draw)

    # roof: date + subtitle
    title = "THURSDAY 3 DECEMBER 2026"
    tw = draw.textlength(title, font=F_TITLE)
    draw.text(((W - tw) / 2, 24), title, font=F_TITLE, fill=CREAM)
    sub = "THE WORLD IN ONE DAY \u2014 SEVEN WINDOWS"
    sw = draw.textlength(sub, font=F_SUBTITLE)
    draw.text(((W - sw) / 2, 82), sub, font=F_SUBTITLE, fill=GOLD)

    # facade
    draw.rectangle([0, 118, W, 906], fill=FACADE)
    draw.line([(0, 118), (W, 118)], fill=GOLD, width=3)
    draw.line([(0, 906), (W, 906)], fill=GOLD, width=3)

    for box, scene_fn, headline, sub_text in WINDOWS:
        inner = window_frame(draw, box)
        scene_box = window_caption(draw, inner, headline, sub_text)
        scene_fn(draw, scene_box)

    # pavement ticker
    draw.rectangle([0, 922, W, H], fill=TICKER_BG)
    draw.line([(0, 922), (W, 922)], fill=GOLD, width=2)
    # Wrap against the bold font: line 0 is drawn bold, which is wider,
    # so measuring with it guarantees neither line overflows the band.
    tick_lines = wrap(draw, TICKER, F_TICK_B, W - 48)
    y = 932
    for i, line in enumerate(tick_lines[:2]):
        fnt = F_TICK_B if i == 0 else F_TICK
        draw.text((24, y), line, font=fnt,
                  fill=GOLD if i == 0 else WHITE)
        y += 30
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    img = build()
    out = os.path.join(here, "entry.png")
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    print("draw.py: wrote %s (%d bytes, %dx%d)" % (out, size, W, H))


if __name__ == "__main__":
    main()
