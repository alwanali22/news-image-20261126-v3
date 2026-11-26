# SPDX-License-Identifier: MIT
"""news-image-20261126 v3 — "ONE THURSDAY, ONE WORLD — THIRD EDITION".

Draws a one-page newspaper summing up Thursday 26 November 2026 in one
1024x1024 PNG, written to $MAKEFUN_OUTPUT_DIR/entry.png.

Pure Python standard library only (gzip, json, struct, zlib). All photos and
font glyphs come from the binary assets build_assets.py generated
(assets/*.gz + assets/manifest.json); nothing is downloaded, nothing is
pasted into this file. Deterministic: same bytes on every run.
"""
import gzip
import json
import os
import struct
import sys
import zlib

W, H = 1024, 1024
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")

PAPER = (247, 243, 232)
INK = (22, 22, 22)
RED = (185, 28, 28)
BLUE = (30, 58, 95)
GREY = (96, 96, 96)
RULE = (196, 188, 170)
SEA = (206, 226, 236)
LAND = (224, 206, 166)
LANDBORDER = (190, 170, 128)
ICONBG = (233, 228, 212)
WHITE = (255, 255, 255)
BLACK = (12, 12, 12)

# ---------------------------------------------------------------- content
MASTHEAD = "ONE THURSDAY, ONE WORLD"
DATELINE = "THURSDAY, 26 NOVEMBER 2026"
SUBLINE = "36 STORIES \u00b7 9 REGIONS \u00b7 EVERY ONE DATED THURSDAY 26 NOVEMBER 2026"

STATS = [
    ("550,000", "BPD RAS TANURA"),
    ("4", "DRONES DOWNED"),
    ("$93.60", "BRENT +2.41%"),
    ("2", "TANKERS MINED"),
    ("55%", "REFINING DISABLED"),
    ("204", "RUNS OFF 53 BALLS"),
    ("$146M", "GOOGLE SUED"),
    ("60 mph", "GUSTS GROUND MACY'S"),
]

UTC_STRIP = ("THE DAY IN UTC  06:00 Samara \u00b7 08:11 Google sued \u00b7 "
             "09:05 Gaza strike \u00b7 13:51 Gaza dead \u00b7 15:16 Brent $93.60 "
             "\u00b7 15:28 Ras Tanura \u00b7 21:00 Macy's off \u00b7 03:01 Seoul talks")

REGIONS = [
    ("MIDDLE EAST", 6, (185, 28, 28)),
    ("EUROPE", 4, (30, 58, 138)),
    ("EAST ASIA", 4, (22, 101, 52)),
    ("SE ASIA & OCEANIA", 5, (146, 64, 14)),
    ("SOUTH ASIA", 4, (124, 58, 237)),
    ("AFRICA", 3, (15, 118, 110)),
    ("N. AMERICA", 3, (157, 23, 77)),
    ("LATIN AMERICA", 4, (161, 98, 7)),
    ("WORLD", 3, (51, 65, 85)),
]

LEAD = {
    "tag": "MIDDLE EAST \u2014 CLAIM \u00b7 REUTERS \u00b7 25 NOV",
    "head": "HOUTHIS CLAIM STRIKE ON SAUDI ARABIA'S BIGGEST REFINERY",
    "body": ("Houthis say they hit the 550,000 bpd Ras Tanura refinery and "
             "Riyadh's financial district; the coalition says 4 drones were "
             "destroyed over Ras Tanura. Satellite images show black smoke "
             "over ~600 sq km. Brent $93.60 (+2.41%)."),
    "caption": "Ras Tanura refinery, Saudi Arabia (file photo)",
}

HORMUZ = {
    "tag": "STRAIT OF HORMUZ \u2014 CLAIM \u00b7 IRNA / OILPRICE \u00b7 26 NOV",
    "head": "TWO TANKERS HIT BY NAVAL MINES IN STRAIT OF HORMUZ",
    "body": ("Fires in the engine rooms, the IRGC Navy says via IRNA; "
             "near-daily incidents for weeks. UKMTO and JMIC: claims "
             "unconfirmed."),
    "caption": "The Strait of Hormuz (satellite file photo, NASA)",
}

GAZA = {
    "tag": "GAZA \u2014 CONFIRMED \u00b7 REUTERS / XINHUA \u00b7 26 NOV",
    "head": "ISRAELI STRIKE KILLS HAMAS SECURITY CHIEF AND FAMILY",
    "body": ("Col. Mohammad Abuelouf, 47, his wife Noura, 41, and daughters "
             "Yusra, 15, and Jana, 13, killed in Al-Shati camp \u2014 the 2nd "
             "senior Hamas security official killed in 24 hours."),
    "caption": "Gaza City skyline (file photo)",
}

# (number, tag line, headline, icon kind)
MIDS = [
    (4, "SAMARA \u2014 REPORTED", "SAMARA REFINERIES HIT BY DRONES", "photo"),
    (5, "RIYADH \u2014 CONFIRMED", "INDIA CONDEMNS RIYADH ATTACK", "tower"),
    (6, "SPACE \u2014 CONFIRMED", "PAKISTAN JOINS CHINA'S STATION", "rocket"),
    (7, "PACIFIC \u2014 CONFIRMED", "AUSTRALIA SIGNS SOLOMONS TREATY", "flags"),
    (8, "DHAKA \u2014 CONFIRMED", "GARMENT MINIMUM WAGE UP 36%", "shirt"),
    (9, "PEACE \u2014 CONFIRMED", "10 YEARS SINCE PEACE ACCORD", "dove"),
    (10, "BRAZIL \u2014 REPORTED", "PETROBRAS UNVEILS $122BN PLAN", "derrick"),
    (11, "CARACAS \u2014 REPORTED", "VENEZUELA REVEALS $237.5BN DEBT", "bank"),
    (12, "USA \u2014 REPORTED", "US CONFIDENCE NEAR 2-YEAR HIGH", "chart"),
    (13, "SUDAN \u2014 REPORTED", "DRONES KILL 19 IN BLUE NILE", "drone"),
]

ALSO = [
    (14, "SOUTH AFRICA \u2014 Ramaphosa wins case \u00b7 Reuters"),
    (15, "LEBANON \u2014 Second airport planned \u00b7 Reuters"),
    (16, "UK \u2014 Aircraft moved amid drone threats \u00b7 Reuters"),
    (17, "N. KOREA \u2014 Swiss office told to shut \u00b7 Press"),
    (18, "INDIA \u2014 Constitution Day, 77 years \u00b7 Press"),
    (19, "SOORYAVANSHI, 15 \u2014 Record 204 off 53 \u00b7 Press"),
    (20, "CHESS \u2014 Gukesh vs Sindarov, Geneva \u00b7 Press"),
    (21, "IPL \u2014 1,220 players for 2027 auction \u00b7 Press"),
    (22, "BEPICOLOMBO \u2014 Reaches Mercury \u00b7 Press"),
    (23, "CHINA \u2014 Xi graft probe hits Shanghai star \u00b7 BBC"),
    (24, "RUSSIA \u2014 Nearly 500,000 lost in war \u00b7 BBC"),
    (25, "ASTEROID \u2014 Close-ups due of struck asteroid \u00b7 BBC"),
    (26, "COLOMBIA \u2014 Police free 20 hostages \u00b7 BBC"),
    (27, "EGYPT \u2014 Suez Canal revenues recovering \u00b7 Press"),
    (28, "NEPAL \u2014 India announces INR 15,000 cr package"),
    (29, "IRELAND \u2014 Row over neutrality, peacekeeping"),
    (30, "IRAN \u2014 Financial hardship deepens \u00b7 Press"),
    (31, "MACY'S PARADE \u2014 100th parade postponed \u00b7 Reuters"),
    (32, "INDONESIA MINE \u2014 13 dead, 13 trapped \u00b7 Reuters"),
    (33, "S. KOREA \u2014 Vows tariff talks after US 25% \u00b7 Reuters"),
    (34, "MALAYSIA vs GOOGLE \u2014 Sues for $146M \u00b7 Reuters"),
    (37, "ASIA MARKETS \u2014 Nikkei +1.6%, Brent $94.61"),
    (44, "FAA GROUND STOP \u2014 Telecom fault halts flights"),
]

DATE_CHECK = (
    "DATE CHECK \u2014 Wires read up to 03:30 UTC, Thursday 26 November 2026. "
    "Every story here happened, or was first reported, on 26 November in at "
    "least one time zone. Left out: KAFD tower hit (24 Nov) \u00b7 Ras Tanura "
    "Oct 27 claim \u00b7 Hormuz mines 16-17 Nov \u00b7 Peru 6.7 quake (20 Nov). "
    "Not yet decided: Brent's Thursday close \u00b7 Gukesh-Sindarov Game 3 "
    "\u00b7 IPL shortlist \u00b7 EU budget deal. Photos: Wikimedia Commons "
    "(file photos); scenes and map drawn in code. PRESS TIME 03:30 UTC."
)

# lon/lat polygons for the schematic world map (hand-drawn, approximate)
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-80, 32), (-90, 21), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-145, 60), (-168, 66)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-55, -35),
     (-65, -45), (-70, -55), (-75, -40), (-80, -20), (-80, 10)],
    [(-18, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (48, 11), (42, 0), (40, -15), (35, -25), (28, -35),
     (18, -35), (12, -18), (8, 4), (-8, 4), (-18, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 60), (28, 62), (30, 70), (40, 68), (45, 60),
     (40, 50), (35, 45), (28, 40), (23, 36), (19, 40), (12, 44), (8, 44),
     (3, 42), (-2, 37), (-10, 36)],
    [(30, 70), (40, 68), (55, 72), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (160, 66), (162, 60), (158, 52), (142, 50), (140, 40),
     (130, 35), (127, 33), (122, 30), (120, 25), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (85, 20), (80, 15), (75, 10), (72, 20),
     (66, 25), (60, 25), (55, 26), (50, 29), (48, 30), (44, 29), (40, 35),
     (35, 36), (30, 36), (28, 40), (30, 45), (30, 55), (30, 70)],
    [(113, -22), (114, -30), (115, -35), (125, -32), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (136, -12), (132, -11), (126, -14), (122, -17), (118, -20),
     (113, -22)],
]
# story number -> (lon, lat) for map pins 1-13
PINS = {
    1: (50.1, 26.6), 2: (56.5, 26.5), 3: (34.5, 31.5), 4: (50.1, 53.2),
    5: (46.7, 24.6), 6: (116.4, 39.9), 7: (160.0, -9.5), 8: (90.4, 23.8),
    9: (-74.0, 4.7), 10: (-47.9, -15.8), 11: (-66.9, 10.5),
    12: (-77.0, 38.9), 13: (34.0, 11.0),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def rect(self, x, y, w, h, c):
        self.hline(x, y, w, c)
        self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c)
        self.vline(x + w - 1, y, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_polygon(self, pts, c):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa, xb = int(xs[k]), int(xs[k + 1])
                self.fill_rect(xa, y, max(0, xb - xa), 1, c)

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def blit_photo(self, photo, x, y):
        pw, ph, data = photo
        for yy in range(ph):
            sy = y + yy
            if sy < 0 or sy >= self.h:
                continue
            src = yy * pw * 3
            dst = self._idx(max(0, x), sy)
            row = data[src:src + pw * 3]
            self.px[dst:dst + pw * 3] = row

    def blit_glyph(self, strip, sw, gx, gy, gw, gh, x, y, c):
        for yy in range(gh):
            ty = y + yy
            if ty < 0 or ty >= self.h:
                continue
            for xx in range(gw):
                a = strip[(gy + yy) * sw + gx + xx]
                if a == 0:
                    continue
                tx = x + xx
                if tx < 0 or tx >= self.w:
                    continue
                i = self._idx(tx, ty)
                if a == 255:
                    self.px[i], self.px[i + 1], self.px[i + 2] = c
                else:
                    self.px[i] = (self.px[i] * (255 - a) + c[0] * a) // 255
                    self.px[i + 1] = (self.px[i + 1] * (255 - a) + c[1] * a) // 255
                    self.px[i + 2] = (self.px[i + 2] * (255 - a) + c[2] * a) // 255


# ---------------------------------------------------------------- fonts
class Font:
    def __init__(self, spec, strip):
        self.size = spec["size"]
        self.ascent = spec["ascent"]
        self.descent = spec["descent"]
        self.w = spec["w"]
        self.h = spec["h"]
        self.glyphs = spec["glyphs"]
        self.strip = strip
        self.line_h = self.ascent + self.descent + 2

    def width(self, text):
        total = 0
        for ch in text:
            g = self.glyphs.get(ch)
            total += g[4] if g else self.glyphs[" "][4]
        return total

    def draw(self, cv, x, y_top, text, color):
        pen = x
        for ch in text:
            g = self.glyphs.get(ch)
            if g is None:
                g = self.glyphs[" "]
                pen += g[4]
                continue
            gx, gy, gw, gh, adv, dx, dy = g
            if gw > 0 and gh > 0:
                cv.blit_glyph(self.strip, self.w, gx, gy, gw, gh,
                              pen + dx, y_top + dy, color)
            pen += adv
        return pen

    def wrap(self, text, max_w):
        lines, cur = [], ""
        for word in text.split(" "):
            trial = (cur + " " + word).strip()
            if self.width(trial) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- assets
def load_assets():
    with open(os.path.join(ASSETS, "manifest.json")) as f:
        manifest = json.load(f)
    photos = {}
    for name, (w, h) in manifest["photos"].items():
        with gzip.open(os.path.join(ASSETS, "photo_%s.gz" % name), "rb") as f:
            photos[name] = (w, h, f.read())
    fonts = {}
    for key, spec in manifest["fonts"].items():
        with gzip.open(os.path.join(ASSETS, "font_%s.gz" % key), "rb") as f:
            fonts[key] = Font(spec, f.read())
    return photos, fonts


# ---------------------------------------------------------------- icons
def draw_icon(cv, kind, x, y, w, h):
    """Small schematic drawing for a mid-grid story. Pure geometry."""
    cv.fill_rect(x, y, w, h, ICONBG)
    sky = (178, 205, 224)
    if kind == "tower":
        cv.fill_rect(x, y, w, h, sky)
        cv.fill_rect(x + w // 2 - 14, y + 6, 28, h - 6, (30, 58, 95))
        for wy in range(y + 10, y + h - 4, 6):
            cv.fill_rect(x + w // 2 - 10, wy, 5, 3, (220, 225, 235))
            cv.fill_rect(x + w // 2 + 5, wy, 5, 3, (220, 225, 235))
        cv.fill_rect(x + w // 2 - 1, y + 1, 2, 6, RED)
        cv.fill_rect(x + w // 2 + 1, y + 1, 8, 4, RED)
    elif kind == "rocket":
        cv.fill_rect(x, y, w, h, (24, 24, 48))
        for i in range(14):
            cv.set(x + 8 + i * 3, y + 4 + (i % 3), WHITE)
            cv.set(x + w - 12 - i * 2, y + h - 6 - (i % 2), WHITE)
        cx = x + w // 2
        cv.fill_polygon([(cx - 6, y + h - 8), (cx + 6, y + h - 8),
                         (cx + 4, y + 12), (cx, y + 4), (cx - 4, y + 12)],
                        (235, 235, 235))
        cv.fill_polygon([(cx - 6, y + h - 8), (cx - 12, y + h - 2),
                         (cx - 6, y + h - 12)], (185, 28, 28))
        cv.fill_polygon([(cx + 6, y + h - 8), (cx + 12, y + h - 2),
                         (cx + 6, y + h - 12)], (185, 28, 28))
        cv.fill_polygon([(cx - 3, y + h - 8), (cx + 3, y + h - 8),
                         (cx, y + h - 1)], (255, 150, 40))
        cv.fill_circle(cx, y + 14, 2, (30, 58, 138))
    elif kind == "flags":
        cv.fill_rect(x, y, w, h, sky)
        cv.fill_rect(x + 8, y + 5, 30, 20, (0, 47, 108))
        cv.fill_rect(x + 8, y + 5, 30, 4, (200, 16, 46))
        cv.fill_rect(x + 8, y + 21, 30, 4, (200, 16, 46))
        cv.set(x + 14, y + 12, WHITE)
        cv.set(x + 22, y + 16, WHITE)
        cv.fill_rect(x + w - 40, y + 8, 30, 20, (0, 122, 94))
        cv.fill_rect(x + w - 40, y + 8, 30, 7, (0, 87, 184))
        cv.fill_circle(x + w - 25, y + 21, 3, (252, 209, 22))
        cv.line(x + 38, y + 5, x + 38, y + h - 3, (90, 90, 90))
        cv.line(x + w - 40, y + 8, x + w - 40, y + h - 3, (90, 90, 90))
    elif kind == "shirt":
        cv.fill_rect(x, y, w, h, (222, 232, 222))
        cx = x + w // 2
        cv.fill_polygon([(cx - 12, y + 5), (cx + 12, y + 5),
                         (cx + 22, y + 12), (cx + 16, y + 18),
                         (cx + 12, y + 14), (cx + 12, y + h - 5),
                         (cx - 12, y + h - 5), (cx - 12, y + 14),
                         (cx - 16, y + 18), (cx - 22, y + 12)],
                        (0, 122, 94))
        cv.fill_polygon([(cx - 12, y + 5), (cx + 12, y + 5),
                         (cx + 6, y + 11), (cx - 6, y + 11)], (222, 232, 222))
    elif kind == "dove":
        cv.fill_rect(x, y, w, h, sky)
        cx = x + w // 2
        cv.fill_polygon([(cx - 20, y + 16), (cx + 6, y + 10),
                         (cx + 14, y + 16), (cx + 2, y + 24),
                         (cx - 14, y + 24)], WHITE)
        cv.fill_circle(cx + 12, y + 12, 4, WHITE)
        cv.fill_polygon([(cx + 15, y + 11), (cx + 20, y + 13),
                         (cx + 15, y + 14)], (255, 150, 40))
        cv.set(cx + 13, y + 11, BLACK)
        cv.fill_polygon([(cx - 20, y + 16), (cx - 28, y + 12),
                         (cx - 26, y + 20)], WHITE)
        cv.fill_polygon([(cx - 2, y + 14), (cx + 8, y + 6),
                         (cx + 10, y + 14)], (200, 210, 220))
        cv.line(cx - 6, y + h - 6, cx + 14, y + h - 8, (34, 120, 34))
        cv.fill_circle(cx - 2, y + h - 8, 2, (34, 120, 34))
        cv.fill_circle(cx + 8, y + h - 7, 2, (34, 120, 34))
    elif kind == "derrick":
        cv.fill_rect(x, y, w, h, (240, 224, 180))
        cx = x + w // 2
        cv.line(cx - 10, y + h - 3, cx - 2, y + 5, (40, 40, 40))
        cv.line(cx + 10, y + h - 3, cx + 2, y + 5, (40, 40, 40))
        cv.line(cx - 8, y + h - 10, cx + 8, y + h - 10, (40, 40, 40))
        cv.line(cx - 6, y + h - 18, cx + 6, y + h - 18, (40, 40, 40))
        cv.fill_rect(cx - 2, y + 2, 4, 5, (40, 40, 40))
        cv.fill_polygon([(cx + 14, y + 4), (cx + 18, y + 10),
                         (cx + 10, y + 10)], (255, 120, 30))
        cv.fill_rect(x + 4, y + h - 6, w - 8, 3, (120, 90, 50))
    elif kind == "bank":
        cv.fill_rect(x, y, w, h, (232, 228, 214))
        cx = x + w // 2
        cv.fill_polygon([(cx - 22, y + 8), (cx + 22, y + 8), (cx, y + 2)],
                        (90, 90, 90))
        for dx in (-16, -6, 4, 14):
            cv.fill_rect(cx + dx, y + 10, 4, h - 16, (90, 90, 90))
        cv.fill_rect(cx - 24, y + h - 6, 48, 3, (90, 90, 90))
        cv.fill_circle(cx, y + 5, 2, (185, 28, 28))
    elif kind == "chart":
        cv.fill_rect(x, y, w, h, WHITE)
        cv.line(x + 6, y + h - 5, x + w - 6, y + h - 5, (120, 120, 120))
        cv.line(x + 6, y + 4, x + 6, y + h - 5, (120, 120, 120))
        bars = [8, 13, 18, 25]
        for i, bh in enumerate(bars):
            cv.fill_rect(x + 12 + i * 11, y + h - 5 - bh, 7, bh,
                         (30, 58, 138))
        cv.line(x + 12, y + h - 14, x + w - 10, y + 6, RED)
        cv.fill_polygon([(x + w - 10, y + 6), (x + w - 16, y + 6),
                         (x + w - 10, y + 12)], RED)
    elif kind == "drone":
        cv.fill_rect(x, y, w, h, sky)
        cx, cy = x + w // 2, y + h // 2
        cv.line(cx - 14, cy - 8, cx + 14, cy + 8, (60, 60, 60))
        cv.line(cx - 14, cy + 8, cx + 14, cy - 8, (60, 60, 60))
        cv.fill_rect(cx - 7, cy - 4, 14, 8, (40, 40, 40))
        for dx, dy in ((-14, -8), (14, -8), (-14, 8), (14, 8)):
            cv.fill_rect(cx + dx - 6, cy + dy - 2, 12, 3, (120, 120, 120))
            cv.fill_circle(cx + dx, cy + dy, 2, (40, 40, 40))


# ---------------------------------------------------------------- png
def write_png(path, cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- layout
def draw_caption(cv, fonts, x, y, w, text):
    cv.fill_rect(x, y, w, 14, BLACK)
    fonts["tiny"].draw(cv, x + 4, y + 2, text, WHITE)


def draw_lead(cv, photos, fonts, x, y, w, item, photo_name):
    pw, ph, _ = photos[photo_name]
    cv.blit_photo(photos[photo_name], x, y)
    draw_caption(cv, fonts, x, y + ph, pw, item["caption"])
    tx = x + pw + 16
    tw = x + w - tx
    ty = y
    fonts["tag"].draw(cv, tx, ty, item["tag"], RED)
    ty += fonts["tag"].line_h + 4
    for line in fonts["h1"].wrap(item["head"], tw):
        fonts["h1"].draw(cv, tx, ty, line, INK)
        ty += fonts["h1"].line_h
    ty += 6
    for line in fonts["body"].wrap(item["body"], tw):
        fonts["body"].draw(cv, tx, ty, line, INK)
        ty += fonts["body"].line_h
    return y + ph + 14


def draw_second(cv, photos, fonts, x, y, w, item, photo_name):
    pw, ph, _ = photos[photo_name]
    cv.blit_photo(photos[photo_name], x, y)
    draw_caption(cv, fonts, x, y + ph, pw, item["caption"])
    ty = y + ph + 14 + 3
    fonts["tag"].draw(cv, x, ty, item["tag"], RED)
    ty += fonts["tag"].line_h + 3
    for line in fonts["h2"].wrap(item["head"], w):
        fonts["h2"].draw(cv, x, ty, line, INK)
        ty += fonts["h2"].line_h
    ty += 3
    for line in fonts["body"].wrap(item["body"], w):
        fonts["body"].draw(cv, x, ty, line, INK)
        ty += fonts["body"].line_h
    return ty


def draw_mid(cv, photos, fonts, x, y, w, num, tag, head, kind):
    icon_h = 24
    if kind == "photo":
        cv.blit_photo(photos["samara"], x, y)
    else:
        draw_icon(cv, kind, x, y, w, icon_h)
    ty = y + icon_h + 4
    fonts["tinyb"].draw(cv, x, ty, "%d \u00b7 %s" % (num, tag), RED)
    ty += fonts["tinyb"].line_h + 1
    for line in fonts["h3"].wrap(head, w):
        fonts["h3"].draw(cv, x, ty, line, INK)
        ty += fonts["h3"].line_h
    return ty


def draw_map(cv, fonts, x, y, w, h):
    cv.fill_rect(x, y, w, h, SEA)
    cv.rect(x, y, w, h, LANDBORDER)

    def proj(lon, lat):
        return (x + int((lon + 170) / 360.0 * w),
                y + int((75 - lat) / 130.0 * h))

    for poly in CONTINENTS:
        cv.fill_polygon([proj(lon, lat) for lon, lat in poly], LAND)
    for num, (lon, lat) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        cv.fill_circle(px, py, 9, RED)
        f = fonts["tinyb"]
        label = str(num)
        lw = f.width(label)
        f.draw(cv, px - lw // 2, py - 5, label, WHITE)


def main():
    photos, fonts = load_assets()
    cv = Canvas(W, H, PAPER)
    mx = 16
    cw = W - 2 * mx  # 992

    # ---- masthead
    f = fonts["mast"]
    y = 6
    f.draw(cv, mx + (cw - f.width(MASTHEAD)) // 2, y, MASTHEAD, INK)
    y += f.line_h + 2
    cv.fill_rect(mx, y, cw, 3, RED)
    y += 4
    f = fonts["date"]
    f.draw(cv, mx + (cw - f.width(DATELINE)) // 2, y, DATELINE, RED)
    y += f.line_h + 1
    f = fonts["tag"]
    f.draw(cv, mx + (cw - f.width(SUBLINE)) // 2, y, SUBLINE, BLUE)
    y += f.line_h + 3
    cv.fill_rect(mx, y, cw, 2, INK)
    y += 4

    # ---- stat bar (8 numbers)
    cell = cw // 8
    for i, (num, label) in enumerate(STATS):
        cx0 = mx + i * cell
        f = fonts["stat"]
        f.draw(cv, cx0 + (cell - f.width(num)) // 2, y, num, RED)
        f2 = fonts["small"]
        f2.draw(cv, cx0 + (cell - f2.width(label)) // 2,
                y + f.line_h + 1, label, INK)
        if i:
            cv.vline(cx0, y + 2, f.line_h + f2.line_h, RULE)
    y += fonts["stat"].line_h + fonts["small"].line_h + 4
    cv.fill_rect(mx, y, cw, 1, RULE)
    y += 3

    # ---- UTC strip
    f = fonts["small"]
    f.draw(cv, mx, y, UTC_STRIP, INK)
    y += f.line_h + 3
    cv.fill_rect(mx, y, cw, 1, RULE)
    y += 4

    # ---- region bar
    total = sum(c for _, c, _ in REGIONS)
    rx = mx
    rh = 20
    for name, count, color in REGIONS:
        rw = int(round(cw * count / total))
        cv.fill_rect(rx, y, rw, rh, color)
        label = "%s %d" % (name, count)
        f = fonts["tinyb"]
        f.draw(cv, rx + (rw - f.width(label)) // 2, y + 5, label, WHITE)
        rx += rw
    y += rh + 5

    # ---- lead row: big Ras Tanura photo left, headline right
    y = draw_lead(cv, photos, fonts, mx, y, cw, LEAD, "rastanura")
    y += 5

    # ---- second row: Hormuz photo + Gaza photo, text BELOW each photo
    col_w = (cw - 20) // 2
    end1 = draw_second(cv, photos, fonts, mx, y, col_w, HORMUZ, "hormuz")
    end2 = draw_second(cv, photos, fonts, mx + col_w + 20, y, col_w, GAZA, "gaza")
    y = max(end1, end2) + 3
    cv.fill_rect(mx, y, cw, 1, RULE)
    y += 4

    # ---- mid grid: 5 columns x 2 rows, icon on top, text below (never over)
    colw = (cw - 4 * 8) // 5
    row_y = y
    for row in range(2):
        max_end = row_y
        for col in range(5):
            idx = row * 5 + col
            num, tag, head, kind = MIDS[idx]
            end = draw_mid(cv, photos, fonts, mx + col * (colw + 8),
                           row_y, colw, num, tag, head, kind)
            max_end = max(max_end, end)
        row_y = max_end + 5
    y = row_y + 2

    # ---- map + ALSO list
    map_w = 400
    cv.fill_rect(mx, y - 2, cw, 1, RULE)
    hy = y + 2
    f = fonts["tag"]
    f.draw(cv, mx, hy, "THE WORLD IN ONE IMAGE", INK)
    f.draw(cv, mx + map_w + 16, hy, "ALSO TODAY \u2014 23 MORE STORIES",
           INK)
    hy += f.line_h + 2
    draw_map(cv, fonts, mx, hy, map_w, 120)
    ax = mx + map_w + 16
    aw = cw - map_w - 16
    acol = (aw - 16) // 2
    for i, (num, text) in enumerate(ALSO):
        col = 0 if i < 12 else 1
        row = i if i < 12 else i - 12
        lx = ax + col * (acol + 16)
        ly = hy + row * 10
        f = fonts["tinyb"]
        nlabel = "%d. " % num
        f.draw(cv, lx, ly, nlabel, RED)
        fonts["tiny"].draw(cv, lx + f.width(nlabel), ly, text, INK)
    y = hy + 120 + 5

    # ---- date check box
    cv.rect(mx, y, cw, 1024 - 4 - y, RED)
    f = fonts["tiny"]
    ty = y + 4
    for line in f.wrap(DATE_CHECK, cw - 16):
        f.draw(cv, mx + 8, ty, line, INK)
        ty += 13

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError:
        pass
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, cv)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
