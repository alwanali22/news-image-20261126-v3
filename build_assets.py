# SPDX-License-Identifier: MIT
"""Build-time asset generator for the news-image-20261126 v3 entry.

Reads the raw JPEG photos in ../work/raw_photos/ and the DejaVu fonts on this
machine, and writes BINARY assets only (assets/*.gz + assets/manifest.json).
No photo data is ever pasted into a .py file: main.py reads these binary
files at run time (stdlib gzip/json only) and draws the newspaper from them.

Run once, locally:  python3 build_assets.py
"""
import gzip
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "..", "work")
RAW = os.path.join(WORK, "raw_photos")
ASSETS = os.path.join(HERE, "assets")

# (source file, output name, target width, target height, focus-y fraction,
#  optional pre-crop as fractions (left, top, right, bottom) of the source)
PHOTOS = [
    ("rastanura.jpg", "rastanura", 460, 160, 0.42, None),
    ("hormuz.jpg", "hormuz", 486, 74, 0.50, (0.0, 0.30, 1.0, 0.62)),
    ("gaza.jpg", "gaza", 486, 74, 0.35, None),
    ("refinery.jpg", "samara", 192, 24, 0.50, None),
]

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
# key -> (font file, pixel size)
FONTS = {
    "mast": ("DejaVuSerif-Bold.ttf", 54),
    "date": ("DejaVuSerif-Bold.ttf", 28),
    "stat": ("DejaVuSans-Bold.ttf", 26),
    "h1": ("DejaVuSerif-Bold.ttf", 24),
    "h2": ("DejaVuSerif-Bold.ttf", 20),
    "h3": ("DejaVuSerif-Bold.ttf", 15),
    "body": ("DejaVuSans.ttf", 13),
    "tag": ("DejaVuSans-Bold.ttf", 12),
    "small": ("DejaVuSans.ttf", 11),
    "tiny": ("DejaVuSans.ttf", 10),
    "tinyb": ("DejaVuSans-Bold.ttf", 10),
}

CHARSET = "".join(chr(c) for c in range(32, 127)) + "\u2014\u00b7\u2019\u2018\u201c\u201d\u00d7\u00b0"


def build_photo(src, name, tw, th, focus_y, precrop):
    im = Image.open(os.path.join(RAW, src)).convert("RGB")
    if precrop:
        w, h = im.size
        im = im.crop((int(w * precrop[0]), int(h * precrop[1]),
                      int(w * precrop[2]), int(h * precrop[3])))
    # Scale so the target box is fully covered, then centre-crop on focus_y.
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    im = im.resize((max(1, round(sw * scale)), max(1, round(sh * scale))),
                   Image.LANCZOS)
    w, h = im.size
    x0 = max(0, (w - tw) // 2)
    cy = int(h * focus_y)
    y0 = min(max(0, cy - th // 2), h - th)
    im = im.crop((x0, y0, x0 + tw, y0 + th))
    raw = im.tobytes()
    with gzip.open(os.path.join(ASSETS, "photo_%s.gz" % name), "wb",
                   compresslevel=9) as f:
        f.write(raw)
    print("photo %-10s %dx%d  %d bytes gz" %
          (name, tw, th, os.path.getsize(
              os.path.join(ASSETS, "photo_%s.gz" % name))))
    return [tw, th]


def build_font(key, fname, size):
    font = ImageFont.truetype(os.path.join(FONT_DIR, fname), size)
    ascent, descent = font.getmetrics()
    glyphs = {}
    tiles = []
    for ch in CHARSET:
        try:
            bbox = font.getbbox(ch, anchor="la")
        except Exception:
            continue
        x0, y0, x1, y1 = bbox
        gw, gh = max(0, x1 - x0), max(0, y1 - y0)
        adv = int(round(font.getlength(ch)))
        if gw > 0 and gh > 0:
            tile = Image.new("L", (gw, gh), 0)
            d = ImageDraw.Draw(tile)
            d.text((-x0, -y0), ch, font=font, fill=255, anchor="la")
            tiles.append((ch, tile))
        glyphs[ch] = [0, 0, gw, gh, adv, x0, y0]
    gap = 2
    strip_h = max((t.height for _, t in tiles), default=1)
    strip_w = sum(t.width + gap for _, t in tiles)
    strip = Image.new("L", (strip_w, strip_h), 0)
    x = 0
    for ch, tile in tiles:
        strip.paste(tile, (x, 0))
        glyphs[ch][0] = x
        x += tile.width + gap
    with gzip.open(os.path.join(ASSETS, "font_%s.gz" % key), "wb",
                   compresslevel=9) as f:
        f.write(strip.tobytes())
    print("font %-6s %s %dpx  strip %dx%d  %d bytes gz" %
          (key, fname, size, strip_w, strip_h, os.path.getsize(
              os.path.join(ASSETS, "font_%s.gz" % key))))
    return {"size": size, "ascent": ascent, "descent": descent,
            "w": strip_w, "h": strip_h, "glyphs": glyphs}


def main():
    os.makedirs(ASSETS, exist_ok=True)
    manifest = {"photos": {}, "fonts": {}}
    for src, name, tw, th, fy, pre in PHOTOS:
        manifest["photos"][name] = build_photo(src, name, tw, th, fy, pre)
    for key, (fname, size) in FONTS.items():
        manifest["fonts"][key] = build_font(key, fname, size)
    with open(os.path.join(ASSETS, "manifest.json"), "w") as f:
        json.dump(manifest, f, separators=(",", ":"))
    print("wrote assets/manifest.json")


if __name__ == "__main__":
    main()
