#!/usr/bin/env python3
"""
Generate studio-grade 2x-supersampled Chrome Web Store Listing Assets for Word Marker:
- screenshot-1-highlights.png (1280x800): Live IELTS Reading highlights + Hover Tooltip
- screenshot-2-svo-panel.png  (1280x800): Sentence-by-sentence S-V-O Breakdown & IELTS Tip
- screenshot-3-popup-ui.png   (1280x800): Clean Popup Control Center + On-Demand Toggle
- screenshot-4-setup.png      (1280x800): Simple 2-Field Setup (Name + Own Free Gemini Key)
- promo-small-440x280.png     (440x280) : Small Promo Tile
- promo-marquee-1400x560.png  (1400x560): Marquee Promo Tile
"""

import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = "/Users/kazirayhan/Desktop/Personal/github@kazirayhann/word marker/store-assets"
os.makedirs(OUT_DIR, exist_ok=True)

SCALE = 2

THEME = {
    "bg": (248, 250, 252),
    "surface": (255, 255, 255),
    "surface_alt": (241, 245, 249),
    "border": (226, 232, 240),
    "primary": (37, 99, 235),
    "primary_soft": (219, 234, 254),
    "emerald": (16, 185, 129),
    "emerald_soft": (209, 250, 229),
    "rose": (225, 29, 72),
    "rose_soft": (255, 228, 230),
    "text": (15, 23, 42),
    "muted": (71, 85, 105),
    "subtle": (100, 116, 139),
    "dark": (15, 23, 42),
}

CATS = {
    "subject":     {"bg": (219, 234, 254), "border": (37, 99, 235),  "text": (30, 58, 138),  "label": "Subject"},
    "verb":        {"bg": (255, 228, 230), "border": (225, 29, 72),  "text": (136, 19, 55),  "label": "Verb"},
    "object":      {"bg": (209, 250, 229), "border": (5, 150, 105),  "text": (6, 78, 59),    "label": "Object"},
    "adjective":   {"bg": (254, 243, 199), "border": (217, 119, 6),  "text": (120, 53, 15),  "label": "Adjective"},
    "adverb":      {"bg": (243, 232, 255), "border": (147, 51, 234), "text": (88, 28, 135),  "label": "Adverb"},
    "preposition": {"bg": (207, 250, 254), "border": (8, 145, 178),  "text": (22, 78, 99),   "label": "Preposition"},
    "conjunction": {"bg": (255, 237, 213), "border": (234, 88, 12),  "text": (124, 45, 18),  "label": "Connector"},
    "clause":      {"bg": (224, 231, 255), "border": (79, 70, 229),  "text": (49, 46, 129),  "label": "Clause"},
}


def font(size_1x, bold=False, mono=False):
    sz = int(size_1x * SCALE)
    if mono:
        cands = [("/System/Library/Fonts/SFNSMono.ttf", 0), ("/System/Library/Fonts/Menlo.ttc", 0)]
    elif bold:
        cands = [("/System/Library/Fonts/HelveticaNeue.ttc", 1), ("/System/Library/Fonts/SFNS.ttf", 0)]
    else:
        cands = [("/System/Library/Fonts/HelveticaNeue.ttc", 0), ("/System/Library/Fonts/SFNS.ttf", 0)]
    for path, idx in cands:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, sz, index=idx)
            except Exception:
                pass
    return ImageFont.load_default()


def make_mesh_bg(w_1x, h_1x, dark=False):
    W, H = w_1x * SCALE, h_1x * SCALE
    gw, gh = max(64, W // 6), max(64, H // 6)
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    xn, yn = xx / gw, yy / gh

    bg = np.zeros((gh, gw, 3), dtype=np.float32)
    if dark:
        bg[..., 0], bg[..., 1], bg[..., 2] = (11, 17, 32)
        orbs = [
            (np.exp(-(((xn - 0.16) ** 2) / 0.14 + ((yn - 0.20) ** 2) / 0.14)) * 0.35, (37, 99, 235)),
            (np.exp(-(((xn - 0.86) ** 2) / 0.16 + ((yn - 0.80) ** 2) / 0.16)) * 0.28, (16, 185, 129)),
            (np.exp(-(((xn - 0.78) ** 2) / 0.12 + ((yn - 0.22) ** 2) / 0.12)) * 0.20, (225, 29, 72)),
        ]
    else:
        bg[..., 0], bg[..., 1], bg[..., 2] = THEME["bg"]
        orbs = [
            (np.exp(-(((xn - 0.12) ** 2) / 0.15 + ((yn - 0.18) ** 2) / 0.14)) * 0.36, (191, 219, 254)),
            (np.exp(-(((xn - 0.88) ** 2) / 0.18 + ((yn - 0.85) ** 2) / 0.16)) * 0.30, (167, 243, 208)),
            (np.exp(-(((xn - 0.85) ** 2) / 0.14 + ((yn - 0.22) ** 2) / 0.12)) * 0.22, (224, 231, 255)),
        ]

    for weight, col in orbs:
        w3 = weight[..., None]
        bg = bg * (1.0 - w3) + np.array(col, dtype=np.float32) * w3

    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").resize((W, H), Image.Resampling.BICUBIC).convert("RGBA")
    dot_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot_layer)
    step = 48 * SCALE
    dot_col = (255, 255, 255, 18) if dark else (15, 23, 42, 13)
    for gy in range(step // 2, H, step):
        for gx in range(step // 2, W, step):
            dd.ellipse((gx - 2, gy - 2, gx + 2, gy + 2), fill=dot_col)
    img.alpha_composite(dot_layer)
    return img


def draw_card(img, x, y, w, h, radius, fill, border=None, shadow=1.0):
    x, y, w, h, r = int(x * SCALE), int(y * SCALE), int(w * SCALE), int(h * SCALE), int(radius * SCALE)
    pad = int(60 * SCALE)
    layer = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    if shadow > 0:
        sh1 = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(sh1).rounded_rectangle((pad, pad + 18 * SCALE, pad + w, pad + h + 18 * SCALE), radius=r, fill=(15, 23, 42, int(26 * shadow)))
        sh1 = sh1.filter(ImageFilter.GaussianBlur(24 * SCALE))
        layer.alpha_composite(sh1)
        sh2 = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(sh2).rounded_rectangle((pad, pad + 5 * SCALE, pad + w, pad + h + 5 * SCALE), radius=r, fill=(15, 23, 42, int(20 * shadow)))
        sh2 = sh2.filter(ImageFilter.GaussianBlur(6 * SCALE))
        layer.alpha_composite(sh2)
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=r, fill=(*fill, 255) if len(fill) == 3 else fill, outline=(*border, 255) if border and len(border) == 3 else border, width=SCALE if border else 0)
    img.alpha_composite(layer, (x - pad, y - pad))


def draw_logo(img, x, y, size):
    x, y, s = int(x * SCALE), int(y * SCALE), int(size * SCALE)
    rad = int(s * 0.24)
    layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=rad, fill=(15, 23, 42, 255))
    d.rounded_rectangle((SCALE, SCALE, s - SCALE - 1, s - SCALE - 1), radius=rad - SCALE, outline=(99, 102, 241, 140), width=SCALE)
    d.rounded_rectangle((int(s * 0.20), int(s * 0.24), int(s * 0.80), int(s * 0.37)), radius=int(s * 0.065), fill=(96, 165, 250, 255))
    d.rounded_rectangle((int(s * 0.20), int(s * 0.435), int(s * 0.66), int(s * 0.565)), radius=int(s * 0.065), fill=(251, 113, 133, 255))
    d.rounded_rectangle((int(s * 0.20), int(s * 0.63), int(s * 0.77), int(s * 0.76)), radius=int(s * 0.065), fill=(52, 211, 153, 255))
    img.alpha_composite(layer, (x, y))


def draw_browser_frame(img, x, y, w, h, url="ielts-practice.org/academic-reading"):
    draw_card(img, x, y, w, h, 18, THEME["surface"], THEME["border"], shadow=1.1)
    d = ImageDraw.Draw(img)
    X, Y, W, H = x * SCALE, y * SCALE, w * SCALE, h * SCALE
    bh = 52 * SCALE
    d.rounded_rectangle((X, Y, X + W, Y + bh), radius=18 * SCALE, fill=THEME["surface_alt"])
    d.rectangle((X, Y + 32 * SCALE, X + W, Y + bh), fill=THEME["surface_alt"])
    d.line((X, Y + bh, X + W, Y + bh), fill=THEME["border"], width=SCALE)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        dx = X + (20 + i * 22) * SCALE
        dy = Y + 20 * SCALE
        d.ellipse((dx, dy, dx + 13 * SCALE, dy + 13 * SCALE), fill=col)
    d.rounded_rectangle((X + 98 * SCALE, Y + 12 * SCALE, X + W - 74 * SCALE, Y + 40 * SCALE), radius=8 * SCALE, fill=THEME["surface"], outline=THEME["border"], width=SCALE)
    d.text((X + 114 * SCALE, Y + 18 * SCALE), url, font=font(14, mono=True), fill=THEME["subtle"])
    draw_logo(img, x + w - 52, y + 12, 28)


def draw_highlighted_passage(img, x, y, max_w, tokens, f_size=22, line_h=44):
    d = ImageDraw.Draw(img)
    f = font(f_size)
    cx, cy = x * SCALE, y * SCALE
    mw = max_w * SCALE
    lh = line_h * SCALE
    boxes = {}
    for txt, cat in tokens:
        tw = int(d.textlength(txt, font=f))
        px = 7 * SCALE if cat else 0
        bw = tw + px * 2
        if txt.strip() and cx + bw > x * SCALE + mw:
            cx = x * SCALE
            cy += lh
        if not txt.strip() and cx == x * SCALE:
            continue
        if cat:
            c = CATS[cat]
            d.rounded_rectangle((cx, cy - 4 * SCALE, cx + bw, cy + (f_size + 10) * SCALE), radius=7 * SCALE, fill=c["bg"])
            d.rectangle((cx + 3 * SCALE, cy + (f_size + 7) * SCALE, cx + bw - 3 * SCALE, cy + (f_size + 11) * SCALE), fill=c["border"])
            d.text((cx + px, cy), txt, font=f, fill=c["text"])
            boxes[txt] = (cx // SCALE, cy // SCALE, bw // SCALE, (f_size + 14))
        else:
            d.text((cx, cy), txt, font=f, fill=THEME["text"])
        cx += bw
    return boxes


def save_asset(img, filename, w_1x, h_1x):
    out = img.convert("RGB").resize((w_1x, h_1x), Image.Resampling.LANCZOS)
    path = os.path.join(OUT_DIR, filename)
    out.save(path, "PNG", optimize=True)
    print(f"Saved {filename} ({w_1x}x{h_1x})")


# ------------------------------------------------------------------
# SCREENSHOT 1: Highlighted IELTS Passage + Hover Tooltip (1280x800)
# ------------------------------------------------------------------
def make_screenshot_1():
    img = make_mesh_bg(1280, 800)
    d = ImageDraw.Draw(img)

    # Left marketing column
    draw_logo(img, 58, 66, 46)
    d.text((118 * SCALE, 76 * SCALE), "Word Marker", font=font(24, bold=True), fill=THEME["text"])

    d.text((58 * SCALE, 168 * SCALE), "Spot Subject,", font=font(46, bold=True), fill=THEME["text"])
    d.text((58 * SCALE, 224 * SCALE), "Verb & Object", font=font(46, bold=True), fill=THEME["primary"])
    d.text((58 * SCALE, 280 * SCALE), "in one click.", font=font(46, bold=True), fill=THEME["text"])

    d.text((58 * SCALE, 366 * SCALE), "Highlight any IELTS sentence on", font=font(20), fill=THEME["muted"])
    d.text((58 * SCALE, 396 * SCALE), "any website and hover for clear,", font=font(20), fill=THEME["muted"])
    d.text((58 * SCALE, 426 * SCALE), "plain-English grammar notes.", font=font(20), fill=THEME["muted"])

    # Color Legend Chips on left
    chip_cats = ["subject", "verb", "object", "adjective", "adverb", "conjunction"]
    for i, cid in enumerate(chip_cats):
        r, col_i = divmod(i, 2)
        c = CATS[cid]
        cx, cy = 58 + col_i * 155, 500 + r * 54
        draw_card(img, cx, cy, 140, 40, 20, c["bg"], c["border"], shadow=0.35)
        d = ImageDraw.Draw(img)
        tw = d.textlength(c["label"], font=font(16, bold=True))
        d.text((cx * SCALE + (140 * SCALE - tw) / 2, (cy + 10) * SCALE), c["label"], font=font(16, bold=True), fill=c["text"])

    # Right Browser Mockup
    draw_browser_frame(img, 425, 68, 800, 664)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((462 * SCALE, 152 * SCALE, 668 * SCALE, 182 * SCALE), radius=7 * SCALE, fill=(238, 242, 255))
    d.text((476 * SCALE, 159 * SCALE), "IELTS ACADEMIC READING", font=font(13, bold=True), fill=(67, 56, 202))
    d.text((462 * SCALE, 198 * SCALE), "The Architecture of Urban Microclimates", font=font(26, bold=True), fill=THEME["text"])

    tokens = [
        ("Although", "conjunction"), (" ", None), ("modern", "adjective"), (" ", None),
        ("skyscrapers", "subject"), (" ", None), ("efficiently", "adverb"), (" ", None),
        ("accommodate", "verb"), (" ", None), ("growing urban populations", "object"), (", ", None),
        ("their glass facades", "subject"), (" ", None), ("significantly", "adverb"), (" ", None),
        ("amplify", "verb"), (" ", None), ("local surface temperatures", "object"), (" ", None),
        ("during", "preposition"), (" ", None), ("summer afternoons", "object"), (".", None),
    ]
    boxes = draw_highlighted_passage(img, 462, 256, 725, tokens, f_size=23, line_h=48)

    # Dark Hover Tooltip under "amplify"
    ax, ay, aw, ah = boxes["amplify"]
    tx, ty, tw, th = max(462, ax - 120), ay + ah + 14, 410, 146
    draw_card(img, tx, ty, tw, th, 14, THEME["dark"], (71, 85, 105), shadow=1.2)
    d = ImageDraw.Draw(img)
    vc = CATS["verb"]
    d.rounded_rectangle(((tx + 18) * SCALE, (ty + 16) * SCALE, (tx + 82) * SCALE, (ty + 42) * SCALE), radius=13 * SCALE, fill=vc["bg"])
    d.text(((tx + 31) * SCALE, (ty + 20) * SCALE), "Verb", font=font(14, bold=True), fill=vc["text"])
    d.text(((tx + 96) * SCALE, (ty + 20) * SCALE), "Main Action Verb", font=font(14, bold=True), fill=(203, 213, 225))
    d.text(((tx + 18) * SCALE, (ty + 58) * SCALE), '"amplify" is the core action — it tells you', font=font(15), fill=(241, 245, 249))
    d.text(((tx + 18) * SCALE, (ty + 82) * SCALE), "what the glass facades actually do here.", font=font(15), fill=(241, 245, 249))
    d.text(((tx + 18) * SCALE, (ty + 112) * SCALE), "Plain English  ·  Zero grammar jargon", font=font(13, mono=True), fill=(147, 197, 253))

    save_asset(img, "screenshot-1-highlights.png", 1280, 800)


# ------------------------------------------------------------------
# SCREENSHOT 2: Sentence S-V-O Breakdown + IELTS Tip (1280x800)
# ------------------------------------------------------------------
def make_screenshot_2():
    img = make_mesh_bg(1280, 800)
    d = ImageDraw.Draw(img)

    d.text((64 * SCALE, 70 * SCALE), "Clear S-V-O Breakdown", font=font(44, bold=True), fill=THEME["text"])
    d.text((64 * SCALE, 128 * SCALE), "Break complex IELTS Reading & Writing sentences into Subject, Verb, Object & exam tips.", font=font(20), fill=THEME["muted"])

    # Left: Highlighted Writing Task 2 Card
    draw_card(img, 64, 196, 560, 520, 20, THEME["surface"], THEME["border"], shadow=1.0)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((96 * SCALE, 228 * SCALE, 286 * SCALE, 258 * SCALE), radius=7 * SCALE, fill=(238, 242, 255))
    d.text((110 * SCALE, 235 * SCALE), "IELTS WRITING TASK 2", font=font(13, bold=True), fill=(67, 56, 202))
    d.text((96 * SCALE, 274 * SCALE), "Band 8 Complex Sentence", font=font(24, bold=True), fill=THEME["text"])

    t2 = [
        ("While", "conjunction"), (" ", None), ("rapid", "adjective"), (" ", None),
        ("technological automation", "subject"), (" ", None), ("has displaced", "verb"), (" ", None),
        ("certain routine jobs", "object"), (", ", None), ("it", "subject"), (" ", None),
        ("has simultaneously created", "verb"), (" ", None), ("specialized industries", "object"), (" ", None),
        ("that demand creative skills", "clause"), (".", None),
    ]
    draw_highlighted_passage(img, 96, 330, 495, t2, f_size=21, line_h=46)

    # Filter bar inside left card
    d = ImageDraw.Draw(img)
    d.line((96 * SCALE, 620 * SCALE, 592 * SCALE, 620 * SCALE), fill=THEME["border"], width=SCALE)
    d.text((96 * SCALE, 642 * SCALE), "Quick Filter:", font=font(15, bold=True), fill=THEME["subtle"])
    for idx, (lbl, active) in enumerate([("Only S+V+O", True), ("All 8 Tags", False), ("Clear Page", False)]):
        bx = 210 + idx * 124
        fill = THEME["primary"] if active else THEME["surface_alt"]
        tcol = (255, 255, 255) if active else THEME["text"]
        d.rounded_rectangle((bx * SCALE, 634 * SCALE, (bx + 112) * SCALE, 670 * SCALE), radius=18 * SCALE, fill=fill)
        tw = d.textlength(lbl, font=font(14, bold=True))
        d.text((bx * SCALE + (112 * SCALE - tw) / 2, 643 * SCALE), lbl, font=font(14, bold=True), fill=tcol)

    # Right: S-V-O Inspector Panel
    draw_card(img, 656, 196, 560, 520, 20, THEME["surface"], THEME["border"], shadow=1.15)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((656 * SCALE, 196 * SCALE, 1216 * SCALE, 260 * SCALE), radius=20 * SCALE, fill=THEME["dark"])
    d.rectangle((656 * SCALE, 236 * SCALE, 1216 * SCALE, 260 * SCALE), fill=THEME["dark"])
    d.text((686 * SCALE, 216 * SCALE), "Word Marker  ·  S-V-O Breakdown", font=font(20, bold=True), fill=(255, 255, 255))
    d.rounded_rectangle((1052 * SCALE, 212 * SCALE, 1192 * SCALE, 244 * SCALE), radius=16 * SCALE, fill=(6, 78, 59), outline=(52, 211, 153), width=SCALE)
    d.text((1070 * SCALE, 219 * SCALE), "Gemini Free", font=font(14, bold=True), fill=(167, 243, 208))

    rows = [
        ("Subject", "it (technological automation)", CATS["subject"]),
        ("Verb", "has simultaneously created", CATS["verb"]),
        ("Object", "specialized industries", CATS["object"]),
        ("Clause", "that demand creative skills", CATS["clause"]),
    ]
    ry = 292
    for lbl, val, col in rows:
        d.rounded_rectangle((686 * SCALE, ry * SCALE, 792 * SCALE, (ry + 38) * SCALE), radius=10 * SCALE, fill=col["bg"], outline=col["border"], width=SCALE)
        tw = d.textlength(lbl, font=font(15, bold=True))
        d.text((686 * SCALE + (106 * SCALE - tw) / 2, (ry + 9) * SCALE), lbl, font=font(15, bold=True), fill=col["text"])
        d.text((814 * SCALE, (ry + 6) * SCALE), val, font=font(20, bold=True), fill=THEME["text"])
        ry += 58

    # Tip box
    d.rounded_rectangle((686 * SCALE, 540 * SCALE, 1186 * SCALE, 678 * SCALE), radius=14 * SCALE, fill=THEME["bg"], outline=THEME["border"], width=SCALE)
    d.rounded_rectangle((686 * SCALE, 554 * SCALE, 692 * SCALE, 664 * SCALE), radius=3 * SCALE, fill=THEME["primary"])
    d.text((712 * SCALE, 558 * SCALE), "IELTS Writing Tip", font=font(15, bold=True), fill=THEME["primary"])
    d.text((712 * SCALE, 588 * SCALE), "Notice how 'While...' balances a concession", font=font(17), fill=THEME["muted"])
    d.text((712 * SCALE, 616 * SCALE), "before the main clause — a reliable pattern", font=font(17), fill=THEME["muted"])
    d.text((712 * SCALE, 644 * SCALE), "for Band 8 Grammatical Range.", font=font(17), fill=THEME["muted"])

    save_asset(img, "screenshot-2-svo-panel.png", 1280, 800)


# ------------------------------------------------------------------
# SCREENSHOT 3: Professional Popup Control Center (1280x800)
# ------------------------------------------------------------------
def make_screenshot_3():
    img = make_mesh_bg(1280, 800)
    d = ImageDraw.Draw(img)

    # Left benefits copy
    d.text((76 * SCALE, 136 * SCALE), "100% On-Demand.", font=font(46, bold=True), fill=THEME["text"])
    d.text((76 * SCALE, 194 * SCALE), "Zero wasted tokens.", font=font(46, bold=True), fill=THEME["emerald"])
    d.text((76 * SCALE, 274 * SCALE), "Word Marker stays OFF until you need it.", font=font(22), fill=THEME["muted"])
    d.text((76 * SCALE, 308 * SCALE), "Never auto-scans pages in the background.", font=font(22), fill=THEME["muted"])

    bullets = [
        ("Toggle ON/OFF anytime", "Clean switch right inside the Chrome toolbar."),
        ("Bring your own Free Gemini Key", "No subscription. Runs on Google AI Studio Free Tier."),
        ("Smart 0-token local cache", "Re-analyzing the same paragraph costs 0 tokens."),
        ("One-click clean undo", "Restores the original webpage cleanly."),
    ]
    by = 388
    for title, desc in bullets:
        cx_c, cy_c, r_c = 89 * SCALE, (by + 17) * SCALE, 13 * SCALE
        d.ellipse((cx_c - r_c, cy_c - r_c, cx_c + r_c, cy_c + r_c), fill=THEME["emerald_soft"])
        d.line([(cx_c - 5 * SCALE, cy_c + 1 * SCALE), (cx_c - 1 * SCALE, cy_c + 5 * SCALE), (cx_c + 6 * SCALE, cy_c - 4 * SCALE)], fill=THEME["emerald"], width=int(2.6 * SCALE), joint="curve")
        d.text((118 * SCALE, by * SCALE), title, font=font(20, bold=True), fill=THEME["text"])
        d.text((118 * SCALE, (by + 28) * SCALE), desc, font=font(16), fill=THEME["subtle"])
        by += 78

    # Right: Realistic Popup Window Mockup
    px, py, pw, ph = 740, 88, 430, 624
    draw_card(img, px, py, pw, ph, 18, THEME["bg"], THEME["border"], shadow=1.25)
    d = ImageDraw.Draw(img)
    # Dark Header
    d.rounded_rectangle((px * SCALE, py * SCALE, (px + pw) * SCALE, (py + 82) * SCALE), radius=18 * SCALE, fill=THEME["dark"])
    d.rectangle((px * SCALE, (py + 60) * SCALE, (px + pw) * SCALE, (py + 82) * SCALE), fill=THEME["dark"])
    draw_logo(img, px + 20, py + 20, 42)
    d = ImageDraw.Draw(img)
    d.text(((px + 74) * SCALE, (py + 18) * SCALE), "Word Marker", font=font(19, bold=True), fill=(255, 255, 255))
    d.rounded_rectangle(((px + 205) * SCALE, (py + 21) * SCALE, (px + 255) * SCALE, (py + 43) * SCALE), radius=11 * SCALE, fill=(6, 78, 59))
    d.text(((px + 220) * SCALE, (py + 24) * SCALE), "ON", font=font(12, bold=True), fill=(110, 231, 183))
    d.text(((px + 74) * SCALE, (py + 45) * SCALE), "Hi, Rayhan · IELTS Grammar Assistant", font=font(13), fill=(148, 163, 184))

    # Toggle card inside popup
    draw_card(img, px + 18, py + 100, pw - 36, 76, 14, THEME["surface"], THEME["border"], shadow=0.25)
    d = ImageDraw.Draw(img)
    d.text(((px + 34) * SCALE, (py + 116) * SCALE), "On-Demand Selection Trigger", font=font(15, bold=True), fill=THEME["text"])
    d.text(((px + 34) * SCALE, (py + 140) * SCALE), "Shows Analyze pill on select · Never auto-runs", font=font(12), fill=THEME["subtle"])
    # Blue active switch
    d.rounded_rectangle(((px + pw - 78) * SCALE, (py + 124) * SCALE, (px + pw - 32) * SCALE, (py + 150) * SCALE), radius=13 * SCALE, fill=THEME["primary"])
    d.ellipse(((px + pw - 56) * SCALE, (py + 127) * SCALE, (px + pw - 35) * SCALE, (py + 147) * SCALE), fill=(255, 255, 255))

    # Mode card inside popup
    draw_card(img, px + 18, py + 190, pw - 36, 102, 14, THEME["surface"], THEME["border"], shadow=0.25)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(((px + 32) * SCALE, (py + 204) * SCALE, (px + pw - 32) * SCALE, (py + 244) * SCALE), radius=10 * SCALE, fill=THEME["surface_alt"])
    d.rounded_rectangle(((px + pw // 2) * SCALE, (py + 208) * SCALE, (px + pw - 36) * SCALE, (py + 240) * SCALE), radius=8 * SCALE, fill=THEME["surface"])
    d.text(((px + 62) * SCALE, (py + 216) * SCALE), "Offline Demo", font=font(14, bold=True), fill=THEME["subtle"])
    d.text(((px + pw // 2 + 28) * SCALE, (py + 216) * SCALE), "Gemini Free API", font=font(14, bold=True), fill=THEME["text"])
    d.text(((px + 34) * SCALE, (py + 258) * SCALE), "Model: Gemini 4 Hydrogen", font=font(13, bold=True), fill=THEME["muted"])
    d.text(((px + pw - 165) * SCALE, (py + 258) * SCALE), "Key: ••••9f2a · Ready", font=font(13, bold=True), fill=THEME["emerald"])

    # Active Highlights Card inside popup
    draw_card(img, px + 18, py + 306, pw - 36, 150, 14, THEME["surface"], THEME["border"], shadow=0.25)
    d = ImageDraw.Draw(img)
    d.text(((px + 34) * SCALE, (py + 322) * SCALE), "ACTIVE HIGHLIGHTS", font=font(12, bold=True), fill=THEME["subtle"])
    d.text(((px + pw - 122) * SCALE, (py + 322) * SCALE), "Only S+V+O · All", font=font(12, bold=True), fill=THEME["primary"])
    all_cats = list(CATS.values())
    cx, cy = px + 34, py + 354
    for c in all_cats:
        tw = int(d.textlength(c["label"], font=font(13, bold=True)) / SCALE) + 22
        if cx + tw > px + pw - 30:
            cx = px + 34
            cy += 42
        d.rounded_rectangle((cx * SCALE, cy * SCALE, (cx + tw) * SCALE, (cy + 32) * SCALE), radius=8 * SCALE, fill=c["bg"], outline=c["border"], width=SCALE)
        d.text(((cx + 11) * SCALE, (cy + 7) * SCALE), c["label"], font=font(13, bold=True), fill=c["text"])
        cx += tw + 8

    # Primary CTA inside popup
    d.rounded_rectangle(((px + 18) * SCALE, (py + 474) * SCALE, (px + pw - 18) * SCALE, (py + 522) * SCALE), radius=12 * SCALE, fill=THEME["dark"])
    d.text(((px + 108) * SCALE, (py + 488) * SCALE), "Analyze Selected Text", font=font(16, bold=True), fill=(255, 255, 255))

    # Secondary buttons
    d.rounded_rectangle(((px + 18) * SCALE, (py + 534) * SCALE, (px + pw // 2 - 6) * SCALE, (py + 576) * SCALE), radius=10 * SCALE, fill=THEME["surface"], outline=THEME["border"], width=SCALE)
    d.text(((px + 66) * SCALE, (py + 547) * SCALE), "Clear Page", font=font(14, bold=True), fill=THEME["text"])
    d.rounded_rectangle(((px + pw // 2 + 6) * SCALE, (py + 534) * SCALE, (px + pw - 18) * SCALE, (py + 576) * SCALE), radius=10 * SCALE, fill=THEME["surface"], outline=THEME["border"], width=SCALE)
    d.text(((px + pw // 2 + 34) * SCALE, (py + 547) * SCALE), "Open IELTS Demo", font=font(14, bold=True), fill=THEME["text"])

    save_asset(img, "screenshot-3-popup-ui.png", 1280, 800)


# ------------------------------------------------------------------
# PROMO SMALL TILE (440x280)
# ------------------------------------------------------------------
def make_promo_small():
    img = make_mesh_bg(440, 280)
    d = ImageDraw.Draw(img)
    draw_logo(img, 194, 34, 52)
    d = ImageDraw.Draw(img)
    title = "Word Marker"
    tw = d.textlength(title, font=font(30, bold=True))
    d.text(((440 * SCALE - tw) / 2, 100 * SCALE), title, font=font(30, bold=True), fill=THEME["text"])
    sub = "IELTS Grammar & POS Highlighter"
    sw = d.textlength(sub, font=font(15))
    d.text(((440 * SCALE - sw) / 2, 140 * SCALE), sub, font=font(15), fill=THEME["muted"])

    # 3 vibrant pills
    pills = [("Subject", CATS["subject"]), ("Verb", CATS["verb"]), ("Object", CATS["object"])]
    sx = 62
    for lbl, col in pills:
        pw = 96
        d.rounded_rectangle((sx * SCALE, 186 * SCALE, (sx + pw) * SCALE, 222 * SCALE), radius=18 * SCALE, fill=col["bg"], outline=col["border"], width=SCALE)
        lw = d.textlength(lbl, font=font(14, bold=True))
        d.text((sx * SCALE + (pw * SCALE - lw) / 2, 195 * SCALE), lbl, font=font(14, bold=True), fill=col["text"])
        sx += pw + 14

    save_asset(img, "promo-small-440x280.png", 440, 280)


# ------------------------------------------------------------------
# PROMO MARQUEE TILE (1400x560)
# ------------------------------------------------------------------
def make_promo_marquee():
    img = make_mesh_bg(1400, 560)
    d = ImageDraw.Draw(img)
    draw_logo(img, 84, 96, 68)
    d = ImageDraw.Draw(img)
    d.text((170 * SCALE, 108 * SCALE), "Word Marker", font=font(42, bold=True), fill=THEME["text"])
    d.text((84 * SCALE, 204 * SCALE), "Spot Subject, Verb & Object", font=font(46, bold=True), fill=THEME["text"])
    d.text((84 * SCALE, 264 * SCALE), "on any webpage in one click.", font=font(46, bold=True), fill=THEME["primary"])
    d.text((84 * SCALE, 344 * SCALE), "Built for IELTS Reading, Writing & Listening · 100% On-Demand", font=font(21), fill=THEME["muted"])

    # Right preview card
    draw_card(img, 790, 86, 530, 388, 22, THEME["surface"], THEME["border"], shadow=1.2)
    tokens = [
        ("Although", "conjunction"), (" ", None), ("modern", "adjective"), (" ", None),
        ("skyscrapers", "subject"), (" ", None), ("accommodate", "verb"), (" ", None),
        ("growing populations", "object"), (", ", None), ("glass facades", "subject"), (" ", None),
        ("significantly", "adverb"), (" ", None), ("amplify", "verb"), (" ", None),
        ("urban heat", "object"), (".", None),
    ]
    draw_highlighted_passage(img, 826, 136, 460, tokens, f_size=22, line_h=48)
    save_asset(img, "promo-marquee-1400x560.png", 1400, 560)


if __name__ == "__main__":
    make_screenshot_1()
    make_screenshot_2()
    make_screenshot_3()
    make_promo_small()
    make_promo_marquee()
    print("ALL STORE ASSETS GENERATED!")
