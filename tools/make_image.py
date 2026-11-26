#!/usr/bin/env python3
"""Draw the front page for Wednesday 25 November 2026.

A single 1024x1024 broadsheet-style image: masthead naming the day, one
lead story, four secondary stories and eight briefs, all verified as events
of 25 November 2026. Deterministic: fixed text, fixed geometry, no
randomness, no network, no timestamps in the output.
"""

from PIL import Image, ImageDraw, ImageFont
import os

# The rendered page lives at the entry root, beside tools/.
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "entry.png")

# --- canvas -----------------------------------------------------------------
W, H = 1024, 1024
PAPER = (247, 243, 233)   # warm newsprint
INK = (26, 26, 26)        # near-black body ink
RED = (164, 30, 34)       # kicker / rule red
NAVY = (24, 36, 64)       # strait panel night sea
SEA = (38, 56, 92)        # lighter sea band
GREY = (92, 92, 92)       # captions and rules
FAINT = (208, 202, 186)   # hairline separators
MARGIN = 36
CW = W - 2 * MARGIN        # 952 usable width

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

f_strap = font(SANS_B, 14)
f_mast = font(SERIF_B, 72)
f_date = font(SERIF_B, 30)
f_tag = font(SANS_B, 16)
f_head = font(SERIF_B, 46)
f_deck = font(SERIF, 19)
f_cap = font(SERIF, 14)
f_sec_tag = font(SANS_B, 14)
f_sec_head = font(SERIF_B, 25)
f_sec_body = font(SANS, 15)
f_also = font(SANS_B, 16)
f_brief = font(SANS, 13)
f_foot = font(SANS, 13)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, width, leading, fill=INK):
    """Draw wrapped text; returns the y just below the last line."""
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x, y, width, weight, fill=INK):
    draw.rectangle([x, y, x + width, y + weight - 1], fill=fill)
    return y + weight


def flame(draw, cx, cy, r, fill):
    """A small starburst flame: alternating long and short spikes."""
    pts = []
    for i in range(16):
        ang = i * 3.14159265 / 8
        rr = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def mine(draw, cx, cy, r):
    """A naval mine: dark circle with short spikes, sitting low in the sea."""
    import math
    for i in range(8):
        ang = i * 3.14159265 / 4
        x2 = cx + (r + 4) * math.cos(ang)
        y2 = cy + (r + 4) * math.sin(ang)
        draw.line([(cx, cy), (x2, y2)], fill=(120, 130, 150), width=2)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(18, 18, 20),
                 outline=(120, 130, 150))


def tanker(draw, x, y, w):
    """One tanker silhouette: low dark hull with a pale deck line, a small
    funnel, and a flame burst sitting on the deck."""
    hull_h = 18
    draw.rectangle([x, y, x + w, y + hull_h], fill=(12, 12, 14))
    draw.line([(x, y), (x + w, y)], fill=(140, 150, 170), width=2)
    draw.rectangle([x + int(w * 0.68), y - 12, x + int(w * 0.78), y],
                   fill=(12, 12, 14))
    flame(draw, x + int(w * 0.30), y - 2, 13, (240, 120, 30))
    flame(draw, x + int(w * 0.30), y - 2, 7, (250, 200, 80))


def strait_panel(draw, x, y, w, h):
    """Stylised night scene of the Strait of Hormuz: moon, sea, two
    tankers burning at the waterline, and mines adrift."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # pale moon
    draw.ellipse([x + 30, y + 12, x + 56, y + 38], fill=(238, 230, 200))
    # lighter sea band
    draw.rectangle([x, y + h - 28, x + w, y + h], fill=SEA)
    # wave shimmer
    for i in range(6):
        sx = x + 110 + i * 140
        draw.line([(sx, y + h - 28), (sx + 64, y + h - 28)],
                  fill=(150, 170, 210), width=2)
    tanker(draw, x + 150, y + h - 46, 220)
    tanker(draw, x + 600, y + h - 44, 180)
    mine(draw, x + 470, y + h - 12, 6)
    mine(draw, x + 850, y + h - 14, 5)


def secondary(draw, x, y, w, tag, head, body):
    """One cell of the 2x2 secondary grid; returns the y below the cell."""
    draw.text((x, y), tag, font=f_sec_tag, fill=RED)
    y += 20
    y = para(draw, x, y, head, f_sec_head, w, 28)
    y += 2
    y = para(draw, x, y, body, f_sec_body, w, 19)
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- top strap ----------------------------------------------------------
    d.text((MARGIN, 26), "ONE DAY  ·  ONE PAGE", font=f_strap, fill=GREY)
    right = "ALL THE WORLD'S NEWS"
    d.text((W - MARGIN - d.textlength(right, font=f_strap), 26),
           right, font=f_strap, fill=GREY)

    # --- masthead -----------------------------------------------------------
    mast = "THE WORLD TODAY"
    d.text(((W - d.textlength(mast, font=f_mast)) / 2, 44),
           mast, font=f_mast, fill=INK)
    date = "Wednesday, 25 November 2026"
    d.text(((W - d.textlength(date, font=f_date)) / 2, 126),
           date, font=f_date, fill=RED)
    rule(d, MARGIN, 168, CW, 3)
    rule(d, MARGIN, 174, CW, 1)

    # --- lead ---------------------------------------------------------------
    y = 184
    d.text((MARGIN, y), "STRAIT OF HORMUZ  —  WAR IN THE GULF",
           font=f_tag, fill=RED)
    y += 26
    y = para(d, MARGIN, y,
             "Iran says two tankers hit mines in the Strait of Hormuz",
             f_head, CW, 54)
    y += 4
    y = para(d, MARGIN, y,
             "Two oil tankers caught fire after striking naval mines early "
             "Wednesday, Iran's navy says, as the US–Israel war widens; "
             "Tehran also claims it shot down an American MQ-9 drone.",
             f_deck, CW, 25)
    y += 8
    strait_panel(d, MARGIN, y, CW, 90)
    y += 96
    d.text((MARGIN, y),
           "The strait at night: Iran says two tankers struck mines — "
           "shipping through the world's busiest oil chokepoint is at risk.",
           font=f_cap, fill=GREY)
    y += 20
    rule(d, MARGIN, y, CW, 1, fill=FAINT)
    y += 8

    # --- secondaries, 2x2 ---------------------------------------------------
    col_w = (CW - 24) // 2
    left_x = MARGIN
    right_x = MARGIN + col_w + 24
    row_y = y
    secondary(d, left_x, row_y, col_w, "UKRAINE",
              "Ukrainian drones set two Russian refineries ablaze",
              "Strikes hit Rosneft plants in Samara overnight; Kyiv is hit "
              "by a ballistic missile as Trump and Rutte urge Putin not to "
              "widen the war.")
    secondary(d, right_x, row_y, col_w, "MARKETS",
              "Asian stocks tumble; Dow tops 50,000",
              "Seoul's KOSPI plunges 6.16% and Tokyo's Nikkei falls 2.78%, "
              "while Wall Street's Dow closes above 50,000 for the first "
              "time.")
    # vertical divider between the two columns
    d.line([(MARGIN + col_w + 12, row_y),
            (MARGIN + col_w + 12, row_y + 126)], fill=FAINT, width=1)
    row_y += 136
    secondary(d, left_x, row_y, col_w, "US–CHINA",
              "Huawei convicted; US plans 20% tariffs",
              "A Brooklyn jury finds Huawei guilty on 10 of 12 counts; "
              "Washington proposes tariffs of up to 20% on China, the EU "
              "and 12 other partners.")
    secondary(d, right_x, row_y, col_w, "SPACE",
              "Shenzhou-24 docks; Pakistan's first astronaut in orbit",
              "China's spacecraft reaches Tiangong about three and a half "
              "hours after launch, carrying Pakistani pilot Muhammad "
              "Zeeshan Ali.")
    d.line([(MARGIN + col_w + 12, row_y),
            (MARGIN + col_w + 12, row_y + 126)], fill=FAINT, width=1)
    y = row_y + 136
    rule(d, MARGIN, y, CW, 1, fill=FAINT)
    y += 8

    # --- also today ---------------------------------------------------------
    d.text((MARGIN, y), "ALSO TODAY", font=f_also, fill=INK)
    y += 24
    briefs = [
        ("RIYADH", "Houthi drone attack injures 11; Saudi Arabia intercepts "
                    "missiles aimed at the capital."),
        ("GAZA", "Israeli strikes kill 11 Palestinians, including two girls, "
                 "since Wednesday dawn."),
        ("PACIFIC", "Australia and Solomon Islands sign a security treaty; no "
                    "foreign bases allowed."),
        ("INDONESIA", "Toll rises to six in a flooded Bogor gold mine; about "
                      "20 miners still trapped."),
        ("COLOMBIA", "Hostages freed as forces storm a Cartagena supermarket; "
                     "one captor killed."),
        ("DELL", "Record quarter: revenue $54.9bn, up 103%; AI server sales "
                 "$22.0bn, up 291%."),
        ("BANGLADESH", "Garment minimum wage raised 36% after weeks of "
                       "protests."),
        ("CONGO", "Ebola health workers evacuated amid fighting in Ituri; "
                  "Gavi to buy 1.5m vaccine doses."),
    ]
    brief_w = (CW - 24) // 2
    for i in range(0, 8, 2):
        by = y
        for j, bx in ((0, MARGIN), (1, MARGIN + brief_w + 24)):
            tag, text = briefs[i + j]
            line = tag + " — " + text
            by = max(by, para(d, bx, y, line, f_brief, brief_w, 17))
        y = by + 5

    # --- footer -------------------------------------------------------------
    rule(d, MARGIN, 986, CW, 1, fill=FAINT)
    foot = ("Wednesday, 25 November 2026  ·  The world in one page  ·  "
            "All stories as reported on 25 November 2026")
    d.text(((W - d.textlength(foot, font=f_foot)) / 2, 992),
           foot, font=f_foot, fill=GREY)

    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
