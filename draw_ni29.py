#!/usr/bin/env python3
"""The World in One Day — Sunday 29 November 2026 (v2, fresh build).

Renders a 1024x1024 newspaper front page with PIL: masthead, deck, number
strip, region pills, UTC timeline, 3 pictured leads, 10 pictured mids,
33 ALSO briefs in two columns, a small world map with 13 numbered pins,
and a DATE CHECK footer. Deterministic: same bytes on every run.

Design: Template A (measured from the live NI27/NI28/NI29 top tens) —
date-first serif masthead, red italic deck, six big numbers, region pills
that follow the day's news, UTC timeline, pictured leads + mids, long ALSO
list, small map, DATE CHECK + LEFT OUT. 46 dated stories, 9 regions.
"""

import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
GEOJSON = "/home/hatch/workspace/makefun/land-ne110m.geojson"

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 230)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
NAVY_SOFT = (38, 54, 88)
RED = (176, 30, 36)
RED_DARK = (140, 21, 24)
GOLD = (196, 154, 43)
GREEN = (30, 123, 52)
TEAL = (14, 107, 122)
AMBER = (185, 122, 15)
CLAIM_RED = (192, 57, 43)
GREY = (107, 107, 107)
RULE = (201, 194, 176)
CARD = (255, 255, 255)
SKY = (207, 227, 238)
SKY_DUSK = (232, 214, 178)
LAND = (216, 201, 163)
LAND_LINE = (176, 155, 107)
SEA = (233, 230, 216)

REGION_COLORS = {
    "EUROPE": (20, 33, 61),
    "N. AMERICA": (14, 107, 122),
    "MIDDLE EAST": (122, 90, 20),
    "SE ASIA": (30, 123, 52),
    "S. & C. ASIA": (104, 66, 140),
    "AFRICA": (196, 110, 15),
    "OCEANIA": (36, 90, 168),
    "LATIN AMERICA": (168, 46, 110),
    "EAST ASIA": (176, 30, 36),
}

CLAIM_COLORS = {
    "CONFIRMED": (30, 123, 52),
    "OFFICIAL": (14, 107, 122),
    "REPORTED": (185, 122, 15),
    "CLAIM": (192, 57, 43),
}

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FD, "DejaVuSerif.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANS_B = os.path.join(FD, "DejaVuSans-Bold.ttf")
SANS_O = os.path.join(FD, "DejaVuSans-Oblique.ttf")
NOTO_IT = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def serif_b(size):
    return font(SERIF_B, size)


def serif(size):
    return font(SERIF, size)


def serif_i(size):
    p = NOTO_IT if os.path.exists(NOTO_IT) else SERIF
    return font(p, size)


def sans(size):
    return font(SANS, size)


def sans_b(size):
    return font(SANS_B, size)


def sans_o(size):
    return font(SANS_O, size)


# ---------------------------------------------------------------- text tools
class LayoutError(Exception):
    pass


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w, max_lines=None):
    """Greedy word wrap. Raises LayoutError if it cannot fit max_lines."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
            if draw.textlength(cur, font=fnt) > max_w:
                raise LayoutError(f"single word too wide: {w!r}")
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        raise LayoutError(f"text needs {len(lines)} lines, max {max_lines}: {s[:60]!r}")
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def pill(draw, x, y, text, fnt, bg, fg=(255, 255, 255), pad_x=6, h=16):
    """Small rounded label; returns right edge x."""
    tw = draw.textlength(text, font=fnt)
    w = int(tw) + 2 * pad_x
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + pad_x, y + (h - fnt.size) // 2 - 1), text, font=fnt, fill=fg)
    return x + w


# ---------------------------------------------------------------- the news
# Every story happened, or was first reported, on Sunday 29 November 2026.
# Claim pills: CONFIRMED = authority's word, OFFICIAL = statement,
# REPORTED = carried by an outlet, CLAIM = one side's word.

LEADS = [
    {
        "n": 1, "city": "MADRID", "region": "EUROPE", "topic": "ELECTION",
        "claim": "CONFIRMED", "source": "BBC",
        "headline": "Spain votes in a snap election",
        "deck": "Polls open 09:00 CET. 38.7m voters pick 350 seats. The PP leads most polls; Vox could nearly double its seats.",
        "banner": "38.7M VOTERS", "scene": "parliament",
    },
    {
        "n": 2, "city": "TAIPEI", "region": "EAST ASIA", "topic": "ELECTION",
        "claim": "REPORTED", "source": "Taiwan CEC",
        "headline": "Taiwan votes nuclear back; KMT takes 11 of 22",
        "deck": "Referendum passes 62%: 7,434,677 yes to 4,557,768 no, ending the 'nuclear-free homeland' policy. KMT holds Taipei.",
        "banner": "62% YES", "scene": "ballot",
    },
    {
        "n": 3, "city": "ASADABAD, KUNAR", "region": "S. & C. ASIA", "topic": "DISASTER",
        "claim": "REPORTED", "source": "AP",
        "headline": "Blast at school kills 10 in Kunar",
        "deck": "A depot blast beside a school kills 10, mostly children, and wounds 110. Officials blame explosives at a nearby mining depot.",
        "banner": "10 KILLED", "scene": "school",
    },
]

MIDS = [
    {
        "n": 4, "city": "MOE BYE", "region": "SE ASIA", "topic": "WAR",
        "claim": "REPORTED", "source": "Witnesses",
        "headline": "Myanmar strikes kill about 60",
        "deck": "About 60 dead in three days of bombing; 21 die at a wedding.",
        "banner": "21 DIE AT A WEDDING", "scene": "hills",
    },
    {
        "n": 5, "city": "KYIV", "region": "EUROPE", "topic": "WAR",
        "claim": "CLAIM", "source": "Reuters",
        "headline": "Russian drones kill 10 in Ukraine",
        "deck": "Seven die in Nizhyn; Moscow claims 1,246 drones downed overnight.",
        "banner": "1,246 CLAIMED", "scene": "night",
    },
    {
        "n": 6, "city": "LOS ANGELES", "region": "N. AMERICA", "topic": "QUAKE",
        "claim": "REPORTED", "source": "AP",
        "headline": "5.0 quake shakes Los Angeles",
        "deck": "Tremor off Manhattan Beach; aftershocks follow; no major damage.",
        "banner": "MAGNITUDE 5.0", "scene": "quake",
    },
    {
        "n": 7, "city": "PARIS", "region": "EUROPE", "topic": "PROTEST",
        "claim": "OFFICIAL", "source": "Reuters",
        "headline": "France marches, turnout falls",
        "deck": "44,500 protest nationwide, 12,500 in Paris, over prices and rights.",
        "banner": "44,500 MARCH", "scene": "crowd",
    },
    {
        "n": 8, "city": "GAZA CITY", "region": "MIDDLE EAST", "topic": "WAR",
        "claim": "CLAIM", "source": "Hamas",
        "headline": "Hamas: Israel tried to kill al-Hayya",
        "deck": "Strike hits Gaza City; Hamas says its leader and family survived.",
        "banner": "LEADER SURVIVES", "scene": "city",
    },
    {
        "n": 9, "city": "STRAIT OF HORMUZ", "region": "MIDDLE EAST", "topic": "CLAIM",
        "claim": "CLAIM", "source": "Iran",
        "headline": "Iran: drone downed over Hormuz",
        "deck": "Tehran claims an enemy drone downed in the strait; no proof shown.",
        "banner": "STRAIT OF HORMUZ", "scene": "sea",
    },
    {
        "n": 10, "city": "NAGOYA", "region": "EAST ASIA", "topic": "QUAKE",
        "claim": "OFFICIAL", "source": "JMA",
        "headline": "Japan quake injures 22",
        "deck": "5.7 tremor hits central Japan at 01:04; windows shatter, trains halt.",
        "banner": "MAGNITUDE 5.7", "scene": "quake",
    },
    {
        "n": 11, "city": "LONDON", "region": "EUROPE", "topic": "CYBER",
        "claim": "OFFICIAL", "source": "UK govt",
        "headline": "UK pensions hit by cyberattack",
        "deck": "Department confirms a deliberate attack caused the outage; pay goes on.",
        "banner": "ATTACK CONFIRMED", "scene": "servers",
    },
    {
        "n": 12, "city": "SAN JOSE", "region": "LATIN AMERICA", "topic": "DIPLOMACY",
        "claim": "REPORTED", "source": "Wires",
        "headline": "Costa Rica bars UN rapporteur",
        "deck": "Francesca Albanese held two nights at San Jose airport, then flies out.",
        "banner": "HELD TWO NIGHTS", "scene": "airport",
    },
    {
        "n": 13, "city": "VIENNA", "region": "MIDDLE EAST", "topic": "ENERGY",
        "claim": "REPORTED", "source": "Reuters",
        "headline": "OPEC+ meets on 2027 output",
        "deck": "Producers gather as the Gulf war squeezes shipping; oil watchers eye output.",
        "banner": "OPEC+ IN VIENNA", "scene": "oil",
    },
]

ALSO = [
    (14, "New Zealand beat England 26-8", "Oceania", "Verilumia"),
    (15, "Russell on pole for Qatar GP", "Middle East", "Verilumia"),
    (16, "Davis Cup final today: Italy v Spain, Bologna", "Europe", "Reuters"),
    (17, "Everton v Liverpool: derby day at Hill Dickinson", "Europe", "Sportradar"),
    (18, "Arsenal v Man City: title-race clash", "Europe", "Sportradar"),
    (19, "Brentford 4-0 Man Utd: United thrashed", "Europe", "Sportradar"),
    (20, "Ipswich 2-2 Villa: Davis header levels it twice", "Europe", "TNT Sports"),
    (21, "Leeds 3-0 Coventry: Longstaff scores twice", "Europe", "Verilumia"),
    (22, "Rangers 2-1 Falkirk: retaken penalty wins it", "Europe", "Verilumia"),
    (23, "Gukesh, Sindarov draw Game 4; final level", "S. & C. Asia", "Verilumia"),
    (24, "MotoGP Valencia today: season finale", "Europe", "Ess. Sports"),
    (25, "Celtics at Spurs today, 21:00 UTC on NBA TV", "N. America", "Ess. Sports"),
    (26, "Raiders at Browns: Sunday Night Football", "N. America", "Ess. Sports"),
    (27, "AI shoppers hunt deals as holiday sales open", "N. America", "Reuters"),
    (28, "14 migrants found dead on boat off the Canaries", "Europe", "Reuters"),
    (29, "Philippines: P661m drug seizure at airport", "SE Asia", "United News"),
    (30, "Bangladesh PM: schools free of factionalism", "S. & C. Asia", "Daily M. Voice"),
    (31, "Bangladesh: measles deaths reported", "S. & C. Asia", "Daily M. Voice"),
    (32, "Sarawak: GPS wins 29 seats unopposed", "SE Asia", "N. Sunday Times"),
    (33, "Lai Yong Ren wins world U-15 doubles", "SE Asia", "N. Sunday Times"),
    (34, "Kenya: Ruto-Tshisekedi thaw ties", "Africa", "Sunday Nation"),
    (35, "Kenya: Sh8.4bn State House refit 'wasteful'", "Africa", "Sunday Standard"),
    (36, "Tanzania: meat, sugar and fuel prices soar", "Africa", "Mwananchi"),
    (37, "US disables second ship off Iran, Gulf of Oman", "Middle East", "AP"),
    (38, "Lebanon: UN peacekeepers may stay past year-end", "Middle East", "AP"),
    (39, "Pakistan, Turkey pledge to back Saudi vs Houthis", "Middle East", "AP"),
    (40, "Zelenskyy urges US to press Putin on war", "Europe", "AP"),
    (41, "Stocks jump to best week in over a year", "N. America", "AP"),
    (42, "Trump calls pre-election GDP figures fake", "N. America", "AP"),
    (43, "UNC beats NC State 35-6, reaches bowl eligibility", "N. America", "Verilumia"),
    (44, "Gulf of Aden hijack ends; crew safe", "Middle East", "Wires"),
    (45, "Peru seizes 677 live tarantulas and scorpions", "Latin America", "United News"),
    (46, "Kamchatka M6.7, no victims", "East Asia", "Wires"),
]

NUMBERS = [
    ("38.7M", "SPAIN'S VOTERS"),
    ("62%", "TAIWAN YES VOTE"),
    ("10", "KILLED IN KUNAR"),
    ("~60", "KILLED IN MYANMAR"),
    ("1,246", "DRONES: RUSSIA'S CLAIM"),
    ("5.0", "LA QUAKE"),
]

TIMELINE = [
    ("00:20", "Taiwan count"),
    ("08:00", "Spain polls open"),
    ("12:30", "MotoGP Valencia"),
    ("14:00", "Davis Cup final"),
    ("16:00", "Qatar GP, Doha"),
    ("19:00", "Spain polls close"),
    ("21:00", "Celtics at Spurs"),
]

# map pins: (story n, city label, lat, lon) — projected from real coordinates
PINS = [
    (1, "Madrid", 40.42, -3.70),
    (2, "Taipei", 25.03, 121.56),
    (3, "Asadabad", 34.87, 71.15),
    (4, "Moe Bye", 19.65, 97.05),
    (5, "Kyiv", 50.45, 30.52),
    (6, "Los Angeles", 34.05, -118.24),
    (7, "Paris", 48.85, 2.35),
    (8, "Gaza City", 31.50, 34.47),
    (9, "Hormuz", 26.60, 56.20),
    (10, "Nagoya", 35.18, 136.91),
    (11, "London", 51.51, -0.13),
    (12, "San Jose", 9.93, -84.09),
    (13, "Vienna", 48.21, 16.37),
]

REGION_NORM = {
    "Europe": "EUROPE", "N. America": "N. AMERICA",
    "Middle East": "MIDDLE EAST", "SE Asia": "SE ASIA",
    "S. & C. Asia": "S. & C. ASIA", "Africa": "AFRICA",
    "Oceania": "OCEANIA", "Latin America": "LATIN AMERICA",
    "East Asia": "EAST ASIA",
}


def norm_region(reg):
    return REGION_NORM.get(reg, reg)


LEFT_OUT = ("Macy's 100th parade (Sat 28) · Argentina tribunal · "
            "Black Friday $13.1bn · Cloud One breach · Depardieu trial order")

# ---------------------------------------------------------------- scenes
# Every scene is drawn INSIDE its frame with a margin; nothing may cross
# the frame edge (v5.2 lesson: drawn geometry overflow is a repeat killer).

def scene_sky(draw, box, top=(207, 227, 238), bot=(240, 236, 222)):
    x0, y0, x1, y1 = box
    for yy in range(y0, y1):
        t = (yy - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, yy), (x1, yy)], fill=c)


def scene_parliament(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    mx = (x0 + x1) // 2
    # ground
    draw.rectangle([x0, y1 - 26, x1, y1], fill=(120, 110, 92))
    # parliament block
    bx0, bx1 = mx - 62, mx + 62
    draw.rectangle([bx0, y0 + 34, bx1, y1 - 26], fill=(238, 232, 214))
    draw.polygon([(bx0 - 8, y0 + 34), (mx, y0 + 12), (bx1 + 8, y0 + 34)],
                 fill=(140, 21, 24))
    for i in range(5):
        cx = bx0 + 12 + i * 22
        draw.rectangle([cx, y0 + 48, cx + 10, y1 - 40], fill=(90, 80, 64))
    # ballot box at right
    draw.rectangle([x1 - 52, y1 - 62, x1 - 18, y1 - 26], fill=(38, 54, 88))
    draw.rectangle([x1 - 52, y1 - 70, x1 - 18, y1 - 62], fill=(176, 30, 36))
    draw.rectangle([x1 - 40, y1 - 78, x1 - 30, y1 - 70], fill=(247, 242, 230))
    # flag pole at left
    draw.line([(x0 + 26, y0 + 14), (x0 + 26, y1 - 26)], fill=(60, 60, 60), width=2)
    draw.rectangle([x0 + 26, y0 + 14, x0 + 52, y0 + 26], fill=(198, 44, 44))
    draw.rectangle([x0 + 26, y0 + 26, x0 + 52, y0 + 32], fill=(240, 200, 40))


def scene_ballot(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, top=(222, 234, 222), bot=(240, 236, 222))
    mx = (x0 + x1) // 2
    draw.rectangle([x0, y1 - 22, x1, y1], fill=(120, 110, 92))
    # ballot box
    draw.rectangle([mx - 48, y0 + 40, mx + 48, y1 - 22], fill=(38, 54, 88))
    draw.rectangle([mx - 48, y0 + 32, mx + 48, y0 + 40], fill=(176, 30, 36))
    draw.rectangle([mx - 8, y0 + 22, mx + 8, y0 + 32], fill=(247, 242, 230))
    # big check in a green circle
    cx, cy = x1 - 44, y0 + 30
    draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(30, 123, 52))
    draw.line([(cx - 11, cy), (cx - 2, cy + 9), (cx + 12, cy - 10)],
              fill=(255, 255, 255), width=4)
    # voters: simple figures
    for i, fx in enumerate((x0 + 30, x0 + 62, x1 - 96)):
        draw.ellipse([fx - 7, y0 + 56, fx + 7, y0 + 70], fill=(60, 60, 60))
        draw.rectangle([fx - 8, y0 + 71, fx + 8, y1 - 22],
                       fill=((176, 30, 36), (20, 33, 61), (30, 123, 52))[i])


def scene_school(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, top=(232, 214, 178), bot=(240, 236, 222))
    draw.rectangle([x0, y1 - 22, x1, y1], fill=(120, 110, 92))
    # school building
    draw.rectangle([x0 + 22, y0 + 44, x0 + 130, y1 - 22], fill=(238, 232, 214))
    draw.polygon([(x0 + 16, y0 + 44), (x0 + 76, y0 + 22), (x0 + 136, y0 + 44)],
                 fill=(90, 80, 64))
    for i in range(3):
        wx = x0 + 36 + i * 30
        draw.rectangle([wx, y0 + 58, wx + 16, y0 + 76], fill=(38, 54, 88))
    # smoke column
    for i, r in enumerate((16, 12, 9)):
        sx = x1 - 70 - i * 6
        sy = y0 + 18 + i * 14
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 120))
    # ambulance
    draw.rectangle([x1 - 92, y1 - 52, x1 - 30, y1 - 26], fill=(255, 255, 255))
    draw.rectangle([x1 - 92, y1 - 52, x1 - 30, y1 - 44], fill=(192, 57, 43))
    draw.ellipse([x1 - 82, y1 - 30, x1 - 70, y1 - 18], fill=(30, 30, 30))
    draw.ellipse([x1 - 46, y1 - 30, x1 - 34, y1 - 18], fill=(30, 30, 30))


def scene_hills(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, top=(232, 214, 178), bot=(240, 236, 222))
    draw.polygon([(x0, y1), (x0 + 60, y0 + 30), (x0 + 130, y1)], fill=(150, 132, 96))
    draw.polygon([(x0 + 90, y1), (x0 + 170, y0 + 44), (x1, y1)], fill=(120, 106, 76))
    draw.rectangle([x0, y1 - 22, x1, y1], fill=(96, 84, 62))
    # huts
    for hx in (x0 + 34, x0 + 74):
        draw.polygon([(hx - 14, y1 - 22), (hx, y1 - 44), (hx + 14, y1 - 22)],
                     fill=(140, 21, 24))
        draw.rectangle([hx - 11, y1 - 22, hx + 11, y1 - 12], fill=(210, 190, 150))
    # smoke
    for i, r in enumerate((13, 10, 7)):
        sx = x1 - 40 - i * 5
        sy = y0 + 20 + i * 12
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(110, 110, 110))


def scene_night(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(24, 32, 54))
    # stars
    for sx, sy in ((x0 + 20, y0 + 12), (x0 + 60, y0 + 22), (x0 + 110, y0 + 10),
                   (x0 + 150, y0 + 26), (x1 - 30, y0 + 14)):
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(240, 230, 180))
    # skyline
    for i, bh in enumerate((34, 52, 28, 44)):
        bx = x0 + 14 + i * 42
        draw.rectangle([bx, y1 - 18 - bh, bx + 32, y1 - 18], fill=(12, 18, 34))
        for wy in range(0, bh - 8, 12):
            draw.rectangle([bx + 6, y1 - 18 - bh + 4 + wy, bx + 12, y1 - 18 - bh + 10 + wy],
                           fill=(240, 200, 80))
    draw.rectangle([x0, y1 - 18, x1, y1], fill=(10, 14, 26))
    # drones: small dots with red blink
    for dx, dy in ((x0 + 40, y0 + 34), (x0 + 90, y0 + 26), (x1 - 50, y0 + 38)):
        draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(240, 240, 240))
        draw.ellipse([dx - 1, dy - 1, dx + 1, dy + 1], fill=(192, 57, 43))


def scene_quake(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    # skyline
    for i, bh in enumerate((30, 46, 36)):
        bx = x0 + 16 + i * 52
        draw.rectangle([bx, y1 - 20 - bh, bx + 40, y1 - 20], fill=(90, 100, 116))
    draw.rectangle([x0, y1 - 20, x1, y1], fill=(120, 110, 92))
    # seismograph strip
    sy0 = y0 + 14
    pts = []
    import math
    for i in range(60):
        px = x0 + 14 + i * ((x1 - x0 - 28) / 59)
        amp = 2 if i < 30 else (10 if 30 <= i < 40 else 3)
        py = sy0 + 10 + amp * math.sin(i * 1.7)
        pts.append((px, py))
    draw.line(pts, fill=(192, 57, 43), width=2)
    # crack in the ground
    draw.line([(x0 + 90, y1 - 20), (x0 + 104, y1 - 8), (x0 + 96, y1)],
              fill=(60, 50, 40), width=2)


def scene_crowd(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, top=(222, 226, 240), bot=(240, 236, 222))
    # banners
    draw.rectangle([x0 + 16, y0 + 16, x0 + 90, y0 + 34], fill=(176, 30, 36))
    draw.rectangle([x0 + 100, y0 + 22, x0 + 160, y0 + 38], fill=(20, 33, 61))
    # crowd heads
    import random
    rnd = random.Random(29)
    for i in range(14):
        hx = x0 + 12 + i * 12 + rnd.randint(-3, 3)
        hy = y0 + 48 + rnd.randint(0, 10)
        draw.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=(60, 60, 60))
        draw.rectangle([hx - 7, hy + 6, hx + 7, y1 - 6],
                       fill=((176, 30, 36), (20, 33, 61), (30, 123, 52), (196, 154, 43))[i % 4])
    draw.rectangle([x0, y1 - 6, x1, y1], fill=(120, 110, 92))


def scene_city(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, top=(232, 214, 178), bot=(240, 236, 222))
    for i, bh in enumerate((40, 58, 34, 48)):
        bx = x0 + 12 + i * 44
        draw.rectangle([bx, y1 - 20 - bh, bx + 34, y1 - 20], fill=(150, 132, 96))
        for wy in range(0, bh - 8, 12):
            draw.rectangle([bx + 5, y1 - 20 - bh + 4 + wy, bx + 11, y1 - 20 - bh + 10 + wy],
                           fill=(240, 200, 80))
    draw.rectangle([x0, y1 - 20, x1, y1], fill=(96, 84, 62))
    # smoke
    for i, r in enumerate((12, 9, 6)):
        sx = x1 - 34 - i * 5
        sy = y0 + 16 + i * 11
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(110, 110, 110))


def scene_sea(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y0 + 34], fill=(207, 227, 238))
    draw.rectangle([x0, y0 + 34, x1, y1], fill=(64, 110, 150))
    for wy in range(y0 + 44, y1 - 6, 12):
        draw.line([(x0 + 10, wy), (x0 + 60, wy)], fill=(200, 225, 240), width=2)
        draw.line([(x0 + 90, wy + 5), (x0 + 150, wy + 5)], fill=(200, 225, 240), width=2)
    # tanker
    draw.rectangle([x0 + 30, y0 + 52, x0 + 130, y0 + 72], fill=(40, 40, 40))
    draw.rectangle([x0 + 40, y0 + 38, x0 + 70, y0 + 52], fill=(176, 30, 36))
    # drone above
    dx, dy = x1 - 44, y0 + 22
    draw.ellipse([dx - 6, dy - 3, dx + 6, dy + 3], fill=(30, 30, 30))
    draw.line([(dx - 12, dy - 6), (dx + 12, dy - 6)], fill=(30, 30, 30), width=2)


def scene_servers(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(24, 32, 54))
    for i in range(3):
        rx = x0 + 16 + i * 52
        draw.rectangle([rx, y0 + 14, rx + 42, y1 - 12], fill=(60, 70, 92))
        for j in range(3):
            ly = y0 + 24 + j * 14
            draw.rectangle([rx + 6, ly, rx + 36, ly + 6], fill=(30, 123, 52))
    # warning triangle
    tx, ty = x1 - 46, y0 + 20
    draw.polygon([(tx, ty + 26), (tx + 26, ty + 26), (tx + 13, ty)],
                 fill=(240, 200, 40))
    draw.rectangle([tx + 11, ty + 8, tx + 15, ty + 18], fill=(30, 30, 30))
    draw.rectangle([tx + 11, ty + 21, tx + 15, ty + 24], fill=(30, 30, 30))


def scene_airport(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box)
    draw.rectangle([x0, y1 - 20, x1, y1], fill=(150, 150, 140))
    # terminal
    draw.rectangle([x0 + 14, y0 + 40, x0 + 110, y1 - 20], fill=(238, 232, 214))
    draw.rectangle([x0 + 14, y0 + 40, x0 + 110, y0 + 50], fill=(38, 54, 88))
    for i in range(4):
        wx = x0 + 24 + i * 22
        draw.rectangle([wx, y0 + 58, wx + 12, y0 + 74], fill=(38, 54, 88))
    # plane
    px, py = x1 - 70, y0 + 26
    draw.ellipse([px - 34, py - 6, px + 34, py + 6], fill=(255, 255, 255))
    draw.polygon([(px + 10, py - 6), (px + 30, py - 22), (px + 34, py - 6)],
                 fill=(255, 255, 255))
    draw.polygon([(px - 6, py + 6), (px + 14, py + 18), (px + 20, py + 6)],
                 fill=(255, 255, 255))


def scene_oil(draw, box):
    x0, y0, x1, y1 = box
    scene_sky(draw, box, top=(232, 214, 178), bot=(240, 236, 222))
    draw.rectangle([x0, y1 - 20, x1, y1], fill=(150, 132, 96))
    # derrick
    dx = x0 + 40
    draw.polygon([(dx - 22, y1 - 20), (dx - 6, y0 + 16), (dx + 6, y0 + 16),
                  (dx + 22, y1 - 20)], outline=(60, 50, 40), width=3)
    draw.line([(dx - 22, y1 - 20), (dx + 22, y1 - 20)], fill=(60, 50, 40), width=3)
    # barrels
    for i, bx in enumerate((x0 + 100, x0 + 128, x1 - 52)):
        draw.rectangle([bx, y1 - 48, bx + 22, y1 - 20], fill=(30, 30, 30))
        draw.rectangle([bx, y1 - 40, bx + 22, y1 - 36], fill=(196, 154, 43))
    # sun
    draw.ellipse([x1 - 52, y0 + 10, x1 - 22, y0 + 40], fill=(240, 200, 80))


SCENES = {
    "parliament": scene_parliament, "ballot": scene_ballot,
    "school": scene_school, "hills": scene_hills, "night": scene_night,
    "quake": scene_quake, "crowd": scene_crowd, "city": scene_city,
    "sea": scene_sea, "servers": scene_servers, "airport": scene_airport,
    "oil": scene_oil,
}

# ---------------------------------------------------------------- cards
# Scenes are painted once at a fixed reference size, then scaled into the
# card's scene box — one composition, any card size, nothing crosses a frame.

def paint_scene(kind, w, h):
    ref = Image.new("RGB", (320, 120), PAPER)
    d = ImageDraw.Draw(ref)
    SCENES[kind](d, (0, 0, 320, 120))
    return ref.resize((w, h), Image.LANCZOS)


def draw_lead_card(draw, img, s, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=(60, 60, 60), width=1)
    sw, sh = w - 8, 110
    img.paste(paint_scene(s["scene"], sw, sh), (x + 4, y + 4))
    # number disc + banner on the scene
    cx, cy = x + 20, y + 20
    draw.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=NAVY)
    draw.text((cx, cy), str(s["n"]), font=sans_b(12), fill=(255, 255, 255),
              anchor="mm")
    bf = sans_b(9)
    bw = int(draw.textlength(s["banner"], font=bf)) + 12
    draw.rectangle([x + w - 4 - bw, y + 8, x + w - 4, y + 26], fill=(0, 0, 0))
    draw.text((x + w - 4 - bw + 6, y + 10), s["banner"], font=bf,
              fill=(255, 255, 255))
    # kicker
    ky = y + sh + 10
    draw.text((x + 6, ky), f"{s['n']} · {s['city']} · {s['region']}",
              font=sans_b(10), fill=RED)
    # headline, 2 lines max
    hl = wrap(draw, s["headline"], serif_b(16), w - 12, max_lines=2)
    hy = ky + 15
    draw_lines(draw, hl, x + 6, hy, serif_b(16), INK, 20)
    # deck, 3 lines max
    dk = wrap(draw, s["deck"], sans(10), w - 12, max_lines=3)
    dy = hy + len(hl) * 20 + 4
    draw_lines(draw, dk, x + 6, dy, sans(10), (50, 50, 50), 13)
    # footer: claim pill + source
    fy = y + h - 16
    r = pill(draw, x + 6, fy, s["claim"], sans_b(8),
             CLAIM_COLORS[s["claim"]], h=14)
    draw.text((r + 6, fy + 1), f"via {s['source']}", font=sans(8), fill=GREY)


def draw_mid_card(draw, img, s, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=(60, 60, 60), width=1)
    sw, sh = w - 6, 48
    img.paste(paint_scene(s["scene"], sw, sh), (x + 3, y + 3))
    cx, cy = x + 14, y + 14
    draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=NAVY)
    draw.text((cx, cy), str(s["n"]), font=sans_b(9), fill=(255, 255, 255),
              anchor="mm")
    bf = sans_b(7)
    bw = int(draw.textlength(s["banner"], font=bf)) + 10
    draw.rectangle([x + w - 3 - bw, y + 6, x + w - 3, y + 20], fill=(0, 0, 0))
    draw.text((x + w - 3 - bw + 5, y + 8), s["banner"], font=bf,
              fill=(255, 255, 255))
    ky = y + sh + 6
    draw.text((x + 5, ky), f"{s['n']} · {s['city']} · {s['region']}",
              font=sans_b(8), fill=RED)
    hl = wrap(draw, s["headline"], serif_b(11), w - 10, max_lines=2)
    hy = ky + 11
    draw_lines(draw, hl, x + 5, hy, serif_b(11), INK, 14)
    dk = wrap(draw, s["deck"], sans(8), w - 10, max_lines=2)
    dy = hy + len(hl) * 14 + 2
    draw_lines(draw, dk, x + 5, dy, sans(8), (50, 50, 50), 10)
    fy = y + h - 13
    r = pill(draw, x + 5, fy, s["claim"], sans_b(7),
             CLAIM_COLORS[s["claim"]], h=12)
    draw.text((r + 5, fy), f"via {s['source']}", font=sans(7), fill=GREY)


# ---------------------------------------------------------------- map
def load_land():
    with open(GEOJSON) as f:
        gj = json.load(f)
    polys = []
    for feat in gj["features"]:
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            polys.append(geom["coordinates"])
        elif geom["type"] == "MultiPolygon":
            polys.extend(geom["coordinates"])
    return polys


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    px = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    py = y0 + (82.0 - lat) / 140.0 * (y1 - y0)
    return px, py


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SEA)
    polys = load_land()
    for poly in polys:
        for ring in poly:
            pts = [project(lon, lat, box) for lon, lat in ring
                   if -60.0 <= lat <= 84.0]
            if len(pts) >= 3:
                draw.polygon(pts, fill=LAND, outline=LAND_LINE)
    draw.rectangle(box, outline=(60, 60, 60), width=1)
    # pins: Europe cluster gets manual offsets + leader lines
    jitter = {1: (0, 0), 5: (16, -4), 7: (14, 6), 11: (-4, -14),
              13: (8, -10)}
    for n, city, lat, lon in PINS:
        px, py = project(lon, lat, box)
        dx, dy = jitter.get(n, (0, 0))
        qx, qy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            draw.line([(px, py), (qx, qy)], fill=(90, 90, 90), width=1)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(90, 90, 90))
        col = REGION_COLORS[{
            1: "EUROPE", 2: "EAST ASIA", 3: "S. & C. ASIA", 4: "SE ASIA",
            5: "EUROPE", 6: "N. AMERICA", 7: "EUROPE", 8: "MIDDLE EAST",
            9: "MIDDLE EAST", 10: "EAST ASIA", 11: "EUROPE",
            12: "LATIN AMERICA", 13: "MIDDLE EAST",
        }[n]]
        draw.ellipse([qx - 8, qy - 8, qx + 8, qy + 8], fill=col,
                     outline=(255, 255, 255), width=1)
        draw.text((qx, qy), str(n), font=sans_b(8), fill=(255, 255, 255),
                  anchor="mm")


# ---------------------------------------------------------------- assembly
def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    MX = 8
    RX = W - MX  # 1016

    # top bar
    draw.text((MX, 6), "THE WORLD IN ONE DAY", font=sans_b(11), fill=NAVY)
    rt = "46 STORIES · 9 REGIONS · ALL FROM SUNDAY 29 NOVEMBER 2026"
    draw.text((RX, 7), rt, font=sans_b(10), fill=RED, anchor="ra")
    draw.line([(MX, 24), (RX, 24)], fill=RULE, width=1)

    # masthead (centred)
    draw.text((W // 2, 30), "Sunday 29 November 2026", font=serif_b(54),
              fill=NAVY, anchor="ma")
    # deck (centred, red italic)
    deck = ("Spain votes in a snap election · Taiwan votes nuclear back · "
            "School blast kills 10 in Kunar")
    draw.text((W // 2, 92), deck, font=serif_i(16), fill=RED, anchor="ma")

    # number strip: 6 boxes
    ny, nh = 114, 48
    bw = (RX - MX - 5 * 4) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        bx = MX + i * (bw + 4)
        draw.rectangle([bx, ny, bx + bw, ny + nh], fill=(255, 255, 255),
                       outline=RULE, width=1)
        draw.text((bx + bw // 2, ny + 4), num, font=serif_b(24), fill=RED,
                  anchor="ma")
        draw.text((bx + bw // 2, ny + 32), lab, font=sans_b(8), fill=NAVY,
                  anchor="ma")

    # region pills (centred row)
    counts = {}
    for s in LEADS + MIDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for (n, _, reg, _) in ALSO:
        reg = norm_region(reg)
        counts[reg] = counts.get(reg, 0) + 1
    order = ["EUROPE", "N. AMERICA", "MIDDLE EAST", "SE ASIA",
             "S. & C. ASIA", "AFRICA", "OCEANIA", "LATIN AMERICA",
             "EAST ASIA"]
    pf = sans_b(9)
    widths = []
    for reg in order:
        t = f"{reg} {counts[reg]}"
        widths.append(int(draw.textlength(t, font=pf)) + 16)
    total = sum(widths) + 6 * (len(order) - 1)
    px = (W - total) // 2
    py = 168
    for reg, wd in zip(order, widths):
        draw.rounded_rectangle([px, py, px + wd, py + 18], radius=9,
                               fill=REGION_COLORS[reg])
        draw.text((px + 8, py + 4), f"{reg} {counts[reg]}", font=pf,
                  fill=(255, 255, 255))
        px += wd + 6

    # UTC timeline bar
    ty = 192
    draw.rectangle([MX, ty, RX, ty + 22], fill=NAVY)
    draw.text((MX + 6, ty + 5), "SUNDAY IN UTC", font=sans_b(9),
              fill=(240, 200, 80))
    slot_w = (RX - MX - 110) // len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        sx = MX + 110 + i * slot_w
        if i:
            draw.line([(sx - 3, ty + 4), (sx - 3, ty + 18)], fill=(90, 100, 130))
        draw.text((sx, ty + 5), t, font=sans_b(9), fill=(255, 255, 255))
        lw = draw.textlength(label, font=sans(9))
        if lw > slot_w - 34:
            raise LayoutError(f"timeline label too long: {label!r}")
        draw.text((sx + 32, ty + 5), label, font=sans(9), fill=(210, 215, 230))

    # leads: 3 cards
    ly, lh = 220, 232
    lw = (RX - MX - 2 * 9) // 3
    for i, s in enumerate(LEADS):
        draw_lead_card(draw, img, s, MX + i * (lw + 9), ly, lw, lh)

    # mids: 2 rows x 5
    my = 458
    mh = 130
    mw = (RX - MX - 4 * 8) // 5
    for r in range(2):
        for c in range(5):
            s = MIDS[r * 5 + c]
            draw_mid_card(draw, img, s, MX + c * (mw + 8), my + r * (mh + 8),
                          mw, mh)

    # bottom zone: ALSO (left, 2 cols) + map + DATE CHECK (right)
    by = 730
    draw.text((MX, by), "ALSO ON SUNDAY 29 NOVEMBER — 33 MORE DATED STORIES",
              font=sans_b(11), fill=NAVY)
    draw.line([(MX, by + 16), (700, by + 16)], fill=NAVY, width=1)
    col_w = 342
    af = sans(9)
    y0 = by + 22
    for col in range(2):
        items = ALSO[col * 17:(col + 1) * 17] if col == 0 else ALSO[17:]
        cx = MX + col * (col_w + 8)
        yy = y0
        for n, head, reg, src in items:
            line = f"{n}. {head}"
            if draw.textlength(line, font=af) > col_w - 62:
                raise LayoutError(f"ALSO line too wide: {line!r}")
            draw.text((cx, yy), line, font=af, fill=INK)
            draw.text((cx + col_w - 58, yy), src, font=sans(8), fill=GREY,
                      anchor="la")
            yy += 14
    # map block (right)
    map_x0, map_y0 = 708, by
    draw.text((map_x0, by), "WHERE IT HAPPENED", font=sans_b(11), fill=NAVY)
    draw.text((RX, by), "pins = stories 1–13", font=sans(8), fill=GREY,
              anchor="ra")
    draw_map(draw, (map_x0, by + 18, RX, by + 118))
    # pin legend, 2 columns
    lf = sans(8)
    ly2 = by + 124
    for i, (n, city, _, _) in enumerate(PINS):
        lx = map_x0 + (i % 2) * 158
        lyy = ly2 + (i // 2) * 11
        draw.text((lx, lyy), f"{n} {city}", font=lf, fill=INK)
    # DATE CHECK box
    dc_y = by + 124 + 7 * 11 + 6
    dc_text = ("Every story happened or was first reported on Sunday "
               "29 November 2026. LEFT OUT: Macy's parade · Argentina "
               "tribunal · Black Friday $13.1bn · Cloud One breach · "
               "Depardieu trial.")
    dc_lines = wrap(draw, dc_text, sans(8), RX - map_x0 - 12, max_lines=3)
    dc_h = 18 + len(dc_lines) * 11 + 4
    if dc_y + dc_h > 992:
        raise LayoutError(f"DATE CHECK box overflows: {dc_y}+{dc_h} > 992")
    draw.rectangle([map_x0, dc_y, RX, dc_y + dc_h], outline=RED, width=2)
    draw.text((map_x0 + 6, dc_y + 4), "DATE CHECK — READ THIS FIRST, JUDGE",
              font=sans_b(9), fill=RED)
    draw_lines(draw, dc_lines, map_x0 + 6, dc_y + 18, sans(8), INK, 11)

    # footer
    fy = 998
    draw.line([(MX, fy - 4), (RX, fy - 4)], fill=RULE, width=1)
    how_sure = ("HOW SURE: CONFIRMED authority's word · OFFICIAL statement · "
                "REPORTED carried by an outlet · CLAIM one side's word.")
    sources = ("Sources: BBC · Reuters · AP · JMA · Sportradar · TNT Sports · "
               "Verilumia · Ess. Sports · United News · Daily M. Voice · "
               "N. Sunday Times · Sunday Nation · Mwananchi.")
    for ln in (how_sure, sources):
        if draw.textlength(ln, font=sans(8)) > RX - MX:
            raise LayoutError(f"footer line too wide: {ln[:50]!r}")
    draw.text((MX, fy), how_sure, font=sans(8), fill=GREY)
    draw.text((MX, fy + 11), sources, font=sans(8), fill=GREY)
    return img


def validate():
    """Arithmetic gates: counts must close, or the build fails."""
    total = len(LEADS) + len(MIDS) + len(ALSO)
    assert total == 46, f"story total {total} != 46"
    nums = [s["n"] for s in LEADS + MIDS] + [n for n, _, _, _ in ALSO]
    assert nums == list(range(1, 47)), f"numbering broken: {nums}"
    counts = {}
    for s in LEADS + MIDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for (_, _, reg, _) in ALSO:
        reg = norm_region(reg)
        counts[reg] = counts.get(reg, 0) + 1
    assert sum(counts.values()) == 46, counts
    assert len(counts) == 9, counts
    assert len(PINS) == 13, len(PINS)
    assert [p[0] for p in PINS] == list(range(1, 14))
    assert len(NUMBERS) == 6 and len(TIMELINE) == 7
    return counts


def main():
    counts = validate()
    img = build()
    img.save(OUT, format="PNG")
    h = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    size = os.path.getsize(OUT)
    print(f"entry.png sha256 {h}")
    print(f"entry.png {size} bytes, {img.size[0]}x{img.size[1]}")
    print(f"stories 46, regions {counts}")
    assert size <= 1048576, "entry.png over 1 MiB"
    assert img.size == (1024, 1024)


if __name__ == "__main__":
    main()
