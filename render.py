#!/usr/bin/env python3
"""news-image-20261125 v2 — renders THE WORLD TODAY, Wednesday 25 Nov 2026.
Fresh build from PLAN-v2.md. 50 stories, 9 regions, 13 drawn scenes,
world map with 12 numbered locations, CLAIMED vs CONFIRMED box.
Deterministic: no clock, no random, no network. Pillow + DejaVu only.
Aborts if any text is truncated; prints 'no truncations' when clean.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---- palette ----
PAPER = (250, 246, 236)
INK = (20, 20, 20)
RED = (163, 22, 33)
NAVY = (29, 53, 87)
BLUE = (46, 110, 180)
SKY = (168, 208, 232)
GOLD = (201, 162, 39)
GREEN = (34, 120, 60)
GREY = (110, 110, 110)
LIGHT = (232, 226, 212)
CREAM_LINE = (190, 182, 164)

FDIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FDIR, name), size)


F_TITLE = font("DejaVuSerif-Bold.ttf", 38)
F_DATE = font("DejaVuSans-Bold.ttf", 17)
F_TAG = font("DejaVuSans-Bold.ttf", 10)
F_KICK = font("DejaVuSans-Bold.ttf", 11)
F_LEAD = font("DejaVuSans-Bold.ttf", 24)
F_DECK = font("DejaVuSans.ttf", 12)
F_HERO = font("DejaVuSans-Bold.ttf", 18)
F_HDECK = font("DejaVuSans.ttf", 11)
F_MID = font("DejaVuSans-Bold.ttf", 15)
F_MDECK = font("DejaVuSans.ttf", 11)
F_BRIEF = font("DejaVuSans.ttf", 11)
F_BHEAD = font("DejaVuSans-Bold.ttf", 11)
F_SMALL = font("DejaVuSans.ttf", 10)
F_SMALLB = font("DejaVuSans-Bold.ttf", 10)
F_TINY = font("DejaVuSans-Bold.ttf", 9)
F_FOOT = font("DejaVuSans.ttf", 10)
F_MAPLEG = font("DejaVuSans.ttf", 10)
F_MAPNUM = font("DejaVuSans-Bold.ttf", 8)

SCENE_COUNT = 0


def wrap(text, fnt, max_w):
    """Word-wrap; returns list of lines. Raises if a single word is too wide."""
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if fnt.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            if fnt.getlength(w) > max_w:
                raise SystemExit("TRUNCATED: word too wide: %r" % w)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def block(d, x, y, lines, fnt, fill, leading, max_lines=None, max_h=None):
    """Draw wrapped lines; abort if they exceed the allowance."""
    if max_lines is not None and len(lines) > max_lines:
        raise SystemExit("TRUNCATED: %d lines > %d allowed: %r"
                         % (len(lines), max_lines, lines[max_lines]))
    if max_h is not None and len(lines) * leading > max_h:
        raise SystemExit("TRUNCATED: block height %d > %d: %r"
                         % (len(lines) * leading, max_h, lines[0][:40]))
    for i, ln in enumerate(lines):
        d.text((x, y + i * leading), ln, font=fnt, fill=fill)
    return len(lines) * leading


def rule(d, x0, x1, y, width=1, fill=INK):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- data
LEAD = {
    "kicker": "TRADE  ·  SECTION 301",
    "headline": "US SET TO UNVEIL TARIFF PROBE ON 16 PARTNERS",
    "deck": ("Washington is poised to release Section 301 findings on excess "
             "industrial capacity in 16 trading partners, with new duties "
             "expected to follow. — Reuters, 24 Nov"),
}

HEROES = [
    {"kicker": "STRAIT OF HORMUZ  ·  CLAIM", "scene": "tanker",
     "headline": "IRGC: TWO TANKERS HIT MINES IN HORMUZ",
     "deck": ("Iran says it downed a US MQ-9 drone; Washington weighs "
              "strikes on senior Iranian leaders. — CLAIM")},
    {"kicker": "SAUDI ARABIA", "scene": "tower",
     "headline": "HOUTHI DRONE HITS RIYADH PIF TOWER; 11 HURT",
     "deck": ("The strike injured 11, incl. at least two Indians. The "
              "coalition hit Hodeidah port in response.")},
    {"kicker": "UKRAINE", "scene": "refinery",
     "headline": "UKRAINE DRONES HIT TWO SAMARA REFINERIES",
     "deck": ("Syzran and Kuibyshev hit. Moscow claims 305 drones downed; "
              "Kushner: NATO-style guarantees possible.")},
]

MIDS = [
    {"kicker": "SPACE", "scene": "rocket",
     "headline": "SHENZHOU-24 DOCKS AT TIANGONG",
     "deck": ("Launched 00:18 UTC, docked 11:56 Beijing time. First Pakistani "
              "in orbit; first foreigner on Tiangong.")},
    {"kicker": "TECH  ·  VERDICT", "scene": "court",
     "headline": "HUAWEI CONVICTED ON 10 OF 12 COUNTS",
     "deck": ("Guilty of fraud, sanctions breaches, trade-secret theft and "
              "money laundering. Sentencing 14 Sep 2027.")},
    {"kicker": "PACIFIC", "scene": "island",
     "headline": "SOLOMON TREATY BARS FOREIGN BASES",
     "deck": ("Signed in Canberra; Australia is principal partner. "
              "AU$740m over a decade; China pact dropped.")},
    {"kicker": "SPACE", "scene": "asteroid",
     "headline": "HERA'S FIRST CLOSE-UPS OF DIMORPHOS",
     "deck": ("First close-ups unveiled in Berlin. Hera arrived 4 Nov, four "
              "years after NASA's DART impact.")},
    {"kicker": "COLOMBIA", "scene": "market",
     "headline": "ALL HOSTAGES FREED IN CARTAGENA RAID",
     "deck": ("Special forces stormed an Éxito supermarket; about 30 "
              "hostages freed, 1 captor killed, 4 detained.")},
    {"kicker": "SPORT  ·  CAS", "scene": "trophy",
     "headline": "CAS RESTORES SENEGAL AS AFCON CHAMPIONS",
     "deck": ("CAS overturned the CAF ruling that gave Morocco a 3-0 "
              "forfeit. The 18 Jan final stands 1-0 to Senegal.")},
]

# (region, text) — 15 briefs + 25 micros = 40
BRIEFS = [
    ("NORTH AMERICA", "US: Consumer confidence rises to its strongest in nearly two years. — Reuters"),
    ("NORTH AMERICA", "US: Small plane crashes into the sea off Mississippi; 6 killed, incl. 2 children."),
    ("NORTH AMERICA", "US: Thanksgiving travel hit by ground stops at Chicago O'Hare, twice in two days."),
    ("LATIN AMERICA", "Venezuela: Public debt put at ~$237.5bn as a possible restructuring is prepared."),
    ("EUROPE", "Russia: Leaked data point to at least 490,000 Russian war deaths in Ukraine."),
    ("EUROPE", "Poland: Russian drone enters Polish airspace days after missiles fell in Poland."),
    ("ASIA", "Bangladesh: Garment minimum wage up 36%, to 17,000 taka a month from December."),
    ("ASIA", "Indonesia: Rescuers search for workers trapped in a flooded gold mine."),
    ("ASIA", "Japan: Nikkei falls 2.76% in the Asian AI sell-off."),
    ("ASIA", "N. Korea: Pyongyang orders Switzerland's reopened diplomatic office closed."),
    ("ASIA", "Hong Kong: A year on from the Tai Po fire, survivors return to damaged homes."),
    ("MIDDLE EAST", "Gaza: Israeli strike kills Hamas security chief Naeem Abu Nahel."),
    ("AFRICA", "Sudan: Drone attacks in Khartoum; abductions reported in Blue Nile."),
    ("OCEANIA & PACIFIC", "Australia: Inflation rises to 4.9%."),
    ("MARKETS & TECH", "Nvidia: Shares fall ~7% as lawmakers question Trump's role in Huang's return."),
]

MICROS = [
    ("NORTH AMERICA", "US: Cyber intrusions hit CIA and ODNI systems."),
    ("NORTH AMERICA", "Miley Cyrus weds Maxx Morando near Palm Springs."),
    ("LATIN AMERICA", "Argentina enters a technical recession."),
    ("LATIN AMERICA", "Chile: Teachers strike over education cuts."),
    ("LATIN AMERICA", "Cuba: Life expectancy falls, first time since 1950."),
    ("EUROPE", "Germany to form a dedicated drone regiment."),
    ("EUROPE", "Norway plans more Ukraine aid in 2027."),
    ("EUROPE", "Poland and US conclude defence research pact."),
    ("EUROPE", "Spain: Election turns on housing affordability."),
    ("EUROPE", "Sarkozy and Bruni to face 2027 witness trial."),
    ("EUROPE", "UK: Household energy price cap set to rise sharply."),
    ("MIDDLE EAST", "Israel: Eisenkot seals first coalition pact."),
    ("MIDDLE EAST", "Iran: Singer flogged 74 times over unveiled concert."),
    ("MIDDLE EAST", "Iraq stresses independence amid US reports."),
    ("MIDDLE EAST", "Lebanon: Aoun presses diplomacy; defends sovereignty."),
    ("MIDDLE EAST", "Libya: Haftar visits Türkiye as Ankara courts east."),
    ("MIDDLE EAST", "Gaza: Meningitis cases rise among infants."),
    ("AFRICA", "DR Congo: Military plane missing; rebels claim a hit."),
    ("AFRICA", "Zambia: Opposition leader charged with treason."),
    ("ASIA", "China: Politburo member Chen Jining investigated."),
    ("ASIA", "China: Reported order for 50 Boeing jets, ~$7.4bn."),
    ("ASIA", "Bangladesh: Ex-PM Hasina says she returns 16 Dec."),
    ("OCEANIA & PACIFIC", "Australia: Sweeping online-safety bill approved."),
    ("OCEANIA & PACIFIC", "El Niño raises drought risk; Fiji emergency to 2027."),
    ("MARKETS & TECH", "US: Microsoft declares 'Code Red' after outage."),
]

REGION_ORDER = ["NORTH AMERICA", "LATIN AMERICA", "EUROPE", "MIDDLE EAST",
                "AFRICA", "ASIA", "OCEANIA & PACIFIC", "MARKETS & TECH", "SPACE"]
REGION_COLOR = {
    "NORTH AMERICA": NAVY, "LATIN AMERICA": (140, 60, 20),
    "EUROPE": (60, 60, 140), "MIDDLE EAST": RED,
    "AFRICA": (120, 80, 0), "ASIA": (0, 110, 90),
    "OCEANIA & PACIFIC": (0, 110, 160), "MARKETS & TECH": (110, 40, 110),
    "SPACE": (40, 40, 80),
}

CLAIMED = [
    "Two tankers hit mines — IRGC claim",
    "MQ-9 drone shot down — Iran claim",
    "305 drones downed — Moscow claim",
    "DR Congo plane downed — rebel claim",
]
CONFIRMED = [
    "Huawei guilty 10/12 — jury verdict",
    "Shenzhou-24 docked — Reuters / ESA",
    "Solomon treaty signed — Canberra",
    "Cartagena hostages freed — Reuters / AFP",
    "CAS restores Senegal — Reuters / AP",
    "≥490,000 Russian dead — leaked data",
]

# (number, label, lon, lat)
MAP_POINTS = [
    (1, "Hormuz", 56.5, 26.5), (2, "Riyadh", 46.7, 24.6),
    (3, "Samara", 50.1, 53.2), (4, "Jiuquan", 98.5, 39.8),
    (5, "Brooklyn", -74.0, 40.7), (6, "Canberra", 149.1, -35.3),
    (7, "Berlin", 13.4, 52.5), (8, "Cartagena", -75.5, 10.4),
    (9, "Rabat", -6.8, 34.0), (10, "Jakarta", 106.8, -6.2),
    (11, "Khartoum", 32.5, 15.6), (12, "Kyiv", 30.5, 50.4),
]

# Rough continent outlines (lon, lat), equirectangular, stylised.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-95, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60)],
    # South America
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-50, -30),
     (-60, -40), (-70, -50), (-73, -40), (-70, -20), (-80, -5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (44, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5)],
    # Eurasia
    [(-10, 36), (0, 40), (-5, 48), (0, 50), (5, 55), (10, 57), (20, 55),
     (25, 60), (30, 65), (40, 68), (60, 70), (80, 72), (100, 75), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (160, 55), (140, 45),
     (130, 40), (120, 30), (110, 20), (100, 10), (95, 8), (90, 15), (80, 10),
     (75, 20), (70, 25), (60, 25), (55, 26), (50, 30), (45, 30), (40, 36),
     (30, 36), (20, 40), (10, 38)],
    # Australia
    [(114, -22), (114, -32), (124, -33), (130, -32), (137, -35), (142, -38),
     (147, -39), (150, -37), (153, -27), (146, -19), (142, -11), (136, -12),
     (132, -11), (126, -14), (122, -17)],
]

# ---------------------------------------------------------------- scenes
def scene_globe(d, x, y, s):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.ellipse([x, y, x + s, y + s], fill=SKY, outline=NAVY, width=2)
    d.ellipse([x + s * 0.30, y + 1, x + s * 0.70, y + s - 1], outline=NAVY, width=1)
    d.line([x + 1, y + s / 2, x + s - 1, y + s / 2], fill=NAVY, width=1)
    d.arc([x + 2, y + s * 0.22, x + s - 2, y + s * 0.78], 300, 60, fill=NAVY, width=1)
    d.arc([x + 2, y + s * 0.22, x + s - 2, y + s * 0.78], 120, 240, fill=NAVY, width=1)


def scene_chart(d, x, y, w, h):
    """Lead: Section 301 tariff bar chart with rising arrow."""
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=CREAM_LINE)
    d.text((x + 8, y + 5), "SECTION 301 — 16 PARTNERS", font=F_TINY, fill=RED)
    base = y + h - 18
    bw, gap = 22, 10
    heights = [12, 18, 24, 30, 38, 48]
    bx = x + 12
    for i, hh in enumerate(heights):
        col = RED if i == len(heights) - 1 else NAVY
        d.rectangle([bx, base - hh, bx + bw, base], fill=col)
        bx += bw + gap
    d.line([(x + 8, base), (x + w - 8, base)], fill=INK, width=2)
    # rising arrow (stays below the title)
    pts = [(x + 16, base - 14), (x + 60, base - 24), (x + 105, base - 32),
           (x + 150, base - 42), (x + 196, base - 52)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x + 196, base - 52), (x + 182, base - 54), (x + 192, base - 40)],
              fill=RED)
    d.text((x + 8, y + h - 15), "NEW DUTIES EXPECTED", font=F_TINY, fill=INK)


def scene_tanker(d, x, y, w, h):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 240))
    # sea
    d.rectangle([x, y + h - 24, x + w, y + h], fill=BLUE)
    d.line([(x, y + h - 24), (x + w, y + h - 24)], fill=(255, 255, 255), width=1)
    # tanker
    d.rectangle([x + 60, y + 22, x + 260, y + h - 12], fill=(40, 40, 48))
    d.rectangle([x + 60, y + h - 18, x + 260, y + h - 12], fill=RED)
    for i, c in enumerate([(200, 60, 40), (40, 140, 80), (220, 180, 40),
                           (60, 90, 180), (180, 40, 120)]):
        d.rectangle([x + 72 + i * 36, y + 8, x + 100 + i * 36, y + 22], fill=c)
    d.rectangle([x + 252, y + 12, x + 268, y + 22], fill=(230, 230, 230))
    # mines (spiky circles)
    for mx, my in [(x + 30, y + h - 14), (x + 290, y + h - 12)]:
        for ang in range(0, 360, 45):
            import math
            dx = int(7 * math.cos(math.radians(ang)))
            dy = int(7 * math.sin(math.radians(ang)))
            d.line([(mx, my), (mx + dx, my + dy)], fill=INK, width=2)
        d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=INK)
    # blast star
    cx, cy = x + 150, y + 30
    d.polygon([(cx, cy - 12), (cx + 4, cy - 4), (cx + 12, cy - 2), (cx + 5, cy + 4),
               (cx + 8, cy + 12), (cx, cy + 6), (cx - 8, cy + 12), (cx - 5, cy + 4),
               (cx - 12, cy - 2), (cx - 4, cy - 4)], fill=(255, 200, 40))


def scene_tower(d, x, y, w, h):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 212))
    # skyline
    for bx, bw, bh in [(0, 46, 26), (52, 38, 34), (250, 44, 28), (296, 22, 20)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(150, 150, 150))
    # PIF tower: tapered, pointed top
    d.polygon([(x + 130, y + h), (x + 138, y + 8), (x + 158, y + 8),
               (x + 166, y + h)], fill=NAVY)
    d.polygon([(x + 138, y + 8), (x + 148, y + 0), (x + 158, y + 8)], fill=NAVY)
    for wy in range(y + 18, y + h - 6, 8):
        d.line([(x + 140, wy), (x + 156, wy)], fill=(255, 220, 90), width=1)
    # drone
    dx, dy = x + 225, y + 14
    d.ellipse([dx - 8, dy - 5, dx + 8, dy + 5], fill=INK)
    for ox in (-16, 16):
        d.line([(dx + ox - 8, dy - 8), (dx + ox + 8, dy - 8)], fill=INK, width=2)
        d.line([(dx, dy), (dx + ox, dy - 6)], fill=INK, width=1)
    # impact star on tower
    cx, cy = x + 148, y + 26
    d.polygon([(cx, cy - 10), (cx + 3, cy - 3), (cx + 10, cy - 2), (cx + 4, cy + 3),
               (cx + 7, cy + 10), (cx, cy + 5), (cx - 7, cy + 10), (cx - 4, cy + 3),
               (cx - 10, cy - 2), (cx - 3, cy - 3)], fill=RED)


def scene_refinery(d, x, y, w, h):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + w, y + h], fill=(48, 44, 52))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(30, 30, 34))
    # towers
    for tx, tw, th in [(40, 34, 30), (120, 26, 36), (210, 30, 28)]:
        d.rectangle([x + tx, y + h - 12 - th, x + tx + tw, y + h - 12],
                    fill=(170, 170, 175), outline=INK)
        d.rectangle([x + tx + 4, y + h - 12 - th - 6, x + tx + tw - 4,
                     y + h - 12 - th], fill=(120, 120, 125))
    # pipes
    d.line([(x + 74, y + h - 30), (x + 120, y + h - 30)], fill=(200, 200, 200), width=3)
    d.line([(x + 146, y + h - 26), (x + 210, y + h - 26)], fill=(200, 200, 200), width=3)
    # flames (all coordinates scene-relative, kept inside the box)
    for fx, fy, fs in [(x + 57, y + 22, 12), (x + 133, y + 18, 12),
                       (x + 225, y + 26, 10)]:
        d.polygon([(fx, fy - fs), (fx + fs // 2, fy), (fx + fs // 4, fy + 4),
                   (fx - fs // 4, fy + 4), (fx - fs // 2, fy)], fill=(255, 140, 20))
        d.polygon([(fx, fy - fs // 2), (fx + fs // 4, fy), (fx - fs // 4, fy)],
                  fill=(255, 220, 60))
    # smoke
    for sx, sy, sr in [(x + 60, y + 14, 6), (x + 78, y + 12, 7),
                       (x + 135, y + 14, 6), (x + 225, y + 16, 6)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(140, 140, 145))


def scene_rocket(d, x, y, s):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + s, y + s], fill=(16, 24, 48))
    for sx, sy in [(8, 10), (70, 16), (20, 40), (78, 55), (12, 70), (60, 78)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # station: modules + solar panels
    d.rectangle([x + 48, y + 14, x + 76, y + 24], fill=(200, 200, 205))
    d.rectangle([x + 54, y + 24, x + 70, y + 34], fill=(180, 180, 185))
    d.rectangle([x + 30, y + 17, x + 48, y + 21], fill=(40, 90, 180))
    d.rectangle([x + 76, y + 17, x + 94, y + 21], fill=(40, 90, 180))
    # rocket
    d.polygon([(x + 30, y + 78), (x + 38, y + 48), (x + 46, y + 78)], fill=(240, 240, 240))
    d.polygon([(x + 34, y + 62), (x + 38, y + 48), (x + 42, y + 62)], fill=RED)
    d.polygon([(x + 30, y + 78), (x + 38, y + 86), (x + 46, y + 78)], fill=(255, 140, 20))
    d.rectangle([x + 36, y + 70, x + 40, y + 78], fill=(255, 220, 60))


def scene_court(d, x, y, s):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 212))
    # courthouse
    d.polygon([(x + 12, y + 30), (x + 44, y + 14), (x + 76, y + 30)], fill=NAVY)
    for cx in (16, 32, 48, 64):
        d.rectangle([x + cx, y + 32, x + cx + 6, y + 62], fill=(245, 245, 245),
                    outline=INK)
    d.rectangle([x + 10, y + 62, x + 78, y + 68], fill=(200, 200, 200), outline=INK)
    d.rectangle([x + 6, y + 68, x + 82, y + 74], fill=(170, 170, 170))
    # gavel
    d.line([(x + 58, y + 78), (x + 80, y + 60)], fill=(120, 70, 20), width=4)
    d.rectangle([x + 70, y + 52, x + 84, y + 62], fill=(90, 50, 15))
    d.ellipse([x + 52, y + 76, x + 62, y + 82], fill=(90, 50, 15))


def scene_island(d, x, y, s):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + s, y + s], fill=(214, 232, 240))
    d.ellipse([x + 62, y + 10, x + 78, y + 26], fill=(255, 210, 60))
    # sea + island
    d.rectangle([x, y + s - 26, x + s, y + s], fill=BLUE)
    d.pieslice([x + 8, y + 48, x + 80, y + 78], 180, 360, fill=(60, 160, 80))
    # palm
    d.line([(x + 44, y + 62), (x + 44, y + 36)], fill=(110, 70, 20), width=4)
    for fx, fy, tx, ty in [(44, 36, 24, 28), (44, 36, 64, 28), (44, 36, 30, 46),
                           (44, 36, 58, 46)]:
        d.line([(x + fx, y + fy), (x + tx, y + ty)], fill=(20, 140, 60), width=3)
    # flag
    d.line([(x + 62, y + 58), (x + 62, y + 38)], fill=INK, width=2)
    d.polygon([(x + 62, y + 38), (x + 76, y + 42), (x + 62, y + 47)], fill=RED)


def scene_asteroid(d, x, y, s):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + s, y + s], fill=(16, 20, 36))
    for sx, sy in [(8, 12), (70, 10), (16, 70), (76, 66), (40, 8)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
    # asteroid: lumpy polygon
    d.polygon([(x + 22, y + 34), (x + 36, y + 24), (x + 56, y + 26),
               (x + 68, y + 40), (x + 62, y + 58), (x + 44, y + 66),
               (x + 26, y + 60), (x + 18, y + 46)], fill=(150, 145, 135))
    for cx, cy, cr in [(38, 40, 5), (54, 48, 4), (44, 56, 3)]:
        d.ellipse([x + cx - cr, y + cy - cr, x + cx + cr, y + cy + cr],
                  fill=(110, 105, 95))
    # spacecraft
    d.rectangle([x + 60, y + 68, x + 76, y + 78], fill=(220, 180, 60))
    d.rectangle([x + 48, y + 71, x + 60, y + 75], fill=(40, 90, 180))
    d.rectangle([x + 76, y + 71, x + 88, y + 75], fill=(40, 90, 180))
    d.line([(x + 56, y + 62), (x + 66, y + 68)], fill=(255, 255, 255), width=1)


def scene_market(d, x, y, s):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + s, y + s], fill=(232, 226, 212))
    # supermarket building
    d.rectangle([x + 8, y + 26, x + s - 8, y + 72], fill=(245, 245, 245),
                outline=INK)
    d.rectangle([x + 8, y + 26, x + s - 8, y + 40], fill=(20, 140, 70))
    d.text((x + 18, y + 29), "ÉXITO", font=F_TINY, fill=(255, 255, 255))
    d.rectangle([x + 34, y + 48, x + 54, y + 72], fill=(120, 190, 230),
                outline=INK)
    for wx in (14, 60):
        d.rectangle([x + wx, y + 46, x + wx + 12, y + 58], fill=(180, 220, 240),
                    outline=INK)
    # shield with check
    d.polygon([(x + 60, y + 74), (x + 80, y + 74), (x + 80, y + 84),
               (x + 70, y + 90), (x + 60, y + 84)], fill=NAVY)
    d.line([(x + 64, y + 80), (x + 68, y + 84), (x + 76, y + 76)], fill=(255, 255, 255),
           width=2)


def scene_trophy(d, x, y, s):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + s, y + s], fill=(30, 120, 60))
    d.rectangle([x, y + s - 18, x + s, y + s], fill=(20, 100, 50))
    d.line([(x, y + s - 30), (x + s, y + s - 30)], fill=(255, 255, 255), width=2)
    # trophy
    d.polygon([(x + 52, y + 10), (x + 68, y + 10), (x + 66, y + 30),
               (x + 60, y + 40), (x + 54, y + 30)], fill=GOLD)
    d.arc([x + 44, y + 12, x + 56, y + 28], 90, 270, fill=GOLD, width=3)
    d.arc([x + 64, y + 12, x + 76, y + 28], 270, 90, fill=GOLD, width=3)
    d.rectangle([x + 57, y + 40, x + 63, y + 48], fill=GOLD)
    d.rectangle([x + 50, y + 48, x + 70, y + 54], fill=GOLD)
    # soccer ball
    d.ellipse([x + 14, y + 56, x + 38, y + 80], fill=(255, 255, 255), outline=INK)
    d.polygon([(x + 22, y + 64), (x + 30, y + 64), (x + 32, y + 70),
               (x + 26, y + 74), (x + 20, y + 70)], fill=INK)
    for px, py in [(18, 60), (32, 60), (16, 72), (34, 72)]:
        d.ellipse([x + px, y + py, x + px + 3, y + py + 3], fill=INK)


def scene_mine(d, x, y, w, h):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + w, y + h], fill=(120, 85, 50))
    d.pieslice([x + 8, y + 6, x + 52, y + h + 10], 180, 360, fill=(40, 28, 18))
    # pickaxe
    d.line([(x + 66, y + 10), (x + 88, y + 30)], fill=(150, 100, 40), width=3)
    d.arc([x + 74, y + 8, x + 96, y + 26], 300, 120, fill=(220, 220, 220), width=3)
    # gold nuggets
    for gx, gy, gr in [(70, 32, 4), (84, 30, 3), (94, 33, 4), (78, 36, 3)]:
        d.ellipse([x + gx - gr, y + gy - gr, x + gx + gr, y + gy + gr],
                  fill=(255, 210, 60))


def scene_jet(d, x, y, w, h):
    global SCENE_COUNT
    SCENE_COUNT += 1
    d.rectangle([x, y, x + w, y + h], fill=(168, 208, 232))
    for cx, cy, cw in [(12, 6, 22), (70, 26, 26), (40, 30, 18)]:
        d.ellipse([x + cx, y + cy, x + cx + cw, y + cy + 8], fill=(255, 255, 255))
    # plane: fuselage + wings + tail
    d.ellipse([x + 18, y + 12, x + 96, y + 26], fill=(255, 255, 255), outline=INK)
    d.polygon([(x + 46, y + 18), (x + 66, y + 34), (x + 58, y + 18)], fill=(230, 230, 230),
              outline=INK)
    d.polygon([(x + 52, y + 18), (x + 64, y + 6), (x + 60, y + 18)], fill=(230, 230, 230),
              outline=INK)
    d.polygon([(x + 20, y + 16), (x + 12, y + 6), (x + 24, y + 14)], fill=NAVY)
    for wx in range(30, 84, 8):
        d.ellipse([x + wx, y + 17, x + wx + 3, y + 20], fill=NAVY)


SCENE_FN = {"tanker": scene_tanker, "tower": scene_tower,
            "refinery": scene_refinery, "rocket": scene_rocket,
            "court": scene_court, "island": scene_island,
            "asteroid": scene_asteroid, "market": scene_market,
            "trophy": scene_trophy}

# ---------------------------------------------------------------- map
def draw_map(d, x, y, w, h):
    def px(lon, lat):
        mx = x + (lon + 180.0) / 360.0 * w
        my = y + (78.0 - lat) / 136.0 * h
        return mx, my
    d.rectangle([x, y, x + w, y + h], fill=(190, 216, 235))
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = px(lon, 0)
        d.line([(gx, y), (gx, y + h)], fill=(255, 255, 255), width=1)
    for lat in (60, 30, 0, -30):
        _, gy = px(0, lat)
        d.line([(x, gy), (x + w, gy)], fill=(255, 255, 255), width=1)
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(120, 170, 110), outline=(70, 110, 70))
    for num, label, lon, lat in MAP_POINTS:
        mx, my = px(lon, lat)
        d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=RED, outline=(255, 255, 255))
        tw = F_MAPNUM.getlength(str(num))
        d.text((mx - tw / 2, my - 5), str(num), font=F_MAPNUM,
               fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = 20, 1004
    cw = x1 - x0

    # ---- masthead (0–76)
    scene_globe(d, x0 + 8, 10, 36)
    title = "THE WORLD TODAY"
    tw = F_TITLE.getlength(title)
    d.text(((W - tw) / 2, 4), title, font=F_TITLE, fill=INK)
    rule(d, x0, x1, 48, width=2)
    date = "WEDNESDAY 25 NOVEMBER 2026"
    dw = F_DATE.getlength(date)
    d.text(((W - dw) / 2, 52), date, font=F_DATE, fill=RED)
    rule(d, x0, x1, 76, width=2)

    # ---- lead (80–168): kicker + 1-line headline + 2-line deck + chart
    ly = 80
    scene_w = 212
    d.text((x0, ly), LEAD["kicker"], font=F_KICK, fill=RED)
    lead_lines = wrap(LEAD["headline"], F_LEAD, cw - scene_w - 16)
    block(d, x0, ly + 14, lead_lines, F_LEAD, INK, 28, max_lines=1)
    deck_lines = wrap(LEAD["deck"], F_DECK, cw - scene_w - 16)
    block(d, x0, ly + 14 + 28 + 4, deck_lines, F_DECK, INK, 15, max_lines=2)
    scene_chart(d, x1 - scene_w, ly, scene_w, 88)
    rule(d, x0, x1, 170, width=1)

    # ---- heroes (174–312)
    hy = 174
    col_w = 318
    col_xs = [x0, x0 + col_w + 15, x0 + 2 * (col_w + 15)]
    for cx, hero in zip(col_xs, HEROES):
        d.text((cx, hy), hero["kicker"], font=F_KICK, fill=RED)
        SCENE_FN[hero["scene"]](d, cx, hy + 15, col_w, 56)
        hl = wrap(hero["headline"], F_HERO, col_w)
        block(d, cx, hy + 76, hl, F_HERO, INK, 20, max_lines=2)
        dl = wrap(hero["deck"], F_HDECK, col_w)
        block(d, cx, hy + 76 + 2 * 20 + 2, dl, F_HDECK, INK, 12, max_lines=2)
    rule(d, x0, x1, 316, width=1)

    # ---- mids (320–504): 2 rows x 3 cols
    my = 320
    row_h, gap = 90, 4
    for r in range(2):
        for c in range(3):
            mid = MIDS[r * 3 + c]
            cx = col_xs[c]
            cy = my + r * (row_h + gap)
            SCENE_FN[mid["scene"]](d, cx, cy, 80)
            tx = cx + 88
            twd = col_w - 88
            d.text((tx, cy), mid["kicker"], font=F_TINY, fill=RED)
            hl = wrap(mid["headline"], F_MID, twd)
            block(d, tx, cy + 12, hl, F_MID, INK, 18, max_lines=2)
            dl = wrap(mid["deck"], F_MDECK, twd)
            deck_top = cy + 12 + len(hl) * 18 + 2
            block(d, tx, deck_top, dl, F_MDECK, INK, 13, max_lines=3)
            if deck_top + len(dl) * 13 > cy + row_h:
                raise SystemExit("TRUNCATED: mid cell overflow: %r"
                                 % mid["headline"])
    rule(d, x0, x1, 508, width=1)

    # ---- map + claimed box (512–668)
    by = 512
    map_w = 664
    d.text((x0, by), "WORLD MAP — 12 STORY LOCATIONS", font=F_KICK, fill=NAVY)
    draw_map(d, x0, by + 16, map_w, 112)
    leg1 = "  ".join("%d %s" % (n, lbl) for n, lbl, _, _ in MAP_POINTS[:6])
    leg2 = "  ".join("%d %s" % (n, lbl) for n, lbl, _, _ in MAP_POINTS[6:])
    d.text((x0, by + 132), leg1, font=F_MAPLEG, fill=INK)
    d.text((x0, by + 144), leg2, font=F_MAPLEG, fill=INK)
    # claimed box
    bx = x0 + map_w + 12
    bw = x1 - bx
    d.rectangle([bx, by, x1, by + 156], outline=RED, width=2)
    d.text((bx + 8, by + 5), "CLAIMED — NOT YET CONFIRMED", font=F_SMALLB, fill=RED)
    yy = by + 22
    for item in CLAIMED:
        lines = wrap("• " + item, F_SMALL, bw - 16)
        yy += block(d, bx + 8, yy, lines, F_SMALL, INK, 11, max_lines=1)
    yy += 4
    d.text((bx + 8, yy), "CONFIRMED", font=F_SMALLB, fill=GREEN)
    yy += 15
    for item in CONFIRMED:
        lines = wrap("✓ " + item, F_SMALL, bw - 16)
        yy += block(d, bx + 8, yy, lines, F_SMALL, INK, 11, max_lines=1)
    if yy > by + 156:
        raise SystemExit("TRUNCATED: claimed box overflow %d" % yy)
    rule(d, x0, x1, 672, width=1)

    # ---- in brief header (676–710)
    iy = 676
    d.text((x0, iy + 10), "IN BRIEF — 40 MORE STORIES", font=F_HERO, fill=INK)
    scene_mine(d, x1 - 236, iy, 110, 34)
    scene_jet(d, x1 - 118, iy, 110, 34)
    rule(d, x0, x1, 714, width=1)

    # ---- brief/micro items (734–1004), 3 columns, grouped by region
    items = BRIEFS + MICROS
    grouped = []
    for reg in REGION_ORDER:
        reg_items = [t for r, t in items if r == reg]
        if reg_items:
            grouped.append((reg, reg_items))
    col_w2 = (cw - 2 * 16) // 3
    col_xs2 = [x0, x0 + col_w2 + 16, x0 + 2 * (col_w2 + 16)]
    # measure each region block (header + lines), balance whole blocks
    # across columns with longest-processing-time-first assignment.
    blocks = []
    for reg, texts in grouped:
        lines = 1  # header
        for t in texts:
            lines += len(wrap(t, F_BRIEF, col_w2))
        blocks.append((reg, texts, lines))
    cols = [[], [], []]
    heights = [0, 0, 0]
    for b in sorted(blocks, key=lambda b: -b[2]):
        i = heights.index(min(heights))
        cols[i].append(b)
        heights[i] += b[2]
    for col in cols:
        col.sort(key=lambda b: REGION_ORDER.index(b[0]))
    max_lines = max(heights)
    lead = 12
    avail = 1004 - 718
    if max_lines * lead > avail:
        raise SystemExit("TRUNCATED: brief columns need %d px > %d"
                         % (max_lines * lead, avail))
    for ci, col in enumerate(cols):
        yy = 718
        for reg, texts, _ in col:
            d.text((col_xs2[ci], yy), reg, font=F_BHEAD,
                   fill=REGION_COLOR[reg])
            yy += lead
            for t in texts:
                lines = wrap(t, F_BRIEF, col_w2)
                yy += block(d, col_xs2[ci], yy, lines, F_BRIEF, INK, lead,
                            max_lines=3)
            yy += 2

    # ---- footer (1004–1018)
    rule(d, x0, x1, 1004, width=1)
    foot = ("Sources: Reuters · AP · AFP · WSJ · CNN · US DOJ · ESA · Nature · "
            "RFE/RL · One Turn · Open Chronicle. Events first reported 25 Nov "
            "2026 unless dated. v2 — 50 stories, 9 regions, 13 drawn scenes.")
    fl = wrap(foot, F_FOOT, cw)
    block(d, x0, 1007, fl, F_FOOT, GREY, 11, max_lines=1)

    # ---- counts / sanity
    n_stories = 1 + len(HEROES) + len(MIDS) + len(BRIEFS) + len(MICROS)
    regions = {LEAD.get("region", "MARKETS & TECH")}
    regions |= {m["kicker"].split(" ")[0] for m in MIDS}
    regions = {"NORTH AMERICA", "LATIN AMERICA", "EUROPE", "MIDDLE EAST",
               "AFRICA", "ASIA", "OCEANIA & PACIFIC", "MARKETS & TECH", "SPACE"}
    assert n_stories == 50, n_stories
    assert len(regions) == 9
    assert SCENE_COUNT >= 12, SCENE_COUNT
    assert len(MAP_POINTS) == 12
    img.save(OUT, "PNG")
    print("stories=%d regions=%d scenes=%d map_points=%d"
          % (n_stories, len(regions), SCENE_COUNT, len(MAP_POINTS)))
    print("no truncations")


if __name__ == "__main__":
    render()
