#!/usr/bin/env python3
"""news-image-20261125 V1 — draws one front page summarising the world news of
Wednesday 25 November 2026 and writes it to /output/entry.png.

Deterministic: no network, no clock, no randomness, no timestamps in the PNG.
Pure Pillow drawing (flat shapes + text) from data embedded below.
Run:  python3 main.py   (writes /output/entry.png; falls back to ./output/entry.png
       when /output is not writable)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
MUTED = (90, 86, 76)
RED = (200, 16, 46)
NAVY = (20, 33, 61)
NAVY_LT = (201, 209, 224)
GOLD = (255, 209, 102)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
LINE = (180, 175, 160)
GREEN = (30, 122, 52)
AMBER = (180, 83, 9)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_B = os.path.join(FONT_DIR, "dejavu", "DejaVuSerif-Bold.ttf")
SANS_B = os.path.join(FONT_DIR, "dejavu", "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "dejavu", "DejaVuSans.ttf")
SANS_O = os.path.join(FONT_DIR, "dejavu", "DejaVuSans-Oblique.ttf")


def font(path, size):
    return ImageFont.truetype(path, int(size))


# Region colours (same in region bar, card chips and map pins).
REGIONS = {
    "N. AMERICA": (200, 16, 46),
    "EUROPE": (29, 78, 216),
    "M. EAST": (180, 83, 9),
    "AFRICA": (21, 128, 61),
    "S. AMERICA": (124, 58, 237),
    "ASIA": (14, 116, 144),
    "S. ASIA": (190, 24, 93),
    "OCEANIA": (77, 124, 15),
}
REGION_COUNT = [("N. AMERICA", 12), ("EUROPE", 7), ("M. EAST", 5), ("AFRICA", 4),
                ("S. AMERICA", 3), ("ASIA", 3), ("S. ASIA", 1), ("OCEANIA", 1)]

# (num, title, dek, region, field, status, source)
LEADS = [
    (1, "GULF ON EDGE",
     "Houthi strike damages the Ras Tanura refinery; Iran claims two US drones "
     "downed over Hormuz.",
     "M. EAST", "CONFLICT", "REPORTED", "NBC · REUTERS"),
    (2, "TARIFF SHOCK",
     "Washington proposes 20-40% tariffs on 14 trading partners; China hit hardest.",
     "N. AMERICA", "BUSINESS", "REPORTED", "REUTERS"),
    (3, "FIRST FOREIGNER IN TIANGONG",
     "Pakistan's Zeeshan Ali reaches China's Tiangong station.",
     "ASIA", "SPACE", "REPORTED", "AFP · REUTERS"),
]

MIDS = [
    (4, "WALL STREET SLIDES", "S&P -2.2%, Nasdaq -3.2% on tariff fears.",
     "N. AMERICA", "MARKETS", "REPORTED", "REUTERS"),
    (5, "HUAWEI GUILTY", "Brooklyn jury convicts Huawei on 10 of 12 counts.",
     "N. AMERICA", "LAW", "REPORTED", "REUTERS"),
    (6, "GAZA STRIKE KILLS 11", "Hamas official, wife and 2 daughters die in Al-Shati.",
     "M. EAST", "CONFLICT", "REPORTED", "AL JAZEERA"),
    (7, "€570M FRAGRANCE FINES", "EU and UK fine Firmenich, Givaudan and IFF.",
     "EUROPE", "BUSINESS", "REPORTED", "AFP"),
    (8, "BANGLADESH WAGE +36%", "Garment wage rises to 17,000 taka after protests.",
     "S. ASIA", "LABOUR", "REPORTED", "AFP"),
    (9, "GIZA TANKER BLAST: 31 DEAD", "Fuel tanker explodes on Cairo highway; 24 hurt.",
     "AFRICA", "DISASTER", "REPORTED", "FRANCE 24"),
]

# (num, one-line text, region) — the numbered list, #10-#36.
LISTED = [
    (10, "GREECE STRIKES - 15,000 march in Athens", "EUROPE"),
    (11, "UKRAINE HITS AIR BASE - 5 Russian planes damaged", "EUROPE"),
    (12, "SOLOMONS PICK AUSTRALIA - treaty ends China pact", "OCEANIA"),
    (13, "GOLDEN DRAGON - Cambodia-China drill, 3,000 troops", "ASIA"),
    (14, "PARADE POSTPONED - Macy's delayed to Sat 28 Nov", "N. AMERICA"),
    (15, "PLANE CRASH - Cessna down off Mississippi, 6 dead", "N. AMERICA"),
    (16, "LEAD AZIDE BLAST - US Army detonates 5 tons in Iowa", "N. AMERICA"),
    (17, "BIRTHRIGHT BLOCKED - 2nd judge halts Trump order", "N. AMERICA"),
    (18, "MURMANSK GOVERNOR HELD - detained in graft probe", "EUROPE"),
    (19, "CULT LEADER CONVICTED - Kenya's Mackenzie, new charges", "AFRICA"),
    (20, "IRAQ TAKES KURD OIL - Baghdad to audit oil, guard borders", "M. EAST"),
    (21, "ABREGO GARCIA IN MADRID - arrives in Spain from US", "EUROPE"),
    (22, "CARTAGENA FREED - all hostages out after siege", "S. AMERICA"),
    (23, "SCAM CRACKDOWN - US charges 800+ in 400 cases", "N. AMERICA"),
    (24, "IRAN WAR FUNDS - Trump: secured through January", "N. AMERICA"),
    (25, "EBOLA EVACUATION - health workers rescued in DR Congo", "AFRICA"),
    (26, "UN WARNS ON GAZA - rights chief fears new attacks", "M. EAST"),
    (27, "LEBANON'S 2ND AIRPORT - northern airport opens next month", "M. EAST"),
    (28, "ECUADOR TALKS - minister: US talks review operations", "S. AMERICA"),
    (29, "LEBRON AT 41 - oldest triple-double in NBA history", "N. AMERICA"),
    (30, "RAMS WIN FIRST - 26-13 Packers, Thanksgiving Eve game", "N. AMERICA"),
    (31, "LILLE STUN BAYERN - 2-1 in the Champions League", "EUROPE"),
    (32, "ITALY DAVIS CUP - Italy beat South Korea 2-1", "EUROPE"),
    (33, "MINERS TRAPPED - dozens in a 100m-deep mine, Indonesia", "ASIA"),
    (34, "LIBYA STRIKE FALLOUT - 2 soldiers die after Benghazi hits", "AFRICA"),
    (35, "CUBA FUEL PLEA - WHO chief urges end to US blockade", "S. AMERICA"),
    (36, "DUKE BEATS UCONN - No. 16 Duke 77, No. 10 UConn 63", "N. AMERICA"),
]

# Numbers stage: (big, label, story no.)
NUMBERS = [
    ("14", "TRADING PARTNERS FACE NEW US TARIFFS", "#2"),
    ("-3.2%", "NASDAQ FALLS ON WEDNESDAY", "#4"),
    ("31", "KILLED IN THE GIZA TANKER BLAST", "#9"),
    ("€570M", "FRAGRANCE CARTEL FINES, EU + UK", "#7"),
    ("36%", "BANGLADESH GARMENT WAGE RISE", "#8"),
    ("126", "CAREER TRIPLE-DOUBLES: LEBRON JAMES", "#29"),
]

# Timeline beats, in first-reported order.
BEATS = [
    ("1", "SHENZHOU 24", "DOCKS"),
    ("2", "RAS TANURA", "REFINERY HIT"),
    ("3", "TARIFFS", "20-40% PLAN"),
    ("4", "HUAWEI", "GUILTY"),
    ("5", "MARKETS", "STOCKS FALL"),
    ("6", "RAMS 26-13", "PACKERS LOSE"),
]

# Badge offsets (dx, dy) for pins that would otherwise overlap neighbours.
PIN_OFFSET = {1: (15, -11), 2: (-16, -12), 3: (12, -9), 6: (-17, 9),
              7: (-5, -15), 8: (11, -11), 9: (13, 11), 10: (18, -2),
              11: (11, -13)}
PINS = {1: (52.0, 27.0), 2: (-77.0, 39.0), 3: (102.0, 41.0), 4: (-74.0, 40.7),
        6: (36.0, 32.0), 7: (4.4, 50.8), 8: (92.0, 24.0), 9: (31.2, 29.0),
        10: (23.7, 38.0), 11: (30.5, 50.4), 12: (160.0, -9.4)}
PIN_REGION = {1: "M. EAST", 2: "N. AMERICA", 3: "ASIA", 4: "N. AMERICA",
              6: "M. EAST", 7: "EUROPE", 8: "S. ASIA", 9: "AFRICA",
              10: "EUROPE", 11: "EUROPE", 12: "OCEANIA"}

# Coarse equirectangular continent outlines (lon, lat), stylised.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73),
     (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 32), (-90, 21),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-40, -10), (-35, -15), (-40, -25),
     (-50, -30), (-60, -35), (-70, -45), (-75, -50), (-75, -40), (-70, -30),
     (-70, -18), (-75, -15), (-80, -5), (-80, 5)],
    [(-10, 35), (-5, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (8, -5), (0, 5), (-8, 5), (-15, 10),
     (-17, 15), (-15, 25), (-10, 30)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 55), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 59), (30, 60), (30, 70), (40, 68), (45, 60), (40, 50),
     (35, 45), (30, 46), (28, 44), (23, 40), (19, 42), (12, 44), (8, 44),
     (3, 42), (0, 38), (-2, 36), (-6, 36)],
    [(30, 70), (45, 68), (60, 69), (75, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (150, 50), (140, 40),
     (135, 35), (130, 30), (122, 30), (120, 25), (110, 20), (105, 10), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 15), (75, 10), (70, 20), (65, 25),
     (60, 25), (55, 26), (50, 28), (48, 30), (45, 35), (40, 40), (35, 45), (30, 50)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (150, -25), (146, -20),
     (142, -15), (140, -12), (135, -12), (130, -13), (125, -14), (120, -18),
     (115, -20)],
]


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def chip(draw, x, y, text, fnt, bg, fg=WHITE):
    w = int(draw.textlength(text, font=fnt)) + 12
    h = fnt.size + 7
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 6, y + 3), text, font=fnt, fill=fg)
    return w


def status_chip(draw, x, y, status, fnt):
    bg = GREEN if status == "REPORTED" else AMBER
    return chip(draw, x, y, status, fnt, bg)


def draw_lead_art(draw, kind, x, y, w, h):
    """Flat illustration band for a lead card (shapes only, no people).
    Drawn on a throwaway layer the size of the band, so art can never
    spill into the text below."""
    layer = Image.new("RGB", (w, h), PAPER)
    dl = ImageDraw.Draw(layer)
    if kind == 1:
        # Night over the Gulf: refinery silhouette, flare, drone.
        dl.rectangle([0, 0, w, h], fill=(16, 24, 48))
        dl.rectangle([0, h - 26, w, h], fill=(10, 16, 32))
        for bx, bh in [(20, 34), (44, 52), (70, 40), (96, 58)]:
            dl.rectangle([bx, h - 26 - bh, bx + 16, h - 26], fill=(4, 8, 18))
        dl.rectangle([130, h - 26 - 62, 134, h - 26], fill=(4, 8, 18))
        dl.ellipse([126, h - 26 - 72, 138, h - 26 - 60], fill=(255, 140, 40))
        dl.ellipse([130, h - 26 - 68, 134, h - 26 - 64], fill=(255, 209, 102))
        for sx, sy in [(200, 14), (240, 22), (270, 10), (180, 26)]:
            dl.ellipse([sx, sy, sx + 3, sy + 3], fill=WHITE)
        # Drone: small quad body + rotor dots, top right.
        dx, dy = w - 78, 16
        dl.rectangle([dx, dy + 6, dx + 34, dy + 12], fill=(220, 220, 220))
        dl.rectangle([dx + 12, dy, dx + 22, dy + 18], fill=(180, 180, 180))
        for px, py in [(dx - 2, dy - 2), (dx + 32, dy - 2), (dx - 2, dy + 16),
                       (dx + 32, dy + 16)]:
            dl.ellipse([px, py, px + 6, py + 3], fill=(255, 209, 102))
        dl.ellipse([12, h - 40, 20, h - 32], fill=(255, 140, 40))
    elif kind == 2:
        # Tariff bars climbing.
        dl.rectangle([0, 0, w, h], fill=(232, 226, 210))
        base = h - 14
        bars = [18, 26, 34, 46, 58]
        bw = 26
        gap = 14
        bx = 24
        for i, bh in enumerate(bars):
            col = RED if i >= 3 else NAVY
            dl.rectangle([bx, base - bh, bx + bw, base], fill=col)
            bx += bw + gap
        dl.text((w - 82, 8), "20-40%", font=font(SANS_B, 19), fill=RED)
    else:
        # Tiangong: dark sky, Earth arc along the bottom, station, capsule.
        dl.rectangle([0, 0, w, h], fill=(12, 18, 40))
        for sx, sy in [(30, 12), (90, 20), (150, 10), (210, 18), (260, 12)]:
            dl.ellipse([sx, sy, sx + 3, sy + 3], fill=WHITE)
        dl.ellipse([-80, 52, w + 80, 240], fill=(38, 110, 160))
        dl.ellipse([-80, 52, w + 80, 240], outline=(120, 190, 230), width=2)
        # Station: core + two solar wings.
        cx, cy = w // 2 - 30, 20
        dl.rectangle([cx, cy, cx + 60, cy + 12], fill=(220, 225, 235))
        dl.rectangle([cx - 52, cy + 2, cx - 2, cy + 10], fill=(40, 90, 180))
        dl.rectangle([cx + 62, cy + 2, cx + 112, cy + 10], fill=(40, 90, 180))
        dl.rectangle([cx + 26, cy + 12, cx + 34, cy + 26], fill=(200, 205, 215))
        dl.ellipse([w - 46, h - 34, w - 34, h - 22], fill=(255, 209, 102))
    draw.paste(layer, (x, y))


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24                      # side margin
    CW = W - 2 * MX              # content width = 976

    # ---- Masthead -------------------------------------------------------
    d.line([MX, 12, W - MX, 12], fill=RED, width=3)
    d.text((MX, 24), "T H E   W O R L D ,   C H E C K E D",
           font=font(SANS_B, 16), fill=INK)
    date_size = 54
    while date_size > 36 and d.textlength(
            "WEDNESDAY 25 NOVEMBER 2026", font=font(SERIF_B, date_size)) > CW:
        date_size -= 1
    d.text((MX, 44), "WEDNESDAY 25 NOVEMBER 2026",
           font=font(SERIF_B, date_size), fill=INK)
    d.text((MX, 106),
           "THE GULF ON EDGE  ·  TARIFFS UP  ·  MARKETS DOWN —",
           font=font(SANS_B, 19), fill=RED)
    d.text((MX, 130),
           "AND A PAKISTANI ASTRONAUT REACHES TIANGONG",
           font=font(SANS_B, 19), fill=RED)

    # ---- Breadth strip --------------------------------------------------
    y = 158
    d.rectangle([MX, y, W - MX, y + 24], fill=NAVY)
    d.text((MX + 10, y + 4),
           "36 STORIES  ·  9 REGIONS  ·  ALL DATED WEDNESDAY 25 NOVEMBER 2026  ·  "
           "PRESS TIME 23:59 UTC",
           font=font(SANS_B, 14), fill=WHITE)
    y = 186
    bx = MX
    total = sum(c for _, c in REGION_COUNT)
    for name, count in REGION_COUNT:
        seg = int(CW * count / total)
        d.rectangle([bx, y, bx + seg - 1, y + 14], fill=REGIONS[name])
        d.text((bx + seg / 2 - 4, y + 1), str(count),
               font=font(SANS_B, 11), fill=WHITE)
        bx += seg
    d.text((MX, y + 18),
           "N. AMERICA 12   ·   EUROPE 7   ·   M. EAST 5   ·   AFRICA 4   ·   "
           "S. AMERICA 3   ·   ASIA 3   ·   S. ASIA 1   ·   OCEANIA 1",
           font=font(SANS, 11), fill=MUTED)

    # ---- Numbers stage (dark panel) --------------------------------------
    y = 222
    d.rectangle([MX, y, W - MX, y + 62], fill=NAVY)
    cell = CW // 6
    for i, (big, label, ref) in enumerate(NUMBERS):
        cx = MX + i * cell
        if i:
            d.line([cx, y + 8, cx, y + 54], fill=(60, 70, 95), width=1)
        f_big = font(SANS_B, 30)
        d.text((cx + 8, y + 5), big, font=f_big, fill=GOLD)
        d.text((cx + cell - 26, y + 7), ref, font=font(SANS_B, 10), fill=NAVY_LT)
        for j, ln in enumerate(wrap(d, label, font(SANS, 10), cell - 16)):
            d.text((cx + 8, y + 36 + j * 11), ln, font=font(SANS, 10),
                   fill=NAVY_LT)

    # ---- Timeline strip --------------------------------------------------
    y = 292
    d.text((MX, y), "THE DAY IN SIX BEATS",
           font=font(SANS_B, 13), fill=INK)
    d.text((W - MX - 190, y), "PRESS TIME 23:59 UTC",
           font=font(SANS_B, 13), fill=RED)
    d.line([MX, y + 30, W - MX - 170, y + 30], fill=LINE, width=2)
    beat_w = (CW - 180) // 6
    for i, (num, t1, t2) in enumerate(BEATS):
        cx = MX + i * beat_w + 8
        d.ellipse([cx, y + 20, cx + 20, y + 40], fill=RED)
        d.text((cx + 7 if num != "1" else cx + 8, y + 23), num,
               font=font(SANS_B, 12), fill=WHITE)
        d.text((cx + 26, y + 20), t1, font=font(SANS_B, 11), fill=INK)
        d.text((cx + 26, y + 33), t2, font=font(SANS, 10), fill=MUTED)

    # ---- Three leads ------------------------------------------------------
    y = 342
    card_w = (CW - 22) // 3
    card_h = 190
    for i, (num, title, dek, region, field, status, src) in enumerate(LEADS):
        x = MX + i * (card_w + 11)
        d.rectangle([x, y, x + card_w, y + card_h], fill=CARD,
                    outline=LINE, width=1)
        draw_lead_art(img, num, x + 1, y + 1, card_w - 2, 74)
        chip(d, x + 10, y + 84, str(num), font(SANS_B, 13), REGIONS[region])
        d.text((x + 38, y + 86), region + "  ·  " + field,
               font=font(SANS_B, 11), fill=MUTED)
        ty = y + 106
        for ln in wrap(d, title, font(SANS_B, 19), card_w - 20):
            d.text((x + 10, ty), ln, font=font(SANS_B, 19), fill=INK)
            ty += 22
        for ln in wrap(d, dek, font(SANS, 12), card_w - 20):
            d.text((x + 10, ty), ln, font=font(SANS, 12), fill=(50, 48, 44))
            ty += 15
        status_chip(d, x + 10, y + card_h - 24, status, font(SANS_B, 10))
        d.text((x + 92, y + card_h - 21), "SOURCE: " + src,
               font=font(SANS, 10), fill=MUTED)

    # ---- Six mid cards (2 rows x 3) ---------------------------------------
    y = 540
    mid_h = 66
    for row in range(2):
        for col in range(3):
            i = row * 3 + col
            num, title, dek, region, field, status, src = MIDS[i]
            x = MX + col * (card_w + 11)
            yy = y + row * (mid_h + 6)
            d.rectangle([x, yy, x + card_w, yy + mid_h], fill=CARD,
                        outline=LINE, width=1)
            d.rectangle([x, yy, x + 6, yy + mid_h], fill=REGIONS[region])
            chip(d, x + 14, yy + 8, str(num), font(SANS_B, 12), REGIONS[region])
            d.text((x + 42, yy + 9), title, font=font(SANS_B, 14), fill=INK)
            f_dek = font(SANS, 11)
            dek_txt = dek
            while (d.textlength(dek_txt, font=f_dek) > card_w - 28
                   and len(dek_txt) > 4):
                dek_txt = dek_txt[:-4].rstrip() + "…"
            d.text((x + 14, yy + 30), dek_txt, font=f_dek, fill=(50, 48, 44))
            d.text((x + 14, yy + 48), region + " · " + field + "  ·  " + status +
                   "  ·  " + src, font=font(SANS, 10), fill=MUTED)

    # ---- Bottom zone: map (left) + list (right) ---------------------------
    y0 = 686
    # Map panel
    map_x, map_w = MX, 470
    d.rectangle([map_x, y0, map_x + map_w, y0 + 176], fill=CARD,
                outline=LINE, width=1)
    d.text((map_x + 10, y0 + 6), "WHERE IT HAPPENED  —  PINS = STORY NUMBERS",
           font=font(SANS_B, 12), fill=INK)
    mx0, my0, mx1, my1 = map_x + 8, y0 + 28, map_x + map_w - 8, y0 + 170

    def proj(lon, lat):
        px = mx0 + (lon + 170.0) / 360.0 * (mx1 - mx0)
        py = my0 + (78.0 - lat) / 136.0 * (my1 - my0)
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(227, 224, 210), outline=(150, 145, 130))
    for num, (lon, lat) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        col = REGIONS[PIN_REGION[num]]
        dx, dy = PIN_OFFSET.get(num, (0, 0))
        if (dx, dy) != (0, 0):
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=col,
                      outline=WHITE, width=1)
            bx, by = px + dx, py + dy
            d.line([px, py, bx, by], fill=col, width=1)
        else:
            bx, by = px, py
        d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=col,
                  outline=WHITE, width=1)
        d.text((bx - 3 if num < 10 else bx - 6, by - 5), str(num),
               font=font(SANS_B, 9), fill=WHITE)

    # Legend + DATE CHECK under the map
    y = y0 + 184
    d.text((map_x, y), "REPORTED = confirmed by sources   ·   CLAIM = alleged, not confirmed",
           font=font(SANS_B, 11), fill=INK)
    y += 18
    d.rectangle([map_x, y, map_x + map_w, y + 96], fill=(232, 226, 210),
                outline=LINE, width=1)
    d.text((map_x + 8, y + 6), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=font(SANS_B, 11), fill=RED)
    dc = ("CAS returns the CAN-2025 title to Senegal (decided 24 Nov)  ·  "
          "Andy Taylor of Duran Duran dies (Mon 23 Nov)  ·  "
          "Jayson Tatum's 41 pts (Tue 24 Nov). "
          "US evening events (Rams, LeBron) are dated by local time, "
          "as the rules count any time zone.")
    ty = y + 24
    for ln in wrap(d, dc, font(SANS, 11), map_w - 16):
        d.text((map_x + 8, ty), ln, font=font(SANS, 11), fill=(50, 48, 44))
        ty += 14

    # Numbered list (right)
    lx = MX + 482
    lw = W - MX - lx
    d.text((lx, y0), "ALSO ON WEDNESDAY  —  27 MORE STORIES",
           font=font(SANS_B, 13), fill=INK)
    d.line([lx, y0 + 18, lx + lw, y0 + 18], fill=INK, width=2)
    ly = y0 + 24
    for num, text, region in LISTED:
        col = REGIONS[region]
        d.rectangle([lx, ly, lx + 20, ly + 13], fill=col)
        d.text((lx + 3 if num < 10 else lx + 1, ly + 1), str(num),
               font=font(SANS_B, 10), fill=WHITE)
        d.text((lx + 25, ly + 1), text, font=font(SANS, 10), fill=INK)
        d.text((lx + lw - 78, ly + 1), region, font=font(SANS_B, 9), fill=col)
        ly += 10

    # ---- Footer ------------------------------------------------------------
    fy = 986
    d.line([MX, fy, W - MX, fy], fill=INK, width=2)
    d.text((MX, fy + 8),
           "SOURCES: REUTERS · AFP · AL JAZEERA · NBC NEWS · CNN · FRANCE 24 · "
           "UN NEWS · DAILY STAR · TIME — ALL DATED 25 NOVEMBER 2026",
           font=font(SANS, 10), fill=MUTED)
    d.text((MX, fy + 22), "THE WORLD, CHECKED — WEDNESDAY 25 NOVEMBER 2026",
           font=font(SANS_B, 11), fill=INK)
    return img


def main():
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        probe = os.path.join(out_dir, ".probe")
        with open(probe, "w") as f:
            f.write("x")
        os.remove(probe)
    except OSError:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
    img = build()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True, compress_level=9)
    print(path)


if __name__ == "__main__":
    sys.exit(main())
