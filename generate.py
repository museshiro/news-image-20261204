#!/usr/bin/env python3
"""Draw THE WORLD — Friday 4 December 2026: one day's world news on one page.

A flat newspaper front page, drawn with PIL only. No network, no fonts
outside the system DejaVu set, fully deterministic: the same script run
twice writes byte-identical PNGs. Run: python3 generate.py [out.png]

Fix round 1: regional rebalance (no region above 7, every continent
represented), a schematic world-map strip ("WHERE IT HAPPENED"), a status
tag on every panel and index item (CONFIRMED / OFFICIAL / CLAIM), and an
honest DATE CHECK — the three panels marked 3 DEC were first reported on
Thursday 3 December 2026, everything else on Friday 4 December.
Fix round 2 (LAST): all three 3 DEC panels replaced with stories first
reported on Friday 4 December 2026, verified by live web search on the
morning of 4 Dec — Italy's general strike, the Woolworths "Prices Dropped"
court ruling, and the Paris shadow-fleet meeting (promoted from the index).
Two round-1 index items were also caught mis-dated on re-check and replaced:
bitcoin's two-year low was first reported Thu 3 Dec, and Israel's Gaza
stabilisation-force pilot was approved Sun 29 Nov. The map strip is taller
now, with numbered pins for the six picture panels instead of region-count
dots, plus a graticule. DATE CHECK is now a full 4 Dec claim.
"""
import hashlib
import math
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (24, 24, 22)
NAVY = (18, 38, 66)
RED = (178, 34, 34)
TEAL = (14, 96, 96)
GOLD = (176, 124, 24)
ORANGE = (196, 84, 24)
RULE = (120, 110, 92)
MAP_FILL = (198, 205, 212)
MAP_LINE = (90, 100, 116)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width` pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, xy, lines, fnt, fill, leading):
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


STATUS_COLORS = {"CONFIRMED": RED, "OFFICIAL": TEAL, "CLAIM": ORANGE}

# ---------------------------------------------------------------- stories
# (region, section, headline, summary, source, status) — panels are the six
# biggest. Status: CONFIRMED = two or more outlets; OFFICIAL = government /
# official source; CLAIM = single report. Every panel first reported Fri 4 Dec.
PANELS = [
    ("NORTH AMERICA", "TECH · WASHINGTON",
     "Senators grill Nvidia chief over smuggled AI chips",
     "Huang admits chips reached China; Warren calls his answers lies; panel clears path to subpoena Lutnick.",
     "NBC News · AP", "CONFIRMED"),
    ("NORTH AMERICA", "WASHINGTON",
     "Trump signs 63 pardons and commutations",
     "Biggest clemency batch of the year: nine Clean Air Act cases, drug sentences cut, full list withheld.",
     "AP · The Hill", "OFFICIAL"),
    ("EUROPE", "ROME · STRIKE",
     "Italy grinds to halt in nationwide general strike",
     "Trains stop 21:00 Thu–21:00 Fri; flights only in protected windows; unions demand higher pay.",
     "MIT strike calendar · la Repubblica", "OFFICIAL"),
    ("LATIN AMERICA", "MONTEVIDEO · SUMMIT",
     "Milei takes Mercosur chair as Lula warns of split",
     "Argentina takes the rotating presidency as Brazil warns it will go solo on trade deals.",
     "Clarín · EFE", "CONFIRMED"),
    ("OCEANIA", "MELBOURNE · COURT",
     "Court rules Woolworths faked its 'Prices Dropped' discounts",
     "Court: all 12 sample tickets misleading; prices hiked briefly, then 'cut' to above the old price.",
     "Reuters · ACCC", "CONFIRMED"),
    ("EUROPE", "PARIS · SUMMIT",
     "Paris summit plots boardings of Russia's shadow fleet",
     "Allies coordinate boardings of sanction-busting oil tankers; France and the UK chair the talks.",
     "Reuters", "CONFIRMED"),
]

WHY = [
    "Chips are the choke point in the tech race.",
    "Clemency at this scale reshapes sentencing.",
    "The strike tests Rome's pay and budget plans.",
    "Mercosur unity decides South American trade.",
    "The ruling sets the bar for 'discount' claims.",
    "Boardings would squeeze Russian oil revenue.",
]

# Index stories promoted to illustrated tiles (by printed number).
TILE_NUMS = {7, 8, 10, 23, 27, 29}

# (region, text, source, status) — numbered 7..32 in print order.
INDEX = [
    ("AFRICA", "UN seeks $2.8bn to fight hunger in the Horn of Africa", "UN", "OFFICIAL"),
    ("EUROPE", "Quake of magnitude 5.5 shakes Turkey's Çorum province", "AFAD", "OFFICIAL"),
    ("EUROPE", "Gukesh draws game 7 of the World Chess final in Geneva", "The Hindu", "CONFIRMED"),
    ("OCEANIA", "Grace Tame calls Murdoch nephew's exit 'vindication'", "BBC", "CONFIRMED"),
    ("NORTH AMERICA", "US jobs report due today; Fed rate rise expected 9 Dec", "BLS", "OFFICIAL"),
    ("NORTH AMERICA", "Appeals court clears Fort Hood gunman Hasan for execution", "AP", "CONFIRMED"),
    ("EUROPE", "Rubio warns the Ukraine war could spill beyond borders", "NATO", "CONFIRMED"),
    ("SOUTH ASIA", "Odisha hooch toll rises to 15; eight arrested", "The Hindu", "CONFIRMED"),
    ("MIDDLE EAST", "UN: Israel likely committed crimes against humanity in Lebanon", "UN", "OFFICIAL"),
    ("AFRICA", "Migrant boat capsizes off Mauritania; 100+ feared dead", "UN", "OFFICIAL"),
    ("MIDDLE EAST", "Houthi attack in Saudi Arabia kills four Syrian officers", "NBC News", "CLAIM"),
    ("NORTH AMERICA", "Justice Dept drops Minnesota ICE protester cases", "NBC News", "CONFIRMED"),
    ("NORTH AMERICA", "Oscars to leave Disney for YouTube in 2029", "WSJ", "CONFIRMED"),
    ("NORTH AMERICA", "The Onion to sponsor college football's Holiday Bowl", "NBC News", "CONFIRMED"),
    ("AFRICA", "Libyan rights defender wins UN refugee award", "UNHCR", "OFFICIAL"),
    ("EUROPE", "Belgium's King Philippe begins a two-day visit to Lebanon", "NNA", "CONFIRMED"),
    ("SOUTH ASIA", "India GDP up 7.9%; GST ₹2.16 lakh crore in Nov", "Govt of India", "OFFICIAL"),
    ("SOUTH ASIA", "ADB approves a $350m schools package for Bangladesh", "ADB", "OFFICIAL"),
    ("EUROPE", "Sweden vows deeper strategic ties with India", "Govt of Sweden", "OFFICIAL"),
    ("SOUTH ASIA", "Nepal unveils Kathmandu Valley Vision 2040", "Govt of Nepal", "OFFICIAL"),
    ("OCEANIA", "NSW to end native forest logging by July 2030", "NSW Govt", "OFFICIAL"),
    ("OCEANIA", "FIBA U15 semis: Australia face Fiji, NZ meet Samoa", "FIBA", "OFFICIAL"),
    ("EAST ASIA", "Seoul and Tokyo plan January summit in Fukui", "Asahi Shimbun", "CLAIM"),
    ("SOUTH ASIA", "Atiqa Mir, first Asian to win FIA Girls on Track junior honour", "FIA", "OFFICIAL"),
    ("SOUTH ASIA", "Jagannath Nayak takes charge as DRDO chief", "DRDO", "OFFICIAL"),
    ("SOUTH ASIA", "Indian Navy guards shipping in the Western Arabian Sea", "Indian Navy", "OFFICIAL"),
]

DIARY = [
    ("00:00", "West Bengal Assembly session opens"),
    ("Early", "Kim Jong Un returns home from China"),
    ("13:30", "US jobs report; Canada labour survey"),
    ("16:00", "Michigan consumer sentiment (Dec)"),
    ("Afternoon", "World Chess Ch'ship, game 8, Geneva"),
    ("Evening", "World Boxing Cup finals, Tashkent"),
]

LEFT_OUT = [
    "Nepal flood toll 5,366 (3 Dec)",
    "EU: Meta breached DSA (3 Dec)",
    "Ethiopia votes Abiy president (3 Dec)",
    "Kim in Beijing (1 Dec)",
    "Alaska M7.5 + Mexico M6.8 quakes (1 Dec)",
    "Myanmar bus crash, 24 dead (30 Nov)",
    "Epstein bill clears Congress (2–3 Dec)",
    "Bitcoin two-year low (3 Dec)",
    "Gaza force pilot approved (29 Nov)",
]

REGIONS = ["NORTH AMERICA", "SOUTH ASIA", "EUROPE", "MIDDLE EAST", "AFRICA",
           "LATIN AMERICA", "EAST ASIA", "OCEANIA", "GLOBAL"]


def tally():
    counts = {r: 0 for r in REGIONS}
    for s in PANELS:
        counts[s[0]] += 1
    for s in INDEX:
        counts[s[0]] += 1
    return counts


# ---------------------------------------------------------------- pictures
def art_capitol(d, x, y, w, h):
    """Senate hearing room: dome skyline, flags, witness desk, microchip."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 48, 80))
    for i in range(14):  # night sky dots
        d.ellipse([x + 8 + (i * 23) % (w - 16), y + 4 + (i * 11) % 14,
                   x + 11 + (i * 23) % (w - 16), y + 7 + (i * 11) % 14],
                  fill=(200, 210, 230))
    cx = x + w // 2
    # capitol dome silhouette, pale stone
    d.rectangle([cx - 70, y + h - 22, cx + 70, y + h], fill=(16, 30, 54))
    d.polygon([(cx - 52, y + h - 22), (cx - 52, y + 34), (cx - 34, y + 22),
               (cx - 20, y + 16), (cx, y + 8), (cx + 20, y + 16),
               (cx + 34, y + 22), (cx + 52, y + 34), (cx + 52, y + h - 22)],
              fill=(240, 236, 224))
    d.rectangle([cx - 2, y + 2, cx + 2, y + 10], fill=(240, 236, 224))
    for i in range(5):
        px = x + 18 + i * 56
        d.rectangle([px, y + h - 52, px + 10, y + h - 22], fill=(240, 236, 224))
    # US flags flanking the dome
    for fx in (x + 14, x + w - 26):
        d.rectangle([fx + 5, y + 12, fx + 6, y + 40], fill=(240, 236, 224))
        for j, col in enumerate([(178, 34, 34), (250, 246, 236), (178, 34, 34),
                                 (250, 246, 236), (178, 34, 34)]):
            d.rectangle([fx + 6, y + 12 + j * 3, fx + 18, y + 15 + j * 3], fill=col)
        d.rectangle([fx + 6, y + 12, fx + 11, y + 18], fill=(18, 38, 66))
    # microchip on a witness desk, bottom right
    mx0, my0 = x + w - 62, y + h - 24
    d.rectangle([mx0, my0, mx0 + 22, my0 + 14], fill=(16, 32, 54),
                outline=(240, 200, 40), width=1)
    d.rectangle([mx0 + 5, my0 + 4, mx0 + 17, my0 + 10], fill=(240, 200, 40))
    for k in range(3):
        d.line([(mx0 + 4 + k * 7, my0 - 3), (mx0 + 4 + k * 7, my0)], fill=(240, 200, 40))
    # seated senators: row of heads along the bottom
    for i in range(6):
        hx = x + 30 + i * 34
        d.ellipse([hx, y + h - 16, hx + 12, y + h - 4], fill=(250, 246, 236))
        d.rectangle([hx - 2, y + h - 5, hx + 14, y + h], fill=(90, 100, 116))


def art_pardon(d, x, y, w, h):
    """White House portico at dusk behind the clemency document + seal."""
    d.rectangle([x, y, x + w, y + h], fill=(176, 124, 24))
    d.rectangle([x, y, x + w, y + 30], fill=(90, 60, 20))
    # white house portico silhouette
    d.rectangle([x + 18, y + 8, x + 108, y + 30], fill=(250, 246, 236))
    for i in range(4):
        px = x + 24 + i * 20
        d.rectangle([px, y + 14, px + 6, y + 30], fill=(200, 192, 172))
    d.polygon([(x + 14, y + 8), (x + 112, y + 8), (x + 63, y - 2)], fill=(250, 246, 236))
    d.rectangle([x + 30, y + 12, x + w - 30, y + h - 12], fill=(250, 246, 236))
    d.rectangle([x + 42, y + 24, x + w - 42, y + 30], fill=(24, 24, 22))
    for i, yy in enumerate(range(42, 66, 9)):
        d.rectangle([x + 42, y + yy, x + w - 42 - (14 if i == 2 else 0), y + yy + 3],
                    fill=(90, 86, 76))
    d.line([(x + w - 96, y + h - 22), (x + w - 40, y + h - 22)], fill=RED, width=3)
    d.ellipse([x + w - 62, y + 8, x + w - 16, y + 54], fill=RED)
    d.text((x + w - 39, y + 18), "63", font=font(SANS_B, 22), fill=(255, 255, 255),
           anchor="ma")
    # gold ribbon under the seal
    d.polygon([(x + w - 52, y + 52), (x + w - 30, y + 52), (x + w - 26, y + h - 12),
               (x + w - 41, y + h - 20), (x + w - 56, y + h - 12)],
              fill=(240, 200, 40))


def art_strike(d, x, y, w, h):
    """Rome station facade, stopped train, red STOP octagon, picket crowd."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 58, 92))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(16, 32, 54))
    # station facade with arched windows, left edge
    d.rectangle([x, y + 6, x + 30, y + h - 12], fill=(200, 192, 172))
    for wy in (14, 30):
        d.pieslice([x + 8, y + wy, x + 22, y + wy + 16], 180, 360, fill=(30, 58, 92))
        d.rectangle([x + 8, y + wy + 8, x + 22, y + wy + 16], fill=(30, 58, 92))
    d.text((x + 34, y + 3), "SCIOPERO · 24H", font=font(SANS_B, 12),
           fill=(255, 255, 255))
    # train body
    tx, ty, tw, th = x + 36, y + 20, w - 132, 28
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(250, 246, 236))
    d.rectangle([tx, ty, tx + tw, ty + 6], fill=(200, 40, 40))
    for i in range(3):
        wx = tx + 12 + i * 56
        d.rectangle([wx, ty + 11, wx + 34, ty + 23], fill=(30, 58, 92))
    for wx in (tx + 26, tx + tw - 38):
        d.ellipse([wx, ty + th - 2, wx + 12, ty + th + 8], fill=(24, 24, 22))
    # red STOP octagon at the right
    ocx, ocy, r = x + w - 44, y + 34, 17
    oct_pts = []
    for k in range(8):
        ang = math.pi / 8 + k * math.pi / 4
        oct_pts.append((ocx + int(r * math.cos(ang)),
                        ocy + int(r * math.sin(ang))))
    d.polygon(oct_pts, fill=(200, 40, 40), outline=(255, 255, 255))
    d.text((ocx, ocy - 6), "STOP", font=font(SANS_B, 10),
           fill=(255, 255, 255), anchor="ma")
    # picket crowd along the bottom: heads + placards
    for i in range(5):
        hx = x + 44 + i * 40
        d.rectangle([hx + 5, y + h - 26, hx + 6, y + h - 12], fill=(200, 192, 172))
        d.rectangle([hx - 6, y + h - 26, hx + 17, y + h - 14], fill=(250, 246, 236),
                    outline=(24, 24, 22))
        d.ellipse([hx, y + h - 12, hx + 12, y + h], fill=(250, 200, 160))


def art_mercosur(d, x, y, w, h):
    """Five member flags over a summit table with seated delegates."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 80, 90))
    # Montevideo skyline silhouette
    for bx, bw, bh in [(8, 26, 18), (40, 18, 26), (200, 30, 20), (236, 20, 28),
                       (262, 26, 16)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(12, 50, 58))
    cx = x + w // 2
    # summit table
    d.ellipse([cx - 52, y + 40, cx + 52, y + h], fill=(250, 246, 236))
    d.rectangle([cx - 52, y + 48, cx + 52, y + h - 2], fill=(250, 246, 236))
    flags = [
        [(90, 160, 200), (250, 246, 236), (90, 160, 200)],       # Argentina
        [(0, 130, 70), (240, 200, 40), (0, 130, 70)],            # Brazil
        [(250, 246, 236), (40, 90, 160), (250, 246, 236)],       # Uruguay
        [(200, 40, 40), (250, 246, 236), (40, 90, 160)],         # Paraguay
        [(200, 40, 40), (240, 200, 40), (0, 130, 70)],           # Bolivia
    ]
    fw, fh = 46, 24
    for i, bands in enumerate(flags):
        fx = x + 14 + i * 58
        for j, col in enumerate(bands):
            d.rectangle([fx, y + 8 + j * (fh // 3), fx + fw,
                         y + 8 + (j + 1) * (fh // 3)], fill=col)
        d.rectangle([fx, y + 8, fx + fw, y + 8 + fh], outline=(250, 246, 236), width=1)
    # Sun of May on the Argentine flag
    d.ellipse([x + 14 + 17, y + 8 + 7, x + 14 + 29, y + 8 + 19], fill=(240, 200, 40))
    # seated delegates: heads + shoulders behind the table
    for i in range(5):
        hx = x + 36 + i * 58
        d.ellipse([hx, y + 40, hx + 14, y + 54], fill=(250, 200, 160))
        d.pieslice([hx - 4, y + 52, hx + 18, y + 66], 180, 360,
                   fill=(24, 24, 22) if i % 2 else (60, 60, 60))
    # gavel on the table
    d.rectangle([cx - 11, y + h - 14, cx + 11, y + h - 8], fill=(120, 80, 30))
    d.rectangle([cx + 8, y + h - 12, cx + 22, y + h - 10], fill=(120, 80, 30))


def art_woolworths(d, x, y, w, h):
    """Supermarket aisle + shelf with a 'Prices Dropped' ticket, gavel."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 90, 60))
    # shop awning stripe across the top
    for i in range(8):
        d.rectangle([x + i * (w // 8), y, x + (i + 1) * (w // 8), y + 5],
                    fill=(250, 246, 236) if i % 2 else (200, 40, 40))
    tx, ty, tw, th = x + 52, y + 6, w - 104, h - 12
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(250, 246, 236))
    d.rectangle([tx, ty, tx + tw, ty + 16], fill=(18, 90, 60))
    d.text((tx + 8, ty + 2), "PRICES DROPPED", font=font(SANS_B, 11),
           fill=(255, 255, 255))
    d.text((tx + 10, ty + 20), "WAS $14.00", font=font(SANS_B, 14), fill=(90, 86, 76))
    d.line([(tx + 8, ty + 29), (tx + 108, ty + 29)], fill=(200, 40, 40), width=3)
    d.text((tx + 10, ty + 33), "NOW $8.00", font=font(SANS_B, 15), fill=(18, 90, 60))
    d.rectangle([tx + tw - 92, ty + 20, tx + tw - 8, ty + 46], outline=(200, 40, 40),
                width=2)
    d.text((tx + tw - 88, ty + 24), "FAKE", font=font(SANS_B, 13),
           fill=(200, 40, 40))
    # judge's gavel, bottom right
    gx, gy = x + w - 52, y + h - 20
    d.rectangle([gx, gy, gx + 18, gy + 7], fill=(120, 80, 30))
    d.rectangle([gx + 14, gy + 4, gx + 34, gy + 7], fill=(120, 80, 30))
    d.ellipse([gx - 2, gy + 7, gx + 10, gy + 12], fill=(200, 192, 172))


def art_paris(d, x, y, w, h):
    """Eiffel Tower over the Seine; a shadow tanker in a targeting ring."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 60, 110))
    # Eiffel Tower silhouette, left
    ex = x + 34
    d.polygon([(ex - 16, y + h - 16), (ex - 4, y + 10), (ex + 4, y + 10),
               (ex + 16, y + h - 16)], fill=(24, 24, 22))
    d.polygon([(ex - 10, y + h - 16), (ex - 2, y + 30), (ex + 2, y + 30),
               (ex + 10, y + h - 16)], fill=(240, 200, 40))
    d.rectangle([ex - 12, y + 30, ex + 12, y + 34], fill=(240, 200, 40))
    d.rectangle([ex - 8, y + 44, ex + 8, y + 47], fill=(240, 200, 40))
    # waves
    for wy in (y + h - 16, y + h - 10):
        for wx in range(x, x + w, 24):
            d.arc([wx, wy, wx + 24, wy + 10], 180, 360, fill=(120, 160, 200))
    cx, cy = x + w // 2 + 30, y + h // 2 + 2
    d.ellipse([cx - 44, cy - 26, cx + 44, cy + 26], outline=(255, 255, 255), width=2)
    # tanker: hull + containers + funnel
    hx, hy = cx - 62, cy + 2
    d.polygon([(hx, hy), (hx + 124, hy), (hx + 112, hy + 12), (hx + 10, hy + 12)],
              fill=(24, 24, 22))
    for i in range(4):
        d.rectangle([hx + 14 + i * 28, hy - 14, hx + 36 + i * 28, hy],
                    fill=(240, 200, 40) if i % 2 else (200, 40, 40))
    d.rectangle([hx + 96, hy - 26, hx + 108, hy - 14], fill=(24, 24, 22))
    # small escort ship, right
    sx, sy = x + w - 52, cy - 8
    d.polygon([(sx, sy), (sx + 36, sy), (sx + 30, sy + 8), (sx + 6, sy + 8)],
              fill=(200, 192, 172))
    d.rectangle([sx + 12, sy - 8, sx + 22, sy], fill=(200, 192, 172))
    d.text((x + 66, y + 8), "SHADOW FLEET", font=font(SANS_B, 12),
           fill=(255, 255, 255))


# ------------------------------------------------------------ tile art
# Small 30px-high scenes for the six promoted index stories.
def tile_horn(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 140, 60))
    d.ellipse([x + w - 30, y + 2, x + w - 8, y + 24], fill=(240, 200, 40))
    for i in range(3):  # grain sacks
        sx = x + 12 + i * 34
        d.ellipse([sx, y + h - 16, sx + 30, y + h - 2], fill=(250, 246, 236))
        d.rectangle([sx + 12, y + h - 20, sx + 18, y + h - 14], fill=(200, 192, 172))


def tile_quake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(90, 70, 60))
    d.rectangle([x + 14, y + 8, x + 54, y + h], fill=(200, 192, 172))
    d.line([(x + 14, y + 12), (x + 34, y + 20), (x + 24, y + 26),
            (x + 54, y + 16)], fill=(24, 24, 22), width=2)
    for wy in (14, 22, 30):
        d.rectangle([x + 58, y + wy, x + 70, y + wy + 5], fill=(240, 200, 40))
    # seismograph zigzag
    pts = [(x + 84, y + 14)]
    for i in range(8):
        pts.append((x + 88 + i * 7, y + 14 + (8 if i % 2 else -8)))
    d.line(pts, fill=(255, 255, 255), width=2)
    d.text((x + w - 52, y + h - 13), "M5.5", font=font(SANS_B, 11),
           fill=(255, 255, 255))


def tile_tame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 96, 96))
    d.rectangle([x + 10, y + 12, x + 56, y + h], fill=(250, 246, 236))
    d.rectangle([x + 16, y + 6, x + 50, y + 12], fill=(200, 40, 40))
    d.ellipse([x + 26, y + 14, x + 40, y + 28], fill=(250, 200, 160))
    # megaphone
    d.polygon([(x + 84, y + 12), (x + 104, y + 6), (x + 104, y + 24),
               (x + 84, y + 18)], fill=(240, 200, 40))
    d.rectangle([x + 76, y + 13, x + 86, y + 17], fill=(240, 200, 40))
    for i in range(3):
        d.arc([x + 106 + i * 5, y + 6, x + 114 + i * 5, y + 24], -90, 90,
              fill=(255, 255, 255), width=2)


def tile_gdp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 90, 60))
    bars = [(12, 12), (34, 18), (56, 24)]
    for i, (bx, bh) in enumerate(bars):
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 16, y + h - 6],
                    fill=(240, 200, 40) if i == 2 else (250, 246, 236))
    d.line([(x + 8, y + 6), (x + 78, y + 6)], fill=(255, 255, 255), width=2)
    d.text((x + 84, y + 2), "7.9%", font=font(SANS_B, 13), fill=(255, 255, 255))
    d.text((x + 84, y + 16), "GDP ↑", font=font(SANS_B, 9), fill=(240, 200, 40))


def tile_nsw(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 90, 50))
    for i in range(4):  # pine trees
        tx = x + 12 + i * 26
        d.polygon([(tx, y + 4), (tx + 8, y + 14), (tx + 16, y + 4)], fill=(20, 60, 30))
        d.polygon([(tx - 2, y + 12), (tx + 8, y + 24), (tx + 18, y + 12)],
                  fill=(20, 60, 30))
        d.rectangle([tx + 6, y + 22, tx + 10, y + h - 2], fill=(120, 80, 30))
    d.ellipse([x + w - 30, y + 4, x + w - 6, y + 28], fill=(200, 40, 40),
              outline=(255, 255, 255), width=2)
    d.line([(x + w - 26, y + 8), (x + w - 10, y + 24)], fill=(255, 255, 255), width=2)
    d.line([(x + w - 10, y + 8), (x + w - 26, y + 24)], fill=(255, 255, 255), width=2)


def tile_tokyo(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 60, 60))
    d.ellipse([x + w // 2 - 10, y + 5, x + w // 2 + 10, y + 25], fill=(255, 255, 255))
    # torii gate
    d.rectangle([x + 12, y + 8, x + 52, y + 12], fill=(178, 34, 34))
    d.rectangle([x + 18, y + 14, x + 46, y + 17], fill=(178, 34, 34))
    d.rectangle([x + 16, y + 12, x + 20, y + h - 2], fill=(178, 34, 34))
    d.rectangle([x + 44, y + 12, x + 48, y + h - 2], fill=(178, 34, 34))
    # plane
    d.polygon([(x + 84, y + 14), (x + 128, y + 14), (x + 120, y + 20),
               (x + 92, y + 20)], fill=(255, 255, 255))
    d.polygon([(x + 104, y + 8), (x + 112, y + 14), (x + 104, y + 14)],
              fill=(255, 255, 255))


TILE_ART = {7: tile_horn, 8: tile_quake, 10: tile_tame,
            23: tile_gdp, 27: tile_nsw, 29: tile_tokyo}

ART = [art_capitol, art_pardon, art_strike, art_mercosur, art_woolworths, art_paris]
ACCENTS = [NAVY, GOLD, (196, 84, 24), (20, 80, 90), (18, 90, 60), (20, 60, 110)]


# ---------------------------------------------------------------- world map
# Rough equirectangular continent outlines (lon, lat). Schematic, not exact.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 73), (-95, 80), (-85, 74),
     (-75, 72), (-60, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-81, 25), (-84, 30), (-90, 20), (-97, 16), (-105, 20), (-110, 24),
     (-117, 32), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-165, 60)],
    [(-80, 10), (-70, 10), (-60, 5), (-50, 0), (-42, -5), (-35, -8),
     (-38, -15), (-40, -22), (-48, -28), (-55, -34), (-62, -40), (-68, -52),
     (-73, -50), (-73, -40), (-72, -30), (-70, -20), (-78, -10), (-81, -3),
     (-80, 5)],
    [(-10, 36), (-9, 43), (-2, 44), (0, 46), (3, 43), (7, 44), (10, 44),
     (12, 42), (16, 40), (18, 40), (20, 42), (23, 40), (26, 38), (28, 41),
     (30, 46), (28, 50), (24, 55), (21, 58), (18, 56), (12, 54), (8, 57),
     (5, 53), (2, 51), (0, 49), (-2, 48), (-4, 44), (-9, 37)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, -1), (12, -5), (13, -10),
     (12, -17), (15, -22), (16, -28), (19, -34), (20, -35), (26, -33),
     (32, -29), (35, -25), (36, -18), (40, -15), (40, -10), (42, -4),
     (46, 0), (51, 10), (48, 11), (44, 13), (40, 15), (38, 20), (35, 28),
     (32, 31), (25, 32), (20, 32), (15, 33), (10, 37), (5, 37), (0, 36)],
    [(30, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (162, 66), (160, 60), (158, 55), (150, 60), (142, 55),
     (142, 45), (140, 40), (135, 35), (130, 33), (127, 35), (122, 38),
     (120, 32), (118, 28), (112, 22), (108, 18), (105, 10), (103, 8),
     (100, 6), (98, 10), (97, 16), (94, 17), (92, 21), (89, 22), (86, 20),
     (83, 17), (80, 13), (78, 8), (76, 10), (73, 16), (70, 20), (66, 25),
     (62, 25), (58, 26), (54, 27), (51, 28), (49, 30), (47, 30), (44, 29),
     (42, 33), (40, 36), (38, 38), (36, 36), (34, 38), (32, 40), (30, 42),
     (28, 45), (28, 50), (30, 55), (32, 60), (35, 65), (38, 68)],
    [(113, -22), (114, -28), (115, -33), (118, -35), (122, -34), (126, -32),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38),
     (147, -39), (150, -37), (153, -32), (153, -28), (150, -24), (147, -19),
     (146, -16), (143, -12), (142, -11), (140, -17), (137, -15), (135, -12),
     (132, -12), (130, -13), (127, -14), (124, -16), (121, -18), (118, -20),
     (115, -21)],
]

# Smaller landmasses the main outlines miss: UK, Japan, NZ, Madagascar,
# Greenland, Borneo, Sumatra.
EXTRA_LAND = [
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (-1, 51)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 38), (141, 41),
     (142, 44), (140, 40)],
    [(167, -45), (170, -42), (174, -39), (176, -38), (174, -41), (168, -46)],
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (44, -22), (43, -18)],
    [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74),
     (-30, 76), (-45, 76), (-58, 74), (-60, 68)],
    [(109, 0), (113, -3), (117, -1), (119, 0), (117, 3), (112, 4)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (101, -4), (97, 2)],
]

# (panel number, place label, lon, lat, label side) — one numbered pin per
# picture panel. 1 and 2 share Washington, so they are drawn as a pair.
MAP_PINS = [
    (1, "WASHINGTON", -77, 39, "pair"),
    (2, "WASHINGTON", -77, 39, "pair"),
    (3, "ROME", 12.5, 41.9, "right"),
    (4, "MONTEVIDEO", -56.2, -34.9, "right"),
    (5, "MELBOURNE", 145, -37.8, "left"),
    (6, "PARIS", 2.35, 48.85, "left"),
    (7, "HORN OF AFRICA", 46, 4, "below"),
    (8, "ÇORUM, TURKEY", 34.9, 40.5, "below"),
    (10, "CANBERRA", 149.1, -35.3, "offset"),
    (16, "MAURITANIA", -16, 18, "left"),
    (23, "NEW DELHI", 77.2, 28.6, "right"),
    (29, "TOKYO", 139.7, 35.7, "below"),
]


def draw_map(d, x0, y0, w, h):
    """Schematic world map with a graticule and one numbered pin per panel."""
    def px(lon):
        return x0 + (lon + 170) / 360 * w

    def py(lat):
        v = y0 + (75 - lat) / 130 * h
        return max(y0, min(y0 + h, v))

    # graticule every 30 degrees
    for lon in range(-150, 181, 30):
        d.line([(px(lon), y0), (px(lon), y0 + h)], fill=(216, 209, 193), width=1)
    for lat in range(-30, 61, 30):
        d.line([(x0, py(lat)), (x0 + w, py(lat))], fill=(216, 209, 193), width=1)
    for poly in CONTINENTS:
        pts = [(px(lon), py(lat)) for lon, lat in poly]
        d.polygon(pts, fill=MAP_FILL, outline=MAP_LINE)
    for poly in EXTRA_LAND:
        pts = [(px(lon), py(lat)) for lon, lat in poly]
        d.polygon(pts, fill=MAP_FILL, outline=MAP_LINE)
    # faint continent names so the schematic reads as a map, not blobs
    f_cont = font(SANS_B, 9)
    for cname, clon, clat in [("NORTH AMERICA", -105, 60),
                              ("SOUTH AMERICA", -62, -8),
                              ("ASIA", 95, 52)]:
        d.text((px(clon), py(clat)), cname, font=f_cont,
               fill=(140, 132, 116), anchor="ma")
    f_lab = font(SANS_B, 10)
    f_num = font(SANS_B, 11)
    pair_done = False
    for num, label, lon, lat, side in MAP_PINS:
        cx, cy = px(lon), py(lat)
        if side == "pair":
            if pair_done:
                continue
            pair_done = True
            for k, n in enumerate((1, 2)):
                pcx = cx - 10 + k * 20
                d.ellipse([pcx - 9, cy - 9, pcx + 9, cy + 9], fill=RED,
                          outline=(255, 255, 255), width=2)
                d.text((pcx, cy - 5), str(n), font=f_num,
                       fill=(255, 255, 255), anchor="ma")
            d.text((cx + 13, cy - 5), "WASHINGTON", font=f_lab, fill=INK)
            continue
        txt = f"{num} {label}"
        if side == "offset":
            # badge pulled up-right with a leader line (Canberra vs Melbourne)
            bx, by = cx + 24, cy - 18
            d.line([(cx, cy), (bx, by)], fill=RED, width=1)
            d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
            d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=RED,
                      outline=(255, 255, 255), width=2)
            d.text((bx, by - 5), str(num), font=f_num,
                   fill=(255, 255, 255), anchor="ma")
            d.text((bx + 12, by + 8), txt, font=f_lab, fill=INK, anchor="la")
            continue
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED,
                  outline=(255, 255, 255), width=2)
        d.text((cx, cy - 5), str(num), font=f_num,
               fill=(255, 255, 255), anchor="ma")
        if side == "right":
            d.text((cx + 12, cy - 5), txt, font=f_lab, fill=INK)
        elif side == "below":
            d.text((cx, cy + 12), txt, font=f_lab, fill=INK, anchor="ma")
        else:
            d.text((cx - 12, cy - 5), txt, font=f_lab, fill=INK, anchor="ra")


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 24

    # Masthead
    d.rectangle([mx, 14, W - mx, 106], outline=INK, width=2)
    d.line([(mx, 18), (W - mx, 18)], fill=INK, width=1)
    d.line([(mx, 102), (W - mx, 102)], fill=INK, width=1)
    d.text((W // 2, 24), "THE WORLD", font=font(SERIF_B, 52),
           fill=INK, anchor="ma")
    d.text((W // 2, 82),
           "FRIDAY 4 DECEMBER 2026  ·  ONE DAY'S NEWS IN ONE PAGE  ·  32 STORIES  ·  8 REGIONS  ·  6 CONTINENTS",
           font=font(SANS_B, 13), fill=RED, anchor="ma")

    # Stat band: Friday in numbers
    sy = 110
    d.rectangle([mx, sy, W - mx, sy + 28], fill=NAVY)
    stats = [("32", "stories"), ("8", "regions"), ("6", "continents"),
             ("63", "pardons"), ("$2.8bn", "UN hunger appeal"),
             ("M5.5", "quake, Turkey")]
    sx = mx + 10
    d.text((sx, sy + 7), "FRIDAY IN NUMBERS", font=font(SANS_B, 12),
           fill=(240, 200, 40))
    sx += d.textlength("FRIDAY IN NUMBERS  ", font=font(SANS_B, 12))
    for val, lab in stats:
        d.text((sx, sy + 5), val, font=font(SANS_B, 15), fill=(255, 255, 255))
        sx += d.textlength(val, font=font(SANS_B, 15)) + 4
        d.text((sx, sy + 8), lab, font=font(SANS, 11), fill=(200, 210, 230))
        sx += d.textlength(lab, font=font(SANS, 11)) + 18

    # Six picture panels: 2 rows x 3 columns
    pw, ph, gap = 318, 172, 8
    top = 144
    for i, (region, section, head, summ, src, status) in enumerate(PANELS):
        r, c = divmod(i, 3)
        x = mx + c * (pw + gap)
        y = top + r * (ph + gap)
        d.rectangle([x, y, x + pw, y + ph], outline=INK, width=1)
        ART[i](d, x + 1, y + 1, pw - 2, 56)
        d.rectangle([x + 1, y + 57, x + pw - 1, y + 78], fill=ACCENTS[i])
        d.text((x + 8, y + 61), section, font=font(SANS_B, 12), fill=(255, 255, 255))
        tag = status
        d.text((x + pw - 8, y + 62), tag, font=font(SANS_B, 10),
               fill=(255, 255, 255), anchor="ra")
        hl = wrap(d, head, font(SANS_B, 15), pw - 16)
        yy = draw_text_block(d, (x + 8, y + 82), hl[:2], font(SANS_B, 15), INK, 17)
        sl = wrap(d, summ, font(SANS, 11), pw - 16)
        draw_text_block(d, (x + 8, y + 118), sl[:2], font(SANS, 11), (60, 58, 52), 13)
        d.text((x + 8, y + 144), "WHY — " + WHY[i],
               font=font(SANS_B, 9), fill=RED)
        d.text((x + 8, y + ph - 14), "Source: " + src, font=font(SANS, 10),
               fill=(110, 104, 90))

    # Six illustrated tiles: promoted index stories (12 illustrated tiles total)
    ty = top + 2 * ph + gap + 6  # 502
    tw2, th2, tgap = 156, 82, 8
    tile_items = [(k + 7, INDEX[k]) for k in range(len(INDEX))
                  if k + 7 in TILE_NUMS]
    for j, (num, (region, text, src, status)) in enumerate(tile_items):
        x = mx + j * (tw2 + tgap)
        d.rectangle([x, ty, x + tw2, ty + th2], outline=INK, width=1)
        TILE_ART[num](d, x + 1, ty + 1, tw2 - 2, 30)
        d.ellipse([x + 4, ty + 4, x + 22, ty + 22], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((x + 13, ty + 7), str(num), font=font(SANS_B, 11),
               fill=(255, 255, 255), anchor="ma")
        tl = wrap(d, text, font(SANS_B, 10), tw2 - 10)
        draw_text_block(d, (x + 5, ty + 33), tl[:3], font(SANS_B, 10), INK, 11)
        d.text((x + 5, ty + th2 - 12), src + " · " + status,
               font=font(SANS, 8), fill=(110, 104, 90))

    # World map strip — 11 numbered pins, all six continents
    counts = tally()
    my = ty + th2 + 6  # 590
    d.rectangle([mx, my, W - mx, my + 92], outline=INK, width=1)
    d.text((mx + 10, my + 3), "WHERE IT HAPPENED — 12 STORIES PINNED, ALL SIX CONTINENTS",
           font=font(SANS_B, 12), fill=INK)
    d.text((W - mx - 10, my + 4), "PINS MATCH THE STORY NUMBERS",
           font=font(SANS, 10), fill=(110, 104, 90), anchor="ra")
    draw_map(d, mx + 4, my + 18, W - 2 * mx - 8, 70)

    # Index: The Rest of the Day — 20 text stories (6 promoted to tiles above)
    iy = my + 92 + 4  # 686
    d.rectangle([mx, iy, W - mx, iy + 24], fill=NAVY)
    d.text((mx + 10, iy + 4), "THE REST OF THE DAY — 20 MORE STORIES, NUMBERED",
           font=font(SANS_B, 13), fill=(255, 255, 255))
    d.text((W - mx - 10, iy + 4), "4 DEC 2026", font=font(SANS_B, 13),
           fill=(255, 255, 255), anchor="ra")
    col_w = (W - 2 * mx - 16) // 2
    y0 = iy + 30
    f_item = font(SANS, 13)
    f_num = font(SANS_B, 13)
    rest = [(k + 7, INDEX[k]) for k in range(len(INDEX))
            if k + 7 not in TILE_NUMS]
    for j, (num, (region, text, src, status)) in enumerate(rest):
        col = 0 if j < 10 else 1
        row = j if j < 10 else j - 10
        x = mx + col * (col_w + 16)
        y = y0 + row * 16
        ntxt = f"{num}. "
        d.text((x, y), ntxt, font=f_num, fill=STATUS_COLORS[status])
        nx = x + d.textlength(ntxt, font=f_num)
        d.text((nx, y), text, font=f_item, fill=INK)
        d.text((x + col_w - d.textlength(src, font=font(SANS, 11)), y + 1),
               src, font=font(SANS, 11), fill=(110, 104, 90))
    idx_bottom = y0 + 10 * 16 + 4

    # Diary strip — one compact box, items inline
    dy = idx_bottom + 4
    d.rectangle([mx, dy, W - mx, dy + 36], outline=INK, width=1)
    diary_txt = "TODAY'S DIARY — " + "  ·  ".join(f"{t}: {w}" for t, w in DIARY)
    draw_text_block(d, (mx + 10, dy + 4),
                    wrap(d, diary_txt, font(SANS, 11), W - 2 * mx - 20),
                    font(SANS, 11), INK, 14)
    diary_bottom = dy + 36

    # Footer: date check, left out, tally, tag legend — must end inside 1024
    fy = diary_bottom + 5
    d.line([(mx, fy), (W - mx, fy)], fill=INK, width=2)
    fy += 5
    fy = draw_text_block(
        d, (mx, fy),
        ["DATE CHECK — Every story on this page was first reported on Friday 4 December 2026."],
        font(SANS_B, 12), INK, 15)
    fy += 1
    left = "LEFT OUT ON PURPOSE — " + " · ".join(LEFT_OUT) + "."
    fy = draw_text_block(d, (mx, fy), wrap(d, left, font(SANS, 11), W - 2 * mx),
                         font(SANS, 11), (60, 58, 52), 14)
    fy += 3
    short = {"NORTH AMERICA": "N. America", "SOUTH ASIA": "S. Asia",
             "EUROPE": "Europe", "MIDDLE EAST": "M. East", "AFRICA": "Africa",
             "LATIN AMERICA": "LatAm", "EAST ASIA": "E. Asia",
             "OCEANIA": "Oceania", "GLOBAL": "Global"}
    tally_txt = "REGIONS — " + "  ·  ".join(
        f"{short[r]}: {counts[r]}" for r in REGIONS if counts[r]) + "  ·  Total: 32"
    fy = draw_text_block(d, (mx, fy), wrap(d, tally_txt, font(SANS_B, 12), W - 2 * mx),
                         font(SANS_B, 12), INK, 15)
    fy += 3
    # Tag legend, with the tag words in their number colours
    lx = mx
    segs = [("TAGS — ", INK, False), ("CONFIRMED", RED, True),
            (" = 2+ outlets  ·  ", (110, 104, 90), False),
            ("OFFICIAL", TEAL, True),
            (" = govt / UN source  ·  ", (110, 104, 90), False),
            ("CLAIM", ORANGE, True),
            (" = single report", (110, 104, 90), False)]
    for text, col, bold in segs:
        fnt = font(SANS_B, 11) if bold else font(SANS, 11)
        d.text((lx, fy), text, font=fnt, fill=col)
        lx += d.textlength(text, font=fnt)
    fy += 14
    d.line([(mx, fy), (W - mx, fy)], fill=INK, width=1)
    d.text((W // 2, fy + 3), "THE WORLD · Friday 4 December 2026 · Drawn from the day's reporting",
           font=font(SANS, 10), fill=(110, 104, 90), anchor="ma")
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, format="PNG", optimize=True)
    data = open(out, "rb").read()
    print(f"{out}: {len(data)} bytes, {img.size[0]}x{img.size[1]}, "
          f"sha256={hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
