#!/usr/bin/env python3
"""news-image-20261127 V-B "Ukraine Lead".

Draws a 1024x1024 JPEG front page summing up the world news of
Friday 27 November 2026. PIL + stdlib only, no network, fully
deterministic: two runs write byte-identical files.

Layout (top to bottom): date masthead, Ukraine lead panel (two
columns: grid warning + Savasleyka strike), a strip of five
secondary stories, footer repeating the date.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

NAVY = (11, 42, 91)
BLUE = (18, 58, 122)
YELLOW = (255, 215, 0)
RED = (210, 31, 31)
WHITE = (255, 255, 255)
INK = (17, 17, 17)
PALE = (216, 226, 242)
CARD_ALT = (242, 244, 247)
BORDER = (221, 221, 221)
DIVIDER = (70, 110, 180)


def load_font(bold, size):
    return ImageFont.truetype(BOLD if bold else REG, size)


def fit_font(draw, text, bold, max_w, start, minimum=12):
    """Largest font size (<= start) at which text fits max_w."""
    size = start
    while size > minimum:
        f = load_font(bold, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return load_font(bold, minimum)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, line_h):
    for i, line in enumerate(lines):
        draw.text((x, y + i * line_h), line, font=fnt, fill=fill)
    return y + len(lines) * line_h


def main():
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)

    # ---- Masthead: date banner ----
    d.rectangle([0, 0, W, 128], fill=NAVY)
    title = "FRIDAY 27 NOVEMBER 2026"
    tf = fit_font(d, title, True, 944, 64)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 20), title, font=tf, fill=WHITE)
    d.rectangle([40, 96, 984, 100], fill=YELLOW)
    sub = "THE WORLD TODAY — ONE DAY IN ONE IMAGE"
    sf = load_font(False, 20)
    sw = d.textlength(sub, font=sf)
    d.text(((W - sw) / 2, 104), sub, font=sf, fill=YELLOW)

    # ---- Lead panel: Ukraine ----
    d.rectangle([0, 128, W, 556], fill=BLUE)
    kick = "UKRAINE — LEAD STORY"
    kf = load_font(True, 24)
    kw = d.textlength(kick, font=kf)
    d.rectangle([40, 146, 40 + kw + 28, 182], fill=RED)
    d.text((54, 151), kick, font=kf, fill=WHITE)
    h1 = "KYIV WARNS: GRID ATTACK NEXT"
    h2 = "UKRAINE STRIKES DEEP"
    hf = fit_font(d, h1, True, 944, 46)
    d.text((40, 192), h1, font=hf, fill=WHITE)
    d.text((40, 242), h2, font=hf, fill=WHITE)

    # Left column: the grid warning
    d.text((40, 306), "THE WARNING", font=load_font(True, 20), fill=YELLOW)
    left_body = ("Zelenskyy warns Russia may launch a major new attack "
                 "on the power grid and essential services.")
    lb = load_font(False, 22)
    draw_lines(d, 40, 336, wrap(d, left_body, lb, 460), lb, WHITE, 29)

    # Right column: big 5 + Savasleyka strike
    d.text((540, 296), "5", font=load_font(True, 150), fill=YELLOW)
    d.text((672, 306), "AIRCRAFT DAMAGED",
           font=load_font(True, 20), fill=YELLOW)
    right_body = ("at Savasleyka air base, deep inside Russia — "
                  "3 MiG-31 Kinzhal carriers + 2 Su-34.")
    rb = load_font(False, 20)
    draw_lines(d, 672, 336, wrap(d, right_body, rb, 312), rb, WHITE, 26)

    # Bottom facts row
    d.rectangle([40, 458, 984, 460], fill=DIVIDER)
    facts = ("Trump + NATO chief Rutte (Florida) urge Russia not to widen "
             "the war  •  EU split over €45bn loan for Ukraine  •  "
             "North Korea pauses KN-23 missile shipments to Russia.")
    ff = load_font(False, 20)
    draw_lines(d, 40, 470, wrap(d, facts, ff, 944), ff, PALE, 26)

    # ---- Strip: five secondary stories ----
    cards = [
        ("STORM USA", (46, 111, 183),
         "Thanksgiving storm: 900,000+ lose power; Macy's 100th parade "
         "POSTPONED — moved to Sat 28 Nov; 1,700+ flights delayed."),
        ("CAIRO", (232, 114, 28),
         "Fuel tanker explodes on Cairo ring road — 31 KILLED."),
        ("BANGKOK", (193, 39, 45),
         "Blast at Bangchak refinery — 9 INJURED, all units shut."),
        ("GAZA", (90, 122, 42),
         "Ceasefire wobbles: Israeli strikes kill a Hamas official + 8 "
         "people; 1.4M face food shortages."),
        ("TRADE", (184, 134, 11),
         "Trump threatens new tariffs on China, India, EU — Dow tops "
         "50,000 for the first time."),
    ]
    y = 556
    for i, (label, accent, body) in enumerate(cards):
        bg = WHITE if i % 2 == 0 else CARD_ALT
        d.rectangle([0, y, W, y + 80], fill=bg)
        d.rectangle([0, y, 10, y + 80], fill=accent)
        d.text((26, y + 26), label, font=load_font(True, 24), fill=accent)
        bf = load_font(False, 20)
        lines = wrap(d, body, bf, 794)
        while len(lines) > 2 and bf.size > 16:
            bf = load_font(False, bf.size - 1)
            lines = wrap(d, body, bf, 794)
        block_h = len(lines) * 26
        draw_lines(d, 210, y + (80 - block_h) / 2, lines, bf, INK, 26)
        d.rectangle([0, y + 79, W, y + 80], fill=BORDER)
        y += 80

    # ---- Footer: date repeated ----
    d.rectangle([0, 956, W, H], fill=NAVY)
    d.text((40, 984), "FRIDAY 27 NOVEMBER 2026 — WORLD NEWS IN ONE IMAGE",
           font=load_font(True, 18), fill=WHITE)
    rt = "make.fun · news-image-20261127"
    rf = load_font(False, 16)
    rw = d.textlength(rt, font=rf)
    d.text((984 - rw, 986), rt, font=rf, fill=PALE)

    # Safety check: never write a mis-sized front page.
    if img.size != (W, H):
        raise SystemExit("refusing to save %r image, expected %dx%d"
                         % (img.size, W, H))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "JPEG", quality=90)
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print("wrote %s (%d bytes) sha256=%s"
          % (path, os.path.getsize(path), digest))


if __name__ == "__main__":
    main()
