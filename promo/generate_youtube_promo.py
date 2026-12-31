#!/usr/bin/env python3
"""
Word Marker — Global 16:9 YouTube Promo Video (1920x1080 @ 30fps, 24s) + 1280x720 Thumbnail
Crisp Light Mode · Apple / Stripe / Linear Commercial Style · Zero Third-Party Website Mentions
Organic Low-Pass Acoustic Sound Design + FFmpeg Loudnorm Mastering
"""

import math
import os
import subprocess
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT_DIR = "/Users/kazirayhan/Desktop/Personal/github@kazirayhann/word marker/promo"
FRAMES_DIR = os.path.join(OUT_DIR, "_frames_yt16x9")
AUDIO_RAW_PATH = os.path.join(OUT_DIR, "_audio_yt16x9.wav")
VIDEO_PATH = os.path.join(OUT_DIR, "word-marker-global-promo-16x9.mp4")
THUMB_PATH = os.path.join(OUT_DIR, "youtube-thumbnail-1280x720.png")

# Render at 1920x1080 (with 2x supersampled cards/icons & crisp macOS fonts)
W, H = 1920, 1080
FPS = 30
DURATION = 24.0
TOTAL_FRAMES = int(FPS * DURATION)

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

TOKENS = [
    ("Although", "conjunction"), (" ", None),
    ("modern", "adjective"), (" ", None),
    ("skyscrapers", "subject"), (" ", None),
    ("efficiently", "adverb"), (" ", None),
    ("accommodate", "verb"), (" ", None),
    ("growing urban populations", "object"), (", ", None),
    ("their glass facades", "subject"), (" ", None),
    ("significantly", "adverb"), (" ", None),
    ("amplify", "verb"), (" ", None),
    ("local surface temperatures", "object"), (" ", None),
    ("during", "preposition"), (" ", None),
    ("summer afternoons", "object"), (".", None),
]


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def prog(t, s, e):
    return clamp((t - s) / (e - s)) if e > s else (1.0 if t >= s else 0.0)


def ease_out_quint(x):
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 5


def ease_in_out_cubic(x):
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_back(x, overshoot=1.25):
    x = clamp(x)
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + overshoot * ((x - 1.0) ** 2)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
    )


_FONTS = {}


def load_font(sz, bold=False, mono=False):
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


def get_fonts():
    if not _FONTS:
        _FONTS["hero"] = load_font(88, bold=True)
        _FONTS["h1"] = load_font(64, bold=True)
        _FONTS["h2"] = load_font(48, bold=True)
        _FONTS["h3"] = load_font(34, bold=True)
        _FONTS["sub"] = load_font(30, bold=False)
        _FONTS["body"] = load_font(31, bold=False)
        _FONTS["body_b"] = load_font(30, bold=True)
        _FONTS["ui"] = load_font(24, bold=True)
        _FONTS["ui_r"] = load_font(23, bold=False)
        _FONTS["small"] = load_font(19, bold=True)
        _FONTS["small_r"] = load_font(19, bold=False)
        _FONTS["mono"] = load_font(19, mono=True)
    return _FONTS


def draw_tracked(d, xy, text, f, fill, tracking=0):
    if tracking == 0:
        d.text(xy, text, font=f, fill=fill)
        return
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking


def measure_tracked(d, text, f, tracking=0):
    if not text:
        return 0
    if tracking == 0:
        return d.textlength(text, font=f)
    return sum(d.textlength(ch, font=f) for ch in text) + tracking * (len(text) - 1)


def draw_centered_tracked(d, text, y, f, fill, tracking=0, canvas_w=W):
    tw = measure_tracked(d, text, f, tracking)
    draw_tracked(d, ((canvas_w - tw) / 2.0, y), text, f, fill, tracking)


def make_mesh_bg(t, width=W, height=H):
    gw, gh = max(80, width // 6), max(60, height // 6)
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    xn, yn = xx / gw, yy / gh

    bg = np.zeros((gh, gw, 3), dtype=np.float32)
    bg[..., 0], bg[..., 1], bg[..., 2] = THEME["bg"]

    d1 = math.sin(t * 0.5) * 0.05
    d2 = math.cos(t * 0.4) * 0.05

    orbs = [
        (np.exp(-(((xn - (0.14 + d1)) ** 2) / 0.14 + ((yn - (0.20 + d2)) ** 2) / 0.16)) * 0.35, (191, 219, 254)),
        (np.exp(-(((xn - (0.86 - d1)) ** 2) / 0.16 + ((yn - (0.82 - d2)) ** 2) / 0.16)) * 0.30, (167, 243, 208)),
        (np.exp(-(((xn - (0.84 + d2)) ** 2) / 0.12 + ((yn - (0.20 + d1)) ** 2) / 0.14)) * 0.22, (224, 231, 255)),
    ]
    for w_orb, col in orbs:
        w3 = w_orb[..., None]
        bg = bg * (1.0 - w3) + np.array(col, dtype=np.float32) * w3

    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").resize((width, height), Image.Resampling.BICUBIC).convert("RGBA")

    # Subtle architectural dot grid
    dot_l = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot_l)
    step = 56
    for gy in range(step // 2, height, step):
        for gx in range(step // 2, width, step):
            dd.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=(15, 23, 42, 16))
    img.alpha_composite(dot_l)
    return img


def draw_card(img, x, y, w, h, r, fill, border=None, alpha=1.0, shadow=1.0):
    if alpha <= 0.01:
        return
    pad = 54
    lw, lh = int(w + pad * 2), int(h + pad * 2)
    layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    if shadow > 0:
        sh1 = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
        ImageDraw.Draw(sh1).rounded_rectangle((pad, pad + 18, pad + w, pad + h + 18), radius=r, fill=(15, 23, 42, int(26 * alpha * shadow)))
        sh1 = sh1.filter(ImageFilter.GaussianBlur(24))
        layer.alpha_composite(sh1)
        sh2 = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
        ImageDraw.Draw(sh2).rounded_rectangle((pad, pad + 5, pad + w, pad + h + 5), radius=r, fill=(15, 23, 42, int(20 * alpha * shadow)))
        sh2 = sh2.filter(ImageFilter.GaussianBlur(6))
        layer.alpha_composite(sh2)
    d = ImageDraw.Draw(layer)
    fc = (*fill[:3], int((fill[3] if len(fill) == 4 else 255) * alpha))
    bc = (*border[:3], int((border[3] if len(border) == 4 else 255) * alpha)) if border else None
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=r, fill=fc, outline=bc, width=2 if border else 0)
    img.alpha_composite(layer, (int(x - pad), int(y - pad)))


def draw_logo(img, x, y, size, alpha=1.0, shadow=True):
    if alpha <= 0.01:
        return
    rad = int(size * 0.24)
    if shadow:
        draw_card(img, x, y, size, size, rad, fill=THEME["dark"], border=(51, 65, 85), alpha=alpha, shadow=1.0)
    # Render at 2x then downsample for razor-sharp icon bars
    s2 = size * 2
    rad2 = rad * 2
    l = Image.new("RGBA", (s2, s2), (0, 0, 0, 0))
    d = ImageDraw.Draw(l)
    a = int(255 * alpha)
    d.rounded_rectangle((0, 0, s2 - 1, s2 - 1), radius=rad2, fill=(15, 23, 42, a))
    d.rounded_rectangle((2, 2, s2 - 3, s2 - 3), radius=rad2 - 2, outline=(148, 163, 184, int(80 * alpha)), width=2)
    d.rounded_rectangle((int(s2 * 0.20), int(s2 * 0.24), int(s2 * 0.80), int(s2 * 0.37)), radius=int(s2 * 0.065), fill=(96, 165, 250, a))
    d.rounded_rectangle((int(s2 * 0.20), int(s2 * 0.435), int(s2 * 0.66), int(s2 * 0.565)), radius=int(s2 * 0.065), fill=(251, 113, 133, a))
    d.rounded_rectangle((int(s2 * 0.20), int(s2 * 0.63), int(s2 * 0.77), int(s2 * 0.76)), radius=int(s2 * 0.065), fill=(52, 211, 153, a))
    img.alpha_composite(l.resize((size, size), Image.Resampling.LANCZOS), (int(x), int(y)))


def draw_check(d, cx, cy, r, bg, fg, alpha=1.0):
    a = int(255 * alpha)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*bg, a))
    d.line([(cx - r * 0.40, cy + r * 0.02), (cx - r * 0.10, cy + r * 0.34), (cx + r * 0.44, cy - r * 0.32)], fill=(*fg, a), width=max(2, int(r * 0.24)), joint="curve")


def draw_cursor(img, x, y, click_pulse=0.0):
    sz = 140
    l = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(l)
    ox, oy = 48, 48
    if click_pulse > 0.01:
        r = int(10 + 36 * ease_out_quint(click_pulse))
        a = int(190 * (1.0 - click_pulse))
        d.ellipse((ox - r, oy - r, ox + r, oy + r), outline=(37, 99, 235, a), width=3)
    pts = [
        (ox, oy), (ox, oy + 36), (ox + 10, oy + 28), (ox + 17, oy + 41),
        (ox + 23, oy + 38), (ox + 16, oy + 25), (ox + 28, oy + 24),
    ]
    d.polygon([(px + 2, py + 3) for px, py in pts], fill=(15, 23, 42, 70))
    d.polygon(pts, fill=(15, 23, 42, 255), outline=(255, 255, 255, 255))
    d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=2, joint="curve")
    img.alpha_composite(l, (int(x - ox), int(y - oy)))


def layout_tokens(f, max_w, sx, sy, lh):
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    placed = []
    cx, cy = sx, sy
    tag_idx = 0
    for txt, cat in TOKENS:
        tw = int(dummy.textlength(txt, font=f))
        px = 9 if cat else 0
        bw = tw + px * 2
        if txt.strip() and cx + bw > sx + max_w:
            cx = sx
            cy += lh
        if not txt.strip() and cx == sx:
            continue
        placed.append({"text": txt, "cat": cat, "x": cx, "y": cy, "w": bw, "pad_x": px, "tag_idx": tag_idx if cat else -1})
        if cat:
            tag_idx += 1
        cx += bw
    return placed


def render_frame(frame_idx):
    t = frame_idx / FPS
    fonts = get_fonts()
    img = make_mesh_bg(t)

    # ==================================================================
    # SCENE 1: GLOBAL HOOK (0.0s - 4.0s)
    # ==================================================================
    if t < 4.2:
        out_p = ease_in_out_cubic(prog(t, 3.55, 4.15))
        b_p = ease_out_quint(prog(t, 0.05, 0.70)) * (1.0 - out_p)
        l1 = ease_out_quint(prog(t, 0.18, 0.85)) * (1.0 - out_p)
        l2 = ease_out_quint(prog(t, 0.42, 1.10)) * (1.0 - out_p)
        bar_p = ease_out_quint(prog(t, 0.85, 1.50)) * (1.0 - out_p)
        sub = ease_out_quint(prog(t, 1.25, 1.95)) * (1.0 - out_p)
        dy_out = int(-out_p * 55)

        if b_p > 0.01:
            dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            bt = "FREE CHROME EXTENSION  ·  IELTS READING, WRITING & LISTENING"
            bw = int(measure_tracked(dummy, bt, fonts["small"], tracking=1.2) + 52)
            bx, by = (W - bw) // 2, int(255 + (1 - b_p) * 24 + dy_out)
            draw_card(img, bx, by, bw, 46, 23, THEME["surface"], THEME["border"], alpha=b_p, shadow=0.55)
            bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw_tracked(ImageDraw.Draw(bl), (bx + 26, by + 12), bt, fonts["small"], (*THEME["primary"], int(255 * b_p)), tracking=1.2)
            img.alpha_composite(bl)

        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hl)
        draw_centered_tracked(hd, "Long English sentences", int(350 + (1 - l1) * 32 + dy_out), fonts["hero"], (*THEME["text"], int(255 * l1)), tracking=-2.0)

        h2_t = "slowing you down?"
        h2_w = measure_tracked(hd, h2_t, fonts["hero"], tracking=-2.0)
        h2_x = (W - h2_w) / 2.0
        h2_y = int(465 + (1 - l2) * 32 + dy_out)
        if bar_p > 0.01:
            sw = int((h2_w + 40) * bar_p)
            hd.rounded_rectangle((h2_x - 20, h2_y + 8, h2_x - 20 + sw, h2_y + 106), radius=18, fill=(*THEME["rose_soft"], int(255 * bar_p)))
            hd.rectangle((h2_x - 10, h2_y + 100, h2_x - 20 + max(10, sw - 10), h2_y + 107), fill=(*THEME["rose"], int(240 * bar_p)))
        draw_tracked(hd, (h2_x, h2_y), h2_t, fonts["hero"], (136, 19, 55, int(255 * l2)), tracking=-2.0)

        draw_centered_tracked(hd, "Highlight Subject, Verb, Object & Parts of Speech on any webpage in one click.", int(630 + (1 - sub) * 20 + dy_out), fonts["sub"], (*THEME["muted"], int(255 * sub)))
        img.alpha_composite(hl)

    # ==================================================================
    # SCENE 2 & 3: LIVE BROWSER DEMO + HIGHLIGHTS + TOOLTIP (3.9s - 15.2s)
    # ==================================================================
    if 3.85 <= t <= 15.4:
        en = ease_out_quint(prog(t, 3.95, 4.75))
        ex = ease_in_out_cubic(prog(t, 14.65, 15.30))
        vis = en * (1.0 - ex)

        # Slide browser left slightly when S-V-O panel enters at 11.2s? No — Scene 4 gets clean split layout!
        split_p = ease_out_quint(prog(t, 11.4, 12.2))

        bw, bh = 1140, 680
        bx = int((W - bw) // 2 - split_p * 310)
        by = int(225 + (1 - en) * 90 - ex * 80)

        # Top kinetic header
        cl = Image.new("RGBA", (W, 220), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cl)
        if t < 8.1:
            ca = ease_out_quint(prog(t, 4.1, 4.7)) * (1 - ease_out_quint(prog(t, 7.7, 8.1)))
            cm, cs = "Select any paragraph on any webpage", "100% On-Demand  ·  Stays OFF until you click Analyze"
        elif t < 11.4:
            ca = ease_out_quint(prog(t, 8.1, 8.6)) * (1 - ease_out_quint(prog(t, 11.0, 11.4)))
            cm, cs = "Instant color-coded grammar & plain-English notes", "Hover any highlighted word to understand its exact role"
        else:
            ca = ease_out_quint(prog(t, 11.4, 12.0)) * (1 - ex)
            cm, cs = "Sentence-by-sentence S-V-O Breakdown", "Built for IELTS Reading, Writing & Listening mastery"

        if ca > 0.01:
            draw_centered_tracked(cd, cm, 64, fonts["h2"], (*THEME["text"], int(255 * ca)), tracking=-1.0)
            draw_centered_tracked(cd, cs, 128, fonts["ui_r"], (*THEME["subtle"], int(255 * ca)))
            img.alpha_composite(cl, (0, 0))

        if vis > 0.01:
            # Browser Card (NO third-party website mentioned — neutral generic tab label!)
            draw_card(img, bx, by, bw, bh, 22, THEME["surface"], THEME["border"], alpha=vis, shadow=1.15)
            bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            bd = ImageDraw.Draw(bl)
            av = int(255 * vis)

            # Glass top chrome bar
            bd.rounded_rectangle((bx, by, bx + bw, by + 62), radius=22, fill=(*THEME["surface_alt"], av))
            bd.rectangle((bx, by + 40, bx + bw, by + 62), fill=(*THEME["surface_alt"], av))
            bd.line((bx, by + 62, bx + bw, by + 62), fill=(*THEME["border"], av), width=2)
            for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
                bd.ellipse((bx + 24 + i * 24, by + 23, bx + 40 + i * 24, by + 39), fill=(*col, av))

            # Neutral address bar (NO external website!)
            bd.rounded_rectangle((bx + 120, by + 14, bx + bw - 92, by + 48), radius=10, fill=(255, 255, 255, av), outline=(*THEME["border"], av), width=2)
            bd.text((bx + 142, by + 20), "Reading Passage  ·  Any Article or Study Page", font=fonts["mono"], fill=(*THEME["subtle"], av))

            # Pinned Word Marker icon + emerald dot
            draw_logo(bl, bx + bw - 62, by + 14, 34, alpha=vis, shadow=False)
            bd.ellipse((bx + bw - 36, by + 38, bx + bw - 26, by + 48), fill=(*THEME["emerald"], av), outline=(255, 255, 255, av), width=2)

            # Passage header
            tag = "ACADEMIC READING PRACTICE"
            tw_tag = int(measure_tracked(bd, tag, fonts["small"], tracking=1.0) + 30)
            bd.rounded_rectangle((bx + 48, by + 94, bx + 48 + tw_tag, by + 130), radius=8, fill=(238, 242, 255, av))
            draw_tracked(bd, (bx + 63, by + 101), tag, fonts["small"], (67, 56, 202, av), tracking=1.0)
            draw_tracked(bd, (bx + 48, by + 148), "The Architecture of Urban Microclimates", fonts["h3"], (*THEME["text"], av), tracking=-0.6)

            # Sentence text & highlights
            tx0, ty0, lh = bx + 48, by + 224, 60
            placed = layout_tokens(fonts["body"], bw - 96, tx0, ty0, lh)

            sel_p = ease_in_out_cubic(prog(t, 4.7, 6.2))
            show_sel = 4.7 <= t < 8.1
            reveal_t = 8.15
            amp_box = None

            for idx, item in enumerate(placed):
                ix, iy, iw, px = item["x"], item["y"], item["w"], item["pad_x"]
                cat, tidx = item["cat"], item["tag_idx"]

                if show_sel and sel_p >= idx / max(1, len(placed) - 1):
                    bd.rectangle((ix, iy - 4, ix + iw, iy + 39), fill=(191, 219, 254, int(195 * vis)))

                if t >= reveal_t and cat:
                    ti = reveal_t + tidx * 0.11
                    hp = ease_out_quint(prog(t, ti, ti + 0.30))
                    if hp > 0.01:
                        c = CATS[cat]
                        fw = int(iw * hp)
                        bd.rounded_rectangle((ix, iy - 4, ix + fw, iy + 41), radius=8, fill=(*c["bg"], av))
                        bd.rectangle((ix + 3, iy + 38, ix + max(3, fw - 3), iy + 42), fill=(*c["border"], av))
                        if item["text"] == "amplify":
                            amp_box = (ix, iy, iw, 46)
                            if 9.5 <= t < 11.6:
                                bd.rounded_rectangle((ix - 3, iy - 7, ix + iw + 3, iy + 44), radius=10, outline=(15, 23, 42, int(145 * vis)), width=2)
                        tcol = (*c["text"], av)
                    else:
                        tcol = (*THEME["text"], av)
                else:
                    tcol = (*THEME["text"], av)

                bd.text((ix + px, iy), item["text"], font=fonts["body"], fill=tcol)

            # Color Legend strip inside bottom of browser card (8.3s+)
            if t >= 8.3:
                la = ease_out_quint(prog(t, 8.3, 8.9)) * vis
                bd.line((bx + 48, by + bh - 108, bx + bw - 48, by + bh - 108), fill=(*THEME["border"], int(255 * la)), width=2)
                lx = bx + 48
                ly = by + bh - 82
                for cid in ["subject", "verb", "object", "adjective", "adverb", "preposition", "conjunction"]:
                    c = CATS[cid]
                    lw = int(bd.textlength(c["label"], font=fonts["small"])) + 28
                    bd.rounded_rectangle((lx, ly, lx + lw, ly + 38), radius=19, fill=(*c["bg"], int(255 * la)), outline=(*c["border"], int(255 * la)), width=2)
                    bd.text((lx + 14, ly + 8), c["label"], font=fonts["small"], fill=(*c["text"], int(255 * la)))
                    lx += lw + 12

            # Floating "Analyze Grammar" Pill (6.25s - 8.15s)
            if 6.25 <= t < 8.15:
                pin = ease_out_back(prog(t, 6.25, 6.65))
                pout = ease_out_quint(prog(t, 7.9, 8.15))
                pa = clamp(pin) * (1 - pout)
                loading = t >= 7.15
                pw, ph = 290, 52
                px_p = bx + (bw - pw) // 2
                py_p = ty0 - 66 - int((1 - min(1.0, pin)) * 14)
                draw_card(bl, px_p, py_p, pw, ph, 26, THEME["dark"], (71, 85, 105), alpha=pa, shadow=1.0)
                pd = ImageDraw.Draw(bl)
                if loading:
                    ang = (t - 7.15) * 380
                    pd.arc((px_p + 20, py_p + 15, px_p + 42, py_p + 37), start=ang, end=ang + 250, fill=(96, 165, 250, int(255 * pa)), width=3)
                    pd.text((px_p + 56, py_p + 12), "Analyzing...", font=fonts["ui"], fill=(248, 250, 252, int(255 * pa)))
                else:
                    pd.ellipse((px_p + 22, py_p + 19, px_p + 36, py_p + 33), fill=(96, 165, 250, int(255 * pa)))
                    pd.text((px_p + 48, py_p + 12), "Analyze Grammar", font=fonts["ui"], fill=(248, 250, 252, int(255 * pa)))

            # Hover Tooltip below "amplify" (9.5s - 11.5s)
            if 9.5 <= t < 11.55 and amp_box:
                tin = ease_out_back(prog(t, 9.5, 9.85))
                tout = ease_out_quint(prog(t, 11.2, 11.55))
                ta = clamp(tin) * (1 - tout)
                tw_b, th_b = 490, 152
                ax, ay, aw, ah = amp_box
                ttx = int(clamp(ax + aw // 2 - tw_b // 2, bx + 36, bx + bw - tw_b - 36))
                tty = int(ay + ah + 14 + (1 - min(1.0, tin)) * 12)
                draw_card(bl, ttx, tty, tw_b, th_b, 16, THEME["dark"], (71, 85, 105), alpha=ta, shadow=1.2)
                td = ImageDraw.Draw(bl)
                vc = CATS["verb"]
                td.rounded_rectangle((ttx + 18, tty + 16, ttx + 92, tty + 44), radius=14, fill=(*vc["bg"], int(255 * ta)))
                td.text((ttx + 33, tty + 19), "Verb", font=fonts["small"], fill=(*vc["text"], int(255 * ta)))
                td.text((ttx + 106, tty + 19), "Main Action Verb", font=fonts["small"], fill=(203, 213, 225, int(255 * ta)))
                td.text((ttx + 18, tty + 60), '"amplify" is the core action — it tells you', font=fonts["small_r"], fill=(241, 245, 249, int(255 * ta)))
                td.text((ttx + 18, tty + 88), "what the glass facades actually do here.", font=fonts["small_r"], fill=(241, 245, 249, int(255 * ta)))
                td.text((ttx + 18, tty + 118), "Plain English  ·  Zero grammar jargon", font=fonts["mono"], fill=(147, 197, 253, int(230 * ta)))

            img.alpha_composite(bl)

            # Right-side S-V-O Breakdown Panel sliding in during split view (11.4s - 15.3s)
            if t >= 11.4:
                sa = split_p * (1 - ex)
                if sa > 0.01:
                    sw, sh = 590, 680
                    sx = int(bx + bw + 34 + (1 - split_p) * 140)
                    sy = by
                    draw_card(img, sx, sy, sw, sh, 22, THEME["surface"], THEME["border"], alpha=sa, shadow=1.15)
                    sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    sd = ImageDraw.Draw(sl)
                    a_s = int(255 * sa)

                    sd.rounded_rectangle((sx, sy, sx + sw, sy + 72), radius=22, fill=(*THEME["dark"], a_s))
                    sd.rectangle((sx, sy + 46, sx + sw, sy + 72), fill=(*THEME["dark"], a_s))
                    sd.text((sx + 28, sy + 22), "S-V-O Breakdown", font=fonts["ui"], fill=(255, 255, 255, a_s))
                    sd.rounded_rectangle((sx + sw - 180, sy + 18, sx + sw - 22, sy + 54), radius=18, fill=(6, 78, 59, a_s), outline=(52, 211, 153, a_s), width=2)
                    sd.text((sx + sw - 158, sy + 25), "Gemini Free", font=fonts["small"], fill=(167, 243, 208, a_s))

                    rows = [
                        ("Subject", "their glass facades", CATS["subject"]),
                        ("Verb", "significantly amplify", CATS["verb"]),
                        ("Object", "local surface temperatures", CATS["object"]),
                        ("Prep.", "during summer afternoons", CATS["preposition"]),
                    ]
                    ry = sy + 104
                    for lbl, val, col in rows:
                        sd.rounded_rectangle((sx + 28, ry, sx + 144, ry + 42), radius=10, fill=(*col["bg"], a_s), outline=(*col["border"], a_s), width=2)
                        lw = sd.textlength(lbl, font=fonts["small"])
                        sd.text((sx + 28 + (116 - lw) / 2, ry + 10), lbl, font=fonts["small"], fill=(*col["text"], a_s))
                        sd.text((sx + 162, ry + 6), val, font=fonts["ui"], fill=(*THEME["text"], a_s))
                        ry += 68

                    # IELTS Tip box
                    ty_tip = ry + 18
                    sd.rounded_rectangle((sx + 28, ty_tip, sx + sw - 28, ty_tip + 165), radius=14, fill=(*THEME["bg"], a_s), outline=(*THEME["border"], a_s), width=2)
                    sd.rounded_rectangle((sx + 28, ty_tip + 14, sx + 34, ty_tip + 151), radius=3, fill=(*THEME["primary"], a_s))
                    sd.text((sx + 52, ty_tip + 18), "IELTS Reading Tip", font=fonts["small"], fill=(*THEME["primary"], a_s))
                    sd.text((sx + 52, ty_tip + 52), "Look right after the comma for the", font=fonts["ui_r"], fill=(*THEME["muted"], a_s))
                    sd.text((sx + 52, ty_tip + 84), "main clause — that's where the", font=fonts["ui_r"], fill=(*THEME["muted"], a_s))
                    sd.text((sx + 52, ty_tip + 116), "author states the core claim.", font=fonts["ui_r"], fill=(*THEME["muted"], a_s))

                    # Cache status footer
                    sd.text((sx + 28, sy + sh - 46), "Cached locally  ·  0 tokens on repeat views", font=fonts["small_r"], fill=(*THEME["subtle"], a_s))
                    img.alpha_composite(sl)

            # Curved Bezier Cursor (4.5s - 10.8s)
            if 4.5 <= t <= 10.8:
                cp = 0.0
                if t < 6.25:
                    p = ease_in_out_cubic(prog(t, 4.7, 6.2))
                    cx = tx0 + 16 + p * (bw - 180)
                    cy = ty0 + 18 + (0 if p < 0.35 else (lh if p < 0.72 else lh * 2))
                elif t < 7.15:
                    p = ease_in_out_cubic(prog(t, 6.25, 7.0))
                    cx, cy = quad_bezier((tx0 + bw - 160, ty0 + lh * 2 + 18), (bx + bw * 0.75, ty0 - 15), (bx + bw // 2, ty0 - 40), p)
                elif t < 7.75:
                    cx, cy = bx + bw // 2, ty0 - 40
                    cp = prog(t, 7.15, 7.65)
                else:
                    p = ease_in_out_cubic(prog(t, 8.7, 9.5))
                    p2 = (amp_box[0] + amp_box[2] // 2, amp_box[1] + 22) if amp_box else (bx + 540, ty0 + 140)
                    cx, cy = quad_bezier((bx + bw // 2, ty0 - 40), (bx + bw * 0.62, ty0 + 40), p2, p)
                draw_cursor(img, cx, cy, click_pulse=cp)

    # ==================================================================
    # SCENE 4: TRUST & SIMPLICITY FEATURE GRID (15.2s - 19.6s)
    # ==================================================================
    if 15.1 <= t <= 19.8:
        en = ease_out_quint(prog(t, 15.2, 15.9))
        ex = ease_in_out_cubic(prog(t, 19.1, 19.7))
        vis = en * (1 - ex)
        if vis > 0.01:
            hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            hd = ImageDraw.Draw(hl)
            draw_centered_tracked(hd, "Designed for focus & privacy", int(155 + (1 - en) * 28 - ex * 40), fonts["h1"], (*THEME["text"], int(255 * vis)), tracking=-1.5)
            draw_centered_tracked(hd, "Zero subscriptions. Zero background tracking. 100% under your control.", int(238 + (1 - en) * 20 - ex * 40), fonts["sub"], (*THEME["muted"], int(255 * vis)))
            img.alpha_composite(hl)

            cards = [
                ("100% On-Demand", "Stays OFF by default. Never auto-scans your tabs or wastes API tokens.", THEME["primary_soft"], THEME["primary"]),
                ("Your Free Gemini Key", "Simple 2-field setup: enter your name & your own free Google AI Studio key.", THEME["emerald_soft"], THEME["emerald"]),
                ("Clean One-Click Undo", "Clear highlights anytime to restore the original webpage cleanly.", THEME["rose_soft"], THEME["rose"]),
            ]
            cw, ch, gap = 510, 360, 42
            sx0 = (W - (3 * cw + 2 * gap)) // 2
            for i, (title, desc, bgc, fgc) in enumerate(cards):
                ci = ease_out_quint(prog(t, 15.4 + i * 0.14, 16.05 + i * 0.14)) * (1 - ex)
                if ci <= 0.01:
                    continue
                cx = sx0 + i * (cw + gap)
                cy = int(355 + (1 - ci) * 55 - ex * 40)
                draw_card(img, cx, cy, cw, ch, 24, THEME["surface"], THEME["border"], alpha=ci, shadow=1.05)
                fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                fd = ImageDraw.Draw(fl)
                draw_check(fd, cx + 62, cy + 68, 28, bgc, fgc, alpha=ci)
                fd.text((cx + 36, cy + 122), title, font=fonts["h3"], fill=(*THEME["text"], int(255 * ci)))
                # Word wrap description cleanly
                words = desc.split()
                line, ly = "", cy + 180
                for w_tok in words:
                    cand = (line + " " + w_tok).strip()
                    if fd.textlength(cand, font=fonts["ui_r"]) > cw - 72:
                        fd.text((cx + 36, ly), line, font=fonts["ui_r"], fill=(*THEME["muted"], int(255 * ci)))
                        ly += 36
                        line = w_tok
                    else:
                        line = cand
                if line:
                    fd.text((cx + 36, ly), line, font=fonts["ui_r"], fill=(*THEME["muted"], int(255 * ci)))
                img.alpha_composite(fl)

    # ==================================================================
    # SCENE 5: GLOBAL BRAND OUTRO & SHIMMER CTA (19.6s - 24.0s)
    # ==================================================================
    if t >= 19.55:
        oin = ease_out_quint(prog(t, 19.65, 20.45))
        bin_p = ease_out_back(prog(t, 20.15, 20.85), overshoot=1.12)
        dy = int((1 - oin) * 38)

        draw_logo(img, (W - 132) // 2, 225 + dy, 132, alpha=oin, shadow=True)
        ol = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ol)
        draw_centered_tracked(od, "Word Marker", 392 + dy, fonts["hero"], (*THEME["text"], int(255 * oin)), tracking=-2.0)
        draw_centered_tracked(od, "Read faster. Write sharper. Ace IELTS.", 504 + dy, fonts["sub"], (*THEME["muted"], int(255 * oin)))
        img.alpha_composite(ol)

        # Royal Blue CTA Pill with shimmer sweep
        ba = clamp(bin_p)
        bw_c, bh_c = 470, 82
        bx_c = (W - bw_c) // 2
        by_c = int(598 + (1 - min(1.0, bin_p)) * 24)
        draw_card(img, bx_c, by_c, bw_c, bh_c, 41, THEME["primary"], (59, 130, 246), alpha=ba, shadow=1.2)

        sh_p = prog(t, 21.1, 22.1)
        if 0.01 < sh_p < 0.99:
            mask = Image.new("L", (bw_c, bh_c), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw_c, bh_c), radius=41, fill=255)
            shim = Image.new("RGBA", (bw_c, bh_c), (0, 0, 0, 0))
            sx_s = int(-110 + sh_p * (bw_c + 220))
            ImageDraw.Draw(shim).polygon([(sx_s, 0), (sx_s + 76, 0), (sx_s + 16, bh_c), (sx_s - 60, bh_c)], fill=(255, 255, 255, int(80 * ba)))
            shim = shim.filter(ImageFilter.GaussianBlur(10))
            shim.putalpha(ImageChops.multiply(shim.getchannel("A"), mask))
            img.alpha_composite(shim, (bx_c, by_c))

        cl2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd2 = ImageDraw.Draw(cl2)
        cta_t = "Add to Chrome — Free"
        tw_c = measure_tracked(cd2, cta_t, fonts["h3"], tracking=-0.4)
        draw_tracked(cd2, (bx_c + (bw_c - tw_c) / 2.0, by_c + 21), cta_t, fonts["h3"], (255, 255, 255, int(255 * ba)), tracking=-0.4)
        draw_centered_tracked(cd2, "Available on Chrome Web Store  ·  Link in description", 718 + dy, fonts["ui_r"], (*THEME["subtle"], int(255 * oin)))
        img.alpha_composite(cl2)

    img.convert("RGB").save(os.path.join(FRAMES_DIR, f"frame_{frame_idx:04d}.png"), compress_level=1)
    return frame_idx


# ==============================================================================
# YOUTUBE CUSTOM THUMBNAIL (1280x720, 2x supersampled)
# ==============================================================================
def generate_thumbnail():
    # Render crisp 1920x1080 then LANCZOS downsample to 1280x720
    img = make_mesh_bg(2.0, W, H)
    fonts = get_fonts()
    d = ImageDraw.Draw(img)

    # Left hero typography
    draw_logo(img, 96, 110, 86, alpha=1.0, shadow=True)
    d = ImageDraw.Draw(img)
    d.text((204, 126), "Word Marker", font=load_font(44, bold=True), fill=THEME["text"])

    draw_tracked(d, (96, 252), "SPOT", load_font(86, bold=True), THEME["text"], tracking=-2.0)
    draw_tracked(d, (96, 352), "SUBJECT,", load_font(86, bold=True), THEME["primary"], tracking=-2.0)
    draw_tracked(d, (96, 452), "VERB &", load_font(86, bold=True), THEME["rose"], tracking=-2.0)
    draw_tracked(d, (96, 552), "OBJECT", load_font(86, bold=True), THEME["emerald"], tracking=-2.0)

    # Bottom pill badge
    draw_card(img, 96, 696, 560, 74, 37, THEME["dark"], (51, 65, 85), alpha=1.0, shadow=1.0)
    d = ImageDraw.Draw(img)
    d.text((134, 716), "FREE CHROME EXTENSION · IELTS", font=load_font(28, bold=True), fill=(255, 255, 255))

    # Right floating preview card
    cx, cy, cw, ch = 800, 120, 1020, 840
    draw_card(img, cx, cy, cw, ch, 28, THEME["surface"], THEME["border"], alpha=1.0, shadow=1.25)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx, cy, cx + cw, cy + 68), radius=28, fill=THEME["surface_alt"])
    d.rectangle((cx, cy + 42, cx + cw, cy + 68), fill=THEME["surface_alt"])
    d.line((cx, cy + 68, cx + cw, cy + 68), fill=THEME["border"], width=2)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((cx + 28 + i * 26, cy + 25, cx + 46 + i * 26, cy + 43), fill=col)
    d.text((cx + 130, cy + 22), "Any Webpage  ·  One-Click Grammar Highlighter", font=load_font(22, mono=True), fill=THEME["subtle"])

    f_big = load_font(42, bold=False)
    placed = layout_tokens(f_big, cw - 96, cx + 48, cy + 126, 78)
    for item in placed[:18]:
        ix, iy, iw, px, cat = item["x"], item["y"], item["w"], item["pad_x"], item["cat"]
        if cat:
            c = CATS[cat]
            d.rounded_rectangle((ix, iy - 6, ix + iw, iy + 54), radius=10, fill=c["bg"])
            d.rectangle((ix + 4, iy + 50, ix + iw - 4, iy + 56), fill=c["border"])
            d.text((ix + px, iy), item["text"], font=f_big, fill=c["text"])
        else:
            d.text((ix, iy), item["text"], font=f_big, fill=THEME["text"])

    # Floating Tooltip on Thumbnail
    draw_card(img, cx + 220, cy + 590, 620, 185, 20, THEME["dark"], (71, 85, 105), alpha=1.0, shadow=1.3)
    d = ImageDraw.Draw(img)
    vc = CATS["verb"]
    d.rounded_rectangle((cx + 246, cy + 612, cx + 338, cy + 648), radius=18, fill=vc["bg"])
    d.text((cx + 264, cy + 617), "Verb", font=load_font(22, bold=True), fill=vc["text"])
    d.text((cx + 356, cy + 617), "Main Action Verb", font=load_font(22, bold=True), fill=(203, 213, 225))
    d.text((cx + 246, cy + 668), '"amplify" shows what the glass facades', font=load_font(24), fill=(241, 245, 249))
    d.text((cx + 246, cy + 704), "actually do — plain English, zero jargon.", font=load_font(24), fill=(241, 245, 249))

    img.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(THUMB_PATH, "PNG", optimize=True)
    print(f"Saved thumbnail: {THUMB_PATH}")


# ==============================================================================
# ORGANIC LOW-PASS ACOUSTIC SOUND DESIGN (24s)
# ==============================================================================
def one_pole_lowpass(x, cutoff_hz, sr):
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    y = np.empty_like(x)
    prev = 0.0
    for i in range(len(x)):
        prev = prev + alpha * (x[i] - prev)
        y[i] = prev
    return y


def make_pink_noise(n, seed=42):
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n)
    freqs[0] = 1.0
    spec /= np.sqrt(freqs)
    pink = np.fft.irfft(spec, n=n)
    return pink / (np.max(np.abs(pink)) + 1e-9)


def generate_audio(out_wav):
    sr = 44100
    n = int(sr * DURATION)
    mix = np.zeros(n, dtype=np.float64)

    chords = [
        (0.0, 6.0, [174.61, 220.00, 261.63, 329.63, 392.00]),
        (6.0, 12.0, [164.81, 196.00, 246.94, 293.66, 392.00]),
        (12.0, 18.0, [146.83, 174.61, 220.00, 261.63, 329.63]),
        (18.0, 24.0, [130.81, 164.81, 196.00, 246.94, 293.66]),
    ]
    bed = np.zeros(n, dtype=np.float64)
    for start, end, freqs in chords:
        i0, i1 = int(start * sr), min(n, int(end * sr))
        lt = np.arange(i1 - i0) / sr
        dur = end - start
        env = np.minimum(1.0, lt / 0.7) * np.minimum(1.0, (dur - lt) / 0.9)
        breath = 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.4 * lt)
        sig = np.zeros_like(lt)
        for f in freqs:
            sig += np.sin(2.0 * math.pi * f * lt) * 0.16 + np.sin(2.0 * math.pi * (f * 2.0) * lt) * 0.025
        bed[i0:i1] += sig * env * breath

    bed = one_pole_lowpass(one_pole_lowpass(bed, 420.0, sr), 420.0, sr)
    bed /= np.max(np.abs(bed)) + 1e-9
    mix += bed * 0.14

    def add_tap(t_at, vol=1.0):
        i0, m = int(t_at * sr), int(0.028 * sr)
        if i0 + m >= n:
            return
        lt = np.arange(m) / sr
        freq = 80.0 + 220.0 * np.exp(-lt * 160.0)
        phase = 2.0 * math.pi * np.cumsum(freq) / sr
        thock = np.sin(phase) * np.exp(-lt * 135.0)
        rng = np.random.default_rng(int(t_at * 1000))
        burst = one_pole_lowpass(rng.standard_normal(m) * np.exp(-lt * 260.0), 900.0, sr) * 0.25
        s = thock + burst
        mix[i0:i0 + m] += (s / (np.max(np.abs(s)) + 1e-9)) * 0.34 * vol

    def add_whoosh(t_c, span=0.5, vol=1.0):
        i0, i1 = max(0, int((t_c - span / 2) * sr)), min(n, int((t_c + span / 2) * sr))
        m = i1 - i0
        if m <= 16:
            return
        pink = make_pink_noise(m, seed=int(t_c * 100))
        gauss = np.exp(-4.5 * np.linspace(-1.0, 1.0, m) ** 2)
        sh = one_pole_lowpass(one_pole_lowpass(pink * gauss, 660.0, sr), 500.0, sr)
        mix[i0:i1] += (sh / (np.max(np.abs(sh)) + 1e-9)) * 0.16 * vol

    def add_marimba(t_at, freq, vol=1.0):
        i0, m = int(t_at * sr), min(n - int(t_at * sr), int(0.55 * sr))
        if m <= 16:
            return
        lt = np.arange(m) / sr
        att = np.minimum(1.0, lt / 0.006)
        tone = (np.sin(2.0 * math.pi * freq * lt) * np.exp(-lt * 7.5) + 0.15 * np.sin(2.0 * math.pi * (freq * 4.0) * lt) * np.exp(-lt * 32.0)) * att
        tone = one_pole_lowpass(tone, 1400.0, sr)
        mix[i0:i0 + m] += (tone / (np.max(np.abs(tone)) + 1e-9)) * 0.22 * vol

    add_whoosh(4.05, 0.55, 0.9)
    add_tap(6.28, 0.65)
    add_tap(7.15, 1.05)
    for k, f in enumerate([392.00, 440.00, 523.25, 587.33, 659.25]):
        add_marimba(8.18 + k * 0.24, f, 0.68)
    add_tap(9.50, 0.70)
    add_whoosh(11.55, 0.50, 0.85)
    add_whoosh(15.30, 0.55, 0.85)
    add_whoosh(19.65, 0.55, 0.85)
    add_marimba(19.90, 523.25, 0.9)
    add_marimba(20.06, 659.25, 0.85)

    fi, fo = int(0.4 * sr), int(1.0 * sr)
    mix[:fi] *= np.linspace(0.0, 1.0, fi)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)
    peak = np.max(np.abs(mix)) + 1e-9
    if peak > 0.92:
        mix *= 0.92 / peak

    pcm = (np.clip(mix, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(out_wav, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    print("1/4 Generating 1280x720 YouTube Thumbnail...")
    generate_thumbnail()

    print("2/4 Synthesizing warm low-pass audio (24.0s)...")
    generate_audio(AUDIO_RAW_PATH)

    print(f"3/4 Rendering {TOTAL_FRAMES} 1080p frames (1920x1080 @ {FPS}fps)...")
    workers = min(8, os.cpu_count() or 4)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(render_frame, range(TOTAL_FRAMES)))

    print("4/4 Encoding YouTube-ready H.264 MP4 + loudnorm mastering...")
    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
        "-i", AUDIO_RAW_PATH,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=180,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        VIDEO_PATH,
    ], check=True)
    print(f"DONE: {VIDEO_PATH}")


if __name__ == "__main__":
    main()
