#!/usr/bin/env python3
"""
Word Marker — Studio-Grade 9:16 Vertical Commercial Video Generator
Apple / Stripe / Linear Motion Design · Crisp Light Mode · 2x Supersampled (2160x3840 -> 1080x1920)
Organic Low-Pass Acoustic Sound Design + FFmpeg Loudnorm Mastering
"""

import math
import os
import subprocess
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# ==============================================================================
# 1. STUDIO CONFIGURATION (Edit these for any product)
# ==============================================================================
OUT_DIR = "/Users/kazirayhan/Desktop/Personal/github@kazirayhann/word marker/promo"
FRAMES_DIR = os.path.join(OUT_DIR, "_frames_v2")
AUDIO_RAW_PATH = os.path.join(OUT_DIR, "_audio_raw.wav")
VIDEO_PATH = os.path.join(OUT_DIR, "word-marker-ad-9x16.mp4")

# Output target (rendered internally at 2x supersampling for razor-sharp anti-aliasing)
OUT_W, OUT_H = 1080, 1920
SCALE = 2
W, H = OUT_W * SCALE, OUT_H * SCALE
FPS = 30
DURATION = 18.0
TOTAL_FRAMES = int(FPS * DURATION)

THEME = {
    "bg": (248, 250, 252),          # #F8FAFC Crisp Light Mode
    "surface": (255, 255, 255),     # #FFFFFF Elevated Card
    "surface_alt": (241, 245, 249), # #F1F5F9 Subtle Chrome Bar
    "border": (226, 232, 240),      # #E2E8F0 Crisp 1px border
    "primary": (37, 99, 235),       # #2563EB Royal Blue
    "primary_soft": (219, 234, 254),
    "emerald": (16, 185, 129),      # #10B981 Emerald
    "emerald_soft": (209, 250, 229),
    "rose": (225, 29, 72),          # #E11D48 Rose Accent
    "rose_soft": (255, 228, 230),
    "text": (15, 23, 42),           # #0F172A Deep Slate
    "text_muted": (71, 85, 105),    # #475569 Slate 600
    "text_subtle": (100, 116, 139), # #64748B Slate 500
    "dark_surface": (15, 23, 42),   # For floating tooltip & Analyze pill
}

TEXT = {
    "product_name": "Word Marker",
    "hook_badge": "IELTS READING  ·  WRITING  ·  LISTENING",
    "hook_l1": "Long IELTS",
    "hook_l2": "sentences",
    "hook_l3": "confusing you?",
    "hook_sub": "Spot Subject, Verb & Object in one click.",
    "url": "ielts-practice.org/academic-reading",
    "passage_tag": "IELTS ACADEMIC READING",
    "passage_title": "The Architecture of Urban Microclimates",
    "cta_tagline": "Read faster. Ace IELTS.",
    "cta_button": "Add to Chrome — Free",
    "cta_footer": "100% On-Demand  ·  Free Gemini API Ready",
}

TIMING = {
    "hook_end": 3.5,
    "demo_start": 3.4,
    "select_start": 4.2,
    "select_end": 5.8,
    "pill_in": 5.85,
    "pill_click": 6.9,
    "reveal_start": 7.9,
    "tooltip_in": 9.8,
    "tooltip_out": 13.0,
    "svo_in": 13.0,
    "outro_start": 15.85,
}

AUDIO_VOLUME = {
    "bed": 0.14,       # Warm low-passed ambient chord bed (~12-14% subtle)
    "whoosh": 0.16,    # Airy Gaussian pink-noise transitions
    "tap": 0.34,       # Soft tactile iOS-style mechanical click
    "marimba": 0.22,   # Gentle wooden marimba reveal plucks
}

CAT_COLORS = {
    "subject":     {"bg": (219, 234, 254), "border": (37, 99, 235),  "text": (30, 58, 138),  "label": "Subject"},
    "verb":        {"bg": (255, 228, 230), "border": (225, 29, 72),  "text": (136, 19, 55),  "label": "Verb"},
    "object":      {"bg": (209, 250, 229), "border": (5, 150, 105),  "text": (6, 78, 59),    "label": "Object"},
    "adjective":   {"bg": (254, 243, 199), "border": (217, 119, 6),  "text": (120, 53, 15),  "label": "Adjective"},
    "adverb":      {"bg": (243, 232, 255), "border": (147, 51, 234), "text": (88, 28, 135),  "label": "Adverb"},
    "conjunction": {"bg": (255, 237, 213), "border": (234, 88, 12),  "text": (124, 45, 18),  "label": "Connector"},
}

TOKENS = [
    ("Although", "conjunction"),
    (" ", None),
    ("modern", "adjective"),
    (" ", None),
    ("skyscrapers", "subject"),
    (" ", None),
    ("efficiently", "adverb"),
    (" ", None),
    ("accommodate", "verb"),
    (" ", None),
    ("growing urban populations", "object"),
    (", ", None),
    ("their glass facades", "subject"),
    (" ", None),
    ("significantly", "adverb"),
    (" ", None),
    ("amplify", "verb"),
    (" ", None),
    ("local surface temperatures", "object"),
    (".", None),
]


# ==============================================================================
# 2. EASING & BEZIER MOTION CURVES
# ==============================================================================
def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def prog(t, start, end):
    if end <= start:
        return 1.0 if t >= start else 0.0
    return clamp((t - start) / (end - start))


def ease_out_quint(x):
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 5


def ease_in_out_cubic(x):
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_back(x, overshoot=1.35):
    x = clamp(x)
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + overshoot * ((x - 1.0) ** 2)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
    return x, y


# ==============================================================================
# 3. TYPOGRAPHY & HIGH-CRAFT DRAWING PRIMITIVES (2x SUPERSAMPLED)
# ==============================================================================
_FONTS = {}


def load_font(size_1x, weight="regular", mono=False):
    sz = int(size_1x * SCALE)
    if mono:
        cands = [("/System/Library/Fonts/SFNSMono.ttf", 0), ("/System/Library/Fonts/Menlo.ttc", 0)]
    elif weight == "heavy":
        cands = [
            ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
            ("/System/Library/Fonts/Avenir Next.ttc", 0),
            ("/System/Library/Fonts/SFNS.ttf", 0),
        ]
    elif weight == "bold":
        cands = [
            ("/System/Library/Fonts/HelveticaNeue.ttc", 1),
            ("/System/Library/Fonts/SFNS.ttf", 0),
        ]
    elif weight == "medium":
        cands = [
            ("/System/Library/Fonts/HelveticaNeue.ttc", 10),
            ("/System/Library/Fonts/HelveticaNeue.ttc", 0),
            ("/System/Library/Fonts/SFNS.ttf", 0),
        ]
    else:
        cands = [
            ("/System/Library/Fonts/HelveticaNeue.ttc", 0),
            ("/System/Library/Fonts/SFNS.ttf", 0),
        ]
    for path, idx in cands:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, sz, index=idx)
            except Exception:
                pass
    return ImageFont.load_default()


def get_fonts():
    if not _FONTS:
        _FONTS["hero"] = load_font(96, "heavy")
        _FONTS["h2"] = load_font(60, "bold")
        _FONTS["h3"] = load_font(40, "bold")
        _FONTS["sub"] = load_font(36, "regular")
        _FONTS["body"] = load_font(34, "regular")
        _FONTS["body_med"] = load_font(34, "bold")
        _FONTS["card_h"] = load_font(30, "bold")
        _FONTS["ui"] = load_font(27, "bold")
        _FONTS["ui_reg"] = load_font(26, "regular")
        _FONTS["small"] = load_font(22, "bold")
        _FONTS["small_reg"] = load_font(22, "regular")
        _FONTS["mono"] = load_font(21, mono=True)
    return _FONTS


def draw_tracked_text(draw, xy, text, font, fill, tracking_px=0):
    """Draw text with crisp letter-spacing (e.g., -0.02em tight display headlines)."""
    if tracking_px == 0:
        draw.text(xy, text, font=font, fill=fill)
        return
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        adv = draw.textlength(ch, font=font)
        x += adv + tracking_px


def measure_tracked_text(draw, text, font, tracking_px=0):
    if not text:
        return 0
    if tracking_px == 0:
        return draw.textlength(text, font=font)
    return sum(draw.textlength(ch, font=font) for ch in text) + tracking_px * (len(text) - 1)


def draw_centered_tracked(draw, text, y, font, fill, tracking_px=0):
    tw = measure_tracked_text(draw, text, font, tracking_px)
    draw_tracked_text(draw, ((W - tw) / 2.0, y), text, font, fill, tracking_px)


def make_mesh_background(t):
    """Generate a silky-smooth Apple/Stripe light-mode radial mesh gradient using NumPy (zero banding)."""
    # Compute at 1/4 resolution then bicubic upscale for ultra-smooth gradients & high speed
    gw, gh = W // 6, H // 6
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    xn = xx / gw
    yn = yy / gh

    bg = np.zeros((gh, gw, 3), dtype=np.float32)
    bg[..., 0], bg[..., 1], bg[..., 2] = THEME["bg"]

    drift1 = math.sin(t * 0.55) * 0.06
    drift2 = math.cos(t * 0.45) * 0.06

    # Soft Royal Blue orb (top-left)
    d1 = np.exp(-(((xn - (0.18 + drift1)) ** 2) / 0.16 + ((yn - (0.18 + drift2)) ** 2) / 0.09))
    # Soft Emerald orb (bottom-right)
    d2 = np.exp(-(((xn - (0.85 - drift1)) ** 2) / 0.18 + ((yn - (0.82 - drift2)) ** 2) / 0.10))
    # Soft Indigo/Violet tint (mid-right)
    d3 = np.exp(-(((xn - (0.88 + drift2)) ** 2) / 0.14 + ((yn - (0.36 + drift1)) ** 2) / 0.08))

    # Blend softly into #F8FAFC
    orbs = [
        (d1 * 0.34, (191, 219, 254)),  # Blue 200
        (d2 * 0.28, (167, 243, 208)),  # Emerald 200
        (d3 * 0.22, (224, 231, 255)),  # Indigo 100
    ]
    for weight, col in orbs:
        w3 = weight[..., None]
        bg = bg * (1.0 - w3) + np.array(col, dtype=np.float32) * w3

    # Subtle micro-dot grid for Linear/Stripe studio craft
    arr = np.clip(bg, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB").resize((W, H), Image.Resampling.BICUBIC).convert("RGBA")

    # Delicate architectural dot pattern at 4% opacity
    dot_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot_layer)
    step = 64 * SCALE
    for gy in range(step // 2, H, step):
        for gx in range(step // 2, W, step):
            dd.ellipse((gx - 2, gy - 2, gx + 2, gy + 2), fill=(15, 23, 42, 14))
    img.alpha_composite(dot_layer)
    return img


def draw_elevated_card(img, x, y, w, h, radius, fill, border=None, alpha=1.0, shadow_strength=1.0):
    """Multi-layered Stripe/Apple ambient shadow + tight contact shadow + crisp 1px border."""
    if alpha <= 0.01:
        return
    pad = int(90 * SCALE)
    lw, lh = int(w + pad * 2), int(h + pad * 2)
    layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))

    if shadow_strength > 0:
        # Wide soft ambient shadow
        sh1 = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
        d1 = ImageDraw.Draw(sh1)
        d1.rounded_rectangle(
            (pad, pad + int(24 * SCALE), pad + w, pad + h + int(24 * SCALE)),
            radius=radius,
            fill=(15, 23, 42, int(26 * alpha * shadow_strength)),
        )
        sh1 = sh1.filter(ImageFilter.GaussianBlur(int(34 * SCALE)))
        layer.alpha_composite(sh1)

        # Tight contact shadow
        sh2 = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(sh2)
        d2.rounded_rectangle(
            (pad, pad + int(6 * SCALE), pad + w, pad + h + int(6 * SCALE)),
            radius=radius,
            fill=(15, 23, 42, int(22 * alpha * shadow_strength)),
        )
        sh2 = sh2.filter(ImageFilter.GaussianBlur(int(8 * SCALE)))
        layer.alpha_composite(sh2)

    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        (pad, pad, pad + w, pad + h),
        radius=radius,
        fill=(*fill[:3], int(fill[3] * alpha)) if len(fill) == 4 else (*fill, int(255 * alpha)),
        outline=(*border[:3], int((border[3] if len(border) == 4 else 255) * alpha)) if border else None,
        width=SCALE if border else 0,
    )
    img.alpha_composite(layer, (int(x - pad), int(y - pad)))


def draw_app_icon(img, x, y, size, alpha=1.0, shadow=True):
    if alpha <= 0.01:
        return
    rad = int(size * 0.24)
    if shadow:
        draw_elevated_card(img, x, y, size, size, rad, fill=(15, 23, 42), border=(51, 65, 85), alpha=alpha, shadow_strength=1.1)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * alpha)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=rad, fill=(15, 23, 42, a))
    # Subtle top-left glass sheen
    d.rounded_rectangle((SCALE, SCALE, size - SCALE - 1, size - SCALE - 1), radius=rad - SCALE, outline=(148, 163, 184, int(70 * alpha)), width=SCALE)
    # 3 vibrant grammar highlight bars
    d.rounded_rectangle((int(size * 0.20), int(size * 0.24), int(size * 0.80), int(size * 0.37)), radius=int(size * 0.065), fill=(96, 165, 250, a))
    d.rounded_rectangle((int(size * 0.20), int(size * 0.435), int(size * 0.66), int(size * 0.565)), radius=int(size * 0.065), fill=(251, 113, 133, a))
    d.rounded_rectangle((int(size * 0.20), int(size * 0.63), int(size * 0.77), int(size * 0.76)), radius=int(size * 0.065), fill=(52, 211, 153, a))
    img.alpha_composite(layer, (int(x), int(y)))


def draw_check_circle(draw, cx, cy, r, bg_col, check_col, alpha=1.0):
    a = int(255 * alpha)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*bg_col, a))
    pts = [
        (cx - r * 0.42, cy + r * 0.02),
        (cx - r * 0.12, cy + r * 0.34),
        (cx + r * 0.45, cy - r * 0.32),
    ]
    draw.line(pts, fill=(*check_col, a), width=max(3, int(r * 0.22)), joint="curve")


def draw_padlock(draw, x, y, s, color):
    # Clean vector padlock for realistic browser URL bar
    draw.arc((x + s * 0.2, y, x + s * 0.8, y + s * 0.65), start=180, end=360, fill=color, width=max(2, int(s * 0.12)))
    draw.rounded_rectangle((x + s * 0.1, y + s * 0.42, x + s * 0.9, y + s), radius=int(s * 0.15), fill=color)


def draw_cursor(img, x, y, click_pulse=0.0):
    sz = int(120 * SCALE)
    layer = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ox, oy = int(42 * SCALE), int(42 * SCALE)

    if click_pulse > 0.01:
        r = int((12 + 42 * ease_out_quint(click_pulse)) * SCALE)
        a = int(185 * (1.0 - click_pulse))
        d.ellipse((ox - r, oy - r, ox + r, oy + r), outline=(37, 99, 235, a), width=int(3 * SCALE))
        r2 = int((8 + 20 * ease_out_quint(click_pulse)) * SCALE)
        d.ellipse((ox - r2, oy - r2, ox + r2, oy + r2), fill=(37, 99, 235, int(60 * (1.0 - click_pulse))))

    pts = [
        (ox, oy),
        (ox, oy + 42 * SCALE),
        (ox + 11 * SCALE, oy + 32 * SCALE),
        (ox + 19 * SCALE, oy + 47 * SCALE),
        (ox + 26 * SCALE, oy + 43 * SCALE),
        (ox + 18 * SCALE, oy + 29 * SCALE),
        (ox + 32 * SCALE, oy + 28 * SCALE),
    ]
    sh = [(px + 2 * SCALE, py + 4 * SCALE) for px, py in pts]
    d.polygon(sh, fill=(15, 23, 42, 65))
    d.polygon(pts, fill=(15, 23, 42, 255), outline=(255, 255, 255, 255))
    # Crisp white outline stroke
    d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=int(2.2 * SCALE), joint="curve")
    img.alpha_composite(layer, (int(x - ox), int(y - oy)))


def layout_tokens(font, max_w, start_x, start_y, line_h):
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    placed = []
    cx, cy = start_x, start_y
    tag_idx = 0
    for text, cat in TOKENS:
        tw = int(dummy.textlength(text, font=font))
        pad_x = int(10 * SCALE) if cat else 0
        box_w = tw + pad_x * 2
        if text.strip() and cx + box_w > start_x + max_w:
            cx = start_x
            cy += line_h
        if not text.strip() and cx == start_x:
            continue
        placed.append({
            "text": text,
            "cat": cat,
            "x": cx,
            "y": cy,
            "w": box_w,
            "tw": tw,
            "pad_x": pad_x,
            "tag_idx": tag_idx if cat else -1,
        })
        if cat:
            tag_idx += 1
        cx += box_w
    return placed


# ==============================================================================
# 4. FRAME RENDERER (2160x3840 -> LANCZOS -> 1080x1920)
# ==============================================================================
def render_frame(frame_idx):
    t = frame_idx / FPS
    fonts = get_fonts()

    img = make_mesh_background(t)

    # ------------------------------------------------------------------
    # SCENE 1: KINETIC HOOK (0.0s - 3.55s)
    # ------------------------------------------------------------------
    if t < 3.85:
        out_p = ease_in_out_cubic(prog(t, 3.15, 3.75))
        in_badge = ease_out_quint(prog(t, 0.05, 0.70)) * (1.0 - out_p)
        l1 = ease_out_quint(prog(t, 0.18, 0.85)) * (1.0 - out_p)
        l2 = ease_out_quint(prog(t, 0.36, 1.05)) * (1.0 - out_p)
        l3 = ease_out_quint(prog(t, 0.56, 1.25)) * (1.0 - out_p)
        sub = ease_out_quint(prog(t, 1.15, 1.85)) * (1.0 - out_p)
        bar_p = ease_out_quint(prog(t, 0.90, 1.55)) * (1.0 - out_p)

        dy_out = int(-out_p * 70 * SCALE)

        # Top subtle pill badge
        if in_badge > 0.01:
            dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            tw = measure_tracked_text(dummy, TEXT["hook_badge"], fonts["small"], tracking_px=1.5 * SCALE)
            pw = int(tw + 52 * SCALE)
            ph = int(50 * SCALE)
            px = (W - pw) // 2
            py = int(600 * SCALE + (1.0 - in_badge) * 30 * SCALE + dy_out)
            draw_elevated_card(img, px, py, pw, ph, ph // 2, fill=(255, 255, 255), border=THEME["border"], alpha=in_badge, shadow_strength=0.6)
            tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            td = ImageDraw.Draw(tl)
            draw_tracked_text(td, (px + 26 * SCALE, py + 12 * SCALE), TEXT["hook_badge"], fonts["small"], (*THEME["primary"], int(255 * in_badge)), tracking_px=1.5 * SCALE)
            img.alpha_composite(tl)

        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hl)
        trk = -2.2 * SCALE

        draw_centered_tracked(hd, TEXT["hook_l1"], int(708 * SCALE + (1.0 - l1) * 38 * SCALE + dy_out), fonts["hero"], (*THEME["text"], int(255 * l1)), tracking_px=trk)
        draw_centered_tracked(hd, TEXT["hook_l2"], int(824 * SCALE + (1.0 - l2) * 38 * SCALE + dy_out), fonts["hero"], (*THEME["text"], int(255 * l2)), tracking_px=trk)

        # Highlighted line 3 ("confusing you?") with tactile marker sweep
        h3_w = measure_tracked_text(hd, TEXT["hook_l3"], fonts["hero"], tracking_px=trk)
        h3_x = (W - h3_w) / 2.0
        h3_y = int(946 * SCALE + (1.0 - l3) * 38 * SCALE + dy_out)
        if bar_p > 0.01:
            bw = int((h3_w + 42 * SCALE) * bar_p)
            hd.rounded_rectangle(
                (h3_x - 21 * SCALE, h3_y + 10 * SCALE, h3_x - 21 * SCALE + bw, h3_y + 114 * SCALE),
                radius=20 * SCALE,
                fill=(*THEME["rose_soft"], int(255 * bar_p)),
            )
            hd.rectangle(
                (h3_x - 12 * SCALE, h3_y + 108 * SCALE, h3_x - 21 * SCALE + max(12 * SCALE, bw - 9 * SCALE), h3_y + 115 * SCALE),
                fill=(*THEME["rose"], int(240 * bar_p)),
            )
        draw_tracked_text(hd, (h3_x, h3_y), TEXT["hook_l3"], fonts["hero"], (136, 19, 55, int(255 * l3)), tracking_px=trk)

        draw_centered_tracked(hd, TEXT["hook_sub"], int(1130 * SCALE + (1.0 - sub) * 26 * SCALE + dy_out), fonts["sub"], (*THEME["text_muted"], int(255 * sub)))
        img.alpha_composite(hl)

    # ------------------------------------------------------------------
    # SCENES 2, 3, 4: PRODUCT MOCKUP + HIGHLIGHTS + S-V-O (3.4s - 16.0s)
    # ------------------------------------------------------------------
    if 3.35 <= t <= 16.15:
        enter_p = ease_out_quint(prog(t, 3.45, 4.25))
        exit_p = ease_in_out_cubic(prog(t, 15.35, 15.95))
        vis = enter_p * (1.0 - exit_p)

        svo_in = ease_out_quint(prog(t, 12.95, 13.75))
        # Subtle Apple-style focus zoom during Scene 3 highlight spotlight
        zoom_in = ease_in_out_cubic(prog(t, 8.2, 9.4)) * (1.0 - ease_in_out_cubic(prog(t, 12.6, 13.2)))

        card_w = int(940 * SCALE)
        card_h = int(600 * SCALE)
        card_x = (W - card_w) // 2
        card_y = int((445 + (1.0 - enter_p) * 120 - svo_in * 155 - exit_p * 110) * SCALE)

        # Kinetic section header above browser
        cl = Image.new("RGBA", (W, int(440 * SCALE)), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cl)
        if t < 7.85:
            ca = ease_out_quint(prog(t, 3.65, 4.25)) * (1.0 - ease_out_quint(prog(t, 7.45, 7.85)))
            c_main, c_sub = "Select any paragraph", "Never auto-runs  ·  Zero wasted tokens"
        elif t < 12.95:
            ca = ease_out_quint(prog(t, 7.85, 8.40)) * (1.0 - ease_out_quint(prog(t, 12.55, 12.95)))
            c_main, c_sub = "Instant grammar colors", "Hover any word for plain English notes"
        else:
            ca = ease_out_quint(prog(t, 12.95, 13.50)) * (1.0 - exit_p)
            c_main, c_sub = "Clear S-V-O breakdown", "Built for IELTS Reading, Writing & Listening"

        if ca > 0.01:
            cy_top = int((215 - svo_in * 100) * SCALE)
            draw_centered_tracked(cd, c_main, cy_top, fonts["h2"], (*THEME["text"], int(255 * ca)), tracking_px=-1.2 * SCALE)
            draw_centered_tracked(cd, c_sub, cy_top + int(78 * SCALE), fonts["ui_reg"], (*THEME["text_subtle"], int(255 * ca)))
            img.alpha_composite(cl, (0, 0))

        # Browser Window Mockup
        if vis > 0.01:
            # Render browser + contents on a dedicated layer so we can apply subtle smooth zoom in Scene 3
            scene_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw_elevated_card(scene_layer, card_x, card_y, card_w, card_h, int(26 * SCALE), fill=THEME["surface"], border=THEME["border"], alpha=vis, shadow_strength=1.15)
            bd = ImageDraw.Draw(scene_layer)
            a_v = int(255 * vis)

            # Glassy Chrome Header Bar
            bar_h = int(78 * SCALE)
            bd.rounded_rectangle((card_x, card_y, card_x + card_w, card_y + bar_h), radius=int(26 * SCALE), fill=(*THEME["surface_alt"], a_v))
            bd.rectangle((card_x, card_y + int(48 * SCALE), card_x + card_w, card_y + bar_h), fill=(*THEME["surface_alt"], a_v))
            bd.line((card_x, card_y + bar_h, card_x + card_w, card_y + bar_h), fill=(*THEME["border"], a_v), width=SCALE)

            # Traffic lights with subtle rim
            tl_y = card_y + int(29 * SCALE)
            for idx_dot, (col_f, col_o) in enumerate([
                ((255, 95, 86), (224, 68, 62)),
                ((255, 189, 46), (222, 161, 35)),
                ((39, 201, 63), (26, 171, 41)),
            ]):
                dx = card_x + int((28 + idx_dot * 30) * SCALE)
                bd.ellipse((dx, tl_y, dx + 19 * SCALE, tl_y + 19 * SCALE), fill=(*col_f, a_v), outline=(*col_o, a_v), width=SCALE)

            # URL Pill Bar
            ux0, uy0 = card_x + int(142 * SCALE), card_y + int(18 * SCALE)
            ux1, uy1 = card_x + card_w - int(102 * SCALE), card_y + int(60 * SCALE)
            bd.rounded_rectangle((ux0, uy0, ux1, uy1), radius=int(12 * SCALE), fill=(255, 255, 255, a_v), outline=(*THEME["border"], a_v), width=SCALE)
            draw_padlock(bd, ux0 + int(16 * SCALE), uy0 + int(12 * SCALE), int(16 * SCALE), (*THEME["text_subtle"], a_v))
            bd.text((ux0 + int(44 * SCALE), uy0 + int(9 * SCALE)), TEXT["url"], font=fonts["mono"], fill=(*THEME["text_subtle"], a_v))

            # Pinned Extension Icon + active emerald dot
            ix_ico = card_x + card_w - int(74 * SCALE)
            iy_ico = card_y + int(18 * SCALE)
            draw_app_icon(scene_layer, ix_ico, iy_ico, int(42 * SCALE), alpha=vis, shadow=False)
            bd.ellipse((ix_ico + int(32 * SCALE), iy_ico + int(30 * SCALE), ix_ico + int(44 * SCALE), iy_ico + int(42 * SCALE)), fill=(*THEME["emerald"], a_v), outline=(255, 255, 255, a_v), width=int(2 * SCALE))

            # Passage Tag Pill (auto-sized!)
            tag_w = int(measure_tracked_text(bd, TEXT["passage_tag"], fonts["small"], tracking_px=1.0 * SCALE) + 34 * SCALE)
            bd.rounded_rectangle((card_x + int(46 * SCALE), card_y + int(108 * SCALE), card_x + int(46 * SCALE) + tag_w, card_y + int(148 * SCALE)), radius=int(10 * SCALE), fill=(238, 242, 255, a_v))
            draw_tracked_text(bd, (card_x + int(63 * SCALE), card_y + int(116 * SCALE)), TEXT["passage_tag"], fonts["small"], (67, 56, 202, a_v), tracking_px=1.0 * SCALE)

            # Passage Title
            draw_tracked_text(bd, (card_x + int(46 * SCALE), card_y + int(168 * SCALE)), TEXT["passage_title"], fonts["h3"], (*THEME["text"], a_v), tracking_px=-0.8 * SCALE)

            # Sentence Tokens
            text_x = card_x + int(46 * SCALE)
            text_y = card_y + int(248 * SCALE)
            line_h = int(66 * SCALE)
            placed = layout_tokens(fonts["body"], card_w - int(92 * SCALE), text_x, text_y, line_h)

            sel_p = ease_in_out_cubic(prog(t, TIMING["select_start"], TIMING["select_end"]))
            show_sel = TIMING["select_start"] <= t < TIMING["reveal_start"]
            amplify_box = None

            for idx, item in enumerate(placed):
                ix, iy, iw, pad_x = item["x"], item["y"], item["w"], item["pad_x"]
                cat, tag_idx = item["cat"], item["tag_idx"]

                if show_sel:
                    frac = idx / max(1, len(placed) - 1)
                    if sel_p >= frac:
                        bd.rectangle((ix, iy - int(6 * SCALE), ix + iw, iy + int(44 * SCALE)), fill=(191, 219, 254, int(195 * vis)))

                if t >= TIMING["reveal_start"] and cat:
                    t_item = TIMING["reveal_start"] + tag_idx * 0.13
                    hp = ease_out_quint(prog(t, t_item, t_item + 0.34))
                    if hp > 0.01:
                        c = CAT_COLORS[cat]
                        fill_w = int(iw * hp)
                        bd.rounded_rectangle((ix, iy - int(6 * SCALE), ix + fill_w, iy + int(46 * SCALE)), radius=int(9 * SCALE), fill=(*c["bg"], a_v))
                        bd.rectangle((ix + int(4 * SCALE), iy + int(42 * SCALE), ix + max(int(4 * SCALE), fill_w - int(4 * SCALE)), iy + int(47 * SCALE)), fill=(*c["border"], a_v))
                        if item["text"] == "amplify":
                            amplify_box = (ix, iy, iw, int(52 * SCALE))
                            if TIMING["tooltip_in"] <= t < TIMING["tooltip_out"]:
                                bd.rounded_rectangle((ix - int(3 * SCALE), iy - int(9 * SCALE), ix + iw + int(3 * SCALE), iy + int(49 * SCALE)), radius=int(11 * SCALE), outline=(15, 23, 42, int(145 * vis)), width=int(2.5 * SCALE))
                        txt_col = (*c["text"], a_v)
                    else:
                        txt_col = (*THEME["text"], a_v)
                else:
                    txt_col = (*THEME["text"], a_v)

                bd.text((ix + pad_x, iy), item["text"], font=fonts["body"], fill=txt_col)

            # Floating "Analyze Grammar" Pill (5.85s - 7.9s)
            if TIMING["pill_in"] <= t < TIMING["reveal_start"]:
                p_in = ease_out_back(prog(t, TIMING["pill_in"], TIMING["pill_in"] + 0.38))
                p_out = ease_out_quint(prog(t, TIMING["reveal_start"] - 0.25, TIMING["reveal_start"]))
                pa = clamp(p_in) * (1.0 - p_out)
                loading = t >= TIMING["pill_click"]
                pw, ph = int(336 * SCALE), int(62 * SCALE)
                px = card_x + (card_w - pw) // 2
                py = text_y - int(80 * SCALE) - int((1.0 - min(1.0, p_in)) * 16 * SCALE)
                draw_elevated_card(scene_layer, px, py, pw, ph, ph // 2, fill=THEME["dark_surface"], border=(71, 85, 105), alpha=pa, shadow_strength=1.1)
                pd = ImageDraw.Draw(scene_layer)
                if loading:
                    ang = (t - TIMING["pill_click"]) * 380
                    pd.arc((px + int(24 * SCALE), py + int(19 * SCALE), px + int(48 * SCALE), py + int(43 * SCALE)), start=ang, end=ang + 250, fill=(96, 165, 250, int(255 * pa)), width=int(3.5 * SCALE))
                    pd.text((px + int(64 * SCALE), py + int(16 * SCALE)), "Analyzing...", font=fonts["ui"], fill=(248, 250, 252, int(255 * pa)))
                else:
                    pd.ellipse((px + int(26 * SCALE), py + int(23 * SCALE), px + int(42 * SCALE), py + int(39 * SCALE)), fill=(96, 165, 250, int(255 * pa)))
                    pd.text((px + int(56 * SCALE), py + int(16 * SCALE)), "Analyze Grammar", font=fonts["ui"], fill=(248, 250, 252, int(255 * pa)))

            # Hover Tooltip below "amplify" (9.8s - 13.0s)
            if TIMING["tooltip_in"] <= t < TIMING["tooltip_out"] and amplify_box:
                tt_in = ease_out_back(prog(t, TIMING["tooltip_in"], TIMING["tooltip_in"] + 0.38))
                tt_out = ease_out_quint(prog(t, TIMING["tooltip_out"] - 0.35, TIMING["tooltip_out"]))
                ta = clamp(tt_in) * (1.0 - tt_out)
                tw_b, th_b = int(580 * SCALE), int(184 * SCALE)
                ax, ay, aw, ah = amplify_box
                tx = int(clamp(ax + aw // 2 - tw_b // 2, card_x + int(30 * SCALE), card_x + card_w - tw_b - int(30 * SCALE)))
                ty = int(ay + ah + int(16 * SCALE) + (1.0 - min(1.0, tt_in)) * 14 * SCALE)
                draw_elevated_card(scene_layer, tx, ty, tw_b, th_b, int(18 * SCALE), fill=THEME["dark_surface"], border=(71, 85, 105), alpha=ta, shadow_strength=1.3)
                td = ImageDraw.Draw(scene_layer)
                vc = CAT_COLORS["verb"]
                td.rounded_rectangle((tx + int(22 * SCALE), ty + int(20 * SCALE), tx + int(112 * SCALE), ty + int(54 * SCALE)), radius=int(17 * SCALE), fill=(*vc["bg"], int(255 * ta)))
                td.text((tx + int(39 * SCALE), ty + int(24 * SCALE)), "Verb", font=fonts["small"], fill=(*vc["text"], int(255 * ta)))
                td.text((tx + int(128 * SCALE), ty + int(24 * SCALE)), "Main Action", font=fonts["small"], fill=(203, 213, 225, int(255 * ta)))
                td.text((tx + int(22 * SCALE), ty + int(72 * SCALE)), '"amplify" is the main action — it tells you', font=fonts["small_reg"], fill=(241, 245, 249, int(255 * ta)))
                td.text((tx + int(22 * SCALE), ty + int(104 * SCALE)), "what the glass facades actually do here.", font=fonts["small_reg"], fill=(241, 245, 249, int(255 * ta)))
                td.text((tx + int(22 * SCALE), ty + int(142 * SCALE)), "Plain English  ·  Zero grammar jargon", font=fonts["mono"], fill=(147, 197, 253, int(230 * ta)))

            # Subtle camera focus zoom on Scene 3
            if zoom_in > 0.005:
                zf = 1.0 + 0.045 * zoom_in
                nw, nh = int(W * zf), int(H * zf)
                zoomed = scene_layer.resize((nw, nh), Image.Resampling.BILINEAR)
                ox = (nw - W) // 2
                oy = int((nh - H) * 0.38)
                scene_layer = zoomed.crop((ox, oy, ox + W, oy + H))

            img.alpha_composite(scene_layer)

            # Staggered Color Legend Pills below Browser Card (8.2s - 12.95s)
            if 8.2 <= t < 13.0:
                leg_out = ease_out_quint(prog(t, 12.55, 12.95))
                cats = ["subject", "verb", "object", "adjective", "adverb", "conjunction"]
                row_y = card_y + card_h + int(78 * SCALE)
                pill_w, pill_h, gap = int(256 * SCALE), int(60 * SCALE), int(24 * SCALE)
                total_w = 3 * pill_w + 2 * gap
                sx = (W - total_w) // 2
                for idx_c, cid in enumerate(cats):
                    ci_p = ease_out_quint(prog(t, 8.2 + idx_c * 0.07, 8.65 + idx_c * 0.07))
                    la = ci_p * (1.0 - leg_out)
                    if la <= 0.01:
                        continue
                    row, col_i = divmod(idx_c, 3)
                    c = CAT_COLORS[cid]
                    px = sx + col_i * (pill_w + gap)
                    ry = row_y + row * (pill_h + int(20 * SCALE)) + int((1.0 - ci_p) * 18 * SCALE)
                    draw_elevated_card(img, px, ry, pill_w, pill_h, pill_h // 2, fill=c["bg"], border=c["border"], alpha=la, shadow_strength=0.45)
                    pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    pd = ImageDraw.Draw(pl)
                    tw = pd.textlength(c["label"], font=fonts["ui"])
                    pd.text((px + (pill_w - tw) / 2.0, ry + int(14 * SCALE)), c["label"], font=fonts["ui"], fill=(*c["text"], int(255 * la)))
                    img.alpha_composite(pl)

            # S-V-O Breakdown Card + Trust Pill (12.95s - 16.0s)
            if t >= 12.95:
                sa = svo_in * (1.0 - exit_p)
                if sa > 0.01:
                    sc_w, sc_h = int(940 * SCALE), int(530 * SCALE)
                    sc_x = (W - sc_w) // 2
                    sc_y = card_y + card_h + int((36 + (1.0 - svo_in) * 110) * SCALE)
                    draw_elevated_card(img, sc_x, sc_y, sc_w, sc_h, int(24 * SCALE), fill=THEME["surface"], border=THEME["border"], alpha=sa, shadow_strength=1.1)

                    sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    sd = ImageDraw.Draw(sl)
                    a_s = int(255 * sa)

                    # Clean Light Header with subtle divider
                    sd.text((sc_x + int(36 * SCALE), sc_y + int(26 * SCALE)), "S-V-O Breakdown", font=fonts["card_h"], fill=(*THEME["text"], a_s))
                    # Emerald Live pill
                    sd.rounded_rectangle((sc_x + sc_w - int(256 * SCALE), sc_y + int(22 * SCALE), sc_x + sc_w - int(28 * SCALE), sc_y + int(62 * SCALE)), radius=int(20 * SCALE), fill=(*THEME["emerald_soft"], a_s), outline=(*THEME["emerald"], a_s), width=SCALE)
                    sd.ellipse((sc_x + sc_w - int(236 * SCALE), sc_y + int(36 * SCALE), sc_x + sc_w - int(224 * SCALE), sc_y + int(48 * SCALE)), fill=(*THEME["emerald"], a_s))
                    sd.text((sc_x + sc_w - int(214 * SCALE), sc_y + int(29 * SCALE)), "Gemini Free", font=fonts["small"], fill=(6, 78, 59, a_s))
                    sd.line((sc_x + int(28 * SCALE), sc_y + int(82 * SCALE), sc_x + sc_w - int(28 * SCALE), sc_y + int(82 * SCALE)), fill=(*THEME["border"], a_s), width=SCALE)

                    rows = [
                        ("Subject", "their glass facades", CAT_COLORS["subject"]),
                        ("Verb", "significantly amplify", CAT_COLORS["verb"]),
                        ("Object", "local surface temperatures", CAT_COLORS["object"]),
                    ]
                    ry = sc_y + int(106 * SCALE)
                    for lbl, val, col in rows:
                        sd.rounded_rectangle((sc_x + int(36 * SCALE), ry, sc_x + int(186 * SCALE), ry + int(50 * SCALE)), radius=int(12 * SCALE), fill=(*col["bg"], a_s), outline=(*col["border"], a_s), width=SCALE)
                        lw = sd.textlength(lbl, font=fonts["small"])
                        sd.text((sc_x + int(36 * SCALE) + (int(150 * SCALE) - lw) / 2.0, ry + int(12 * SCALE)), lbl, font=fonts["small"], fill=(*col["text"], a_s))
                        sd.text((sc_x + int(212 * SCALE), ry + int(7 * SCALE)), val, font=fonts["body_med"], fill=(*THEME["text"], a_s))
                        ry += int(74 * SCALE)

                    # IELTS Tip callout
                    tip_y = ry + int(10 * SCALE)
                    sd.rounded_rectangle((sc_x + int(36 * SCALE), tip_y, sc_x + sc_w - int(36 * SCALE), tip_y + int(136 * SCALE)), radius=int(16 * SCALE), fill=(*THEME["bg"], a_s), outline=(*THEME["border"], a_s), width=SCALE)
                    sd.rounded_rectangle((sc_x + int(36 * SCALE), tip_y + int(14 * SCALE), sc_x + int(43 * SCALE), tip_y + int(122 * SCALE)), radius=int(4 * SCALE), fill=(*THEME["primary"], a_s))
                    sd.text((sc_x + int(62 * SCALE), tip_y + int(18 * SCALE)), "IELTS Reading Tip", font=fonts["small"], fill=(*THEME["primary"], a_s))
                    sd.text((sc_x + int(62 * SCALE), tip_y + int(52 * SCALE)), "Focus on the main clause after the comma —", font=fonts["ui_reg"], fill=(*THEME["text_muted"], a_s))
                    sd.text((sc_x + int(62 * SCALE), tip_y + int(86 * SCALE)), "that's where the author states the core claim.", font=fonts["ui_reg"], fill=(*THEME["text_muted"], a_s))

                    img.alpha_composite(sl)

                    # Glassmorphic Trust & Simplicity Pill below S-V-O card
                    tr_p = ease_out_quint(prog(t, 13.4, 14.0)) * (1.0 - exit_p)
                    if tr_p > 0.01:
                        tb_w, tb_h = int(760 * SCALE), int(64 * SCALE)
                        tb_x = (W - tb_w) // 2
                        tb_y = sc_y + sc_h + int((34 + (1.0 - tr_p) * 18) * SCALE)
                        draw_elevated_card(img, tb_x, tb_y, tb_w, tb_h, tb_h // 2, fill=(255, 255, 255, 235), border=THEME["border"], alpha=tr_p, shadow_strength=0.6)
                        tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                        td = ImageDraw.Draw(tl)
                        draw_check_circle(td, tb_x + int(38 * SCALE), tb_y + tb_h // 2, int(15 * SCALE), THEME["emerald_soft"], THEME["emerald"], alpha=tr_p)
                        td.text((tb_x + int(68 * SCALE), tb_y + int(18 * SCALE)), "100% On-Demand  ·  Bring Your Own Free Gemini Key", font=fonts["small"], fill=(*THEME["text"], int(255 * tr_p)))
                        img.alpha_composite(tl)

            # Curved Bezier Cursor Path across Scenes 2 & 3
            if 4.0 <= t <= 12.2:
                click_pulse = 0.0
                if t < 5.85:
                    p = ease_in_out_cubic(prog(t, TIMING["select_start"], TIMING["select_end"]))
                    cx = text_x + int(16 * SCALE) + p * (card_w - int(180 * SCALE))
                    cy = text_y + int(22 * SCALE) + (0 if p < 0.35 else (line_h if p < 0.72 else line_h * 2))
                elif t < TIMING["pill_click"]:
                    p = ease_in_out_cubic(prog(t, 5.85, 6.72))
                    p0 = (text_x + card_w - int(164 * SCALE), text_y + line_h * 2 + int(22 * SCALE))
                    p1 = (card_x + card_w * 0.76, text_y - int(10 * SCALE))
                    p2 = (card_x + card_w // 2, text_y - int(48 * SCALE))
                    cx, cy = quad_bezier(p0, p1, p2, p)
                elif t < 7.55:
                    cx, cy = card_x + card_w // 2, text_y - int(48 * SCALE)
                    click_pulse = prog(t, TIMING["pill_click"], TIMING["pill_click"] + 0.5)
                else:
                    p = ease_in_out_cubic(prog(t, 8.95, 9.80))
                    p0 = (card_x + card_w // 2, text_y - int(48 * SCALE))
                    if amplify_box:
                        p2 = (amplify_box[0] + amplify_box[2] // 2, amplify_box[1] + int(28 * SCALE))
                    else:
                        p2 = (card_x + int(560 * SCALE), text_y + int(160 * SCALE))
                    p1 = (p0[0] + int(160 * SCALE), (p0[1] + p2[1]) / 2.0)
                    cx, cy = quad_bezier(p0, p1, p2, p)
                draw_cursor(img, cx, cy, click_pulse=click_pulse)

    # ------------------------------------------------------------------
    # SCENE 5: BRAND OUTRO & SHIMMER CTA (15.8s - 18.0s)
    # ------------------------------------------------------------------
    if t >= 15.75:
        o_in = ease_out_quint(prog(t, 15.85, 16.60))
        btn_in = ease_out_back(prog(t, 16.25, 16.90), overshoot=1.15)
        dy = int((1.0 - o_in) * 44 * SCALE)

        icon_sz = int(154 * SCALE)
        draw_app_icon(img, (W - icon_sz) // 2, int(635 * SCALE) + dy, icon_sz, alpha=o_in, shadow=True)

        ol = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ol)
        draw_centered_tracked(od, TEXT["product_name"], int(838 * SCALE) + dy, fonts["hero"], (*THEME["text"], int(255 * o_in)), tracking_px=-2.2 * SCALE)
        draw_centered_tracked(od, TEXT["cta_tagline"], int(960 * SCALE) + dy, fonts["sub"], (*THEME["text_muted"], int(255 * o_in)))
        img.alpha_composite(ol)

        # Tactile Royal Blue CTA Pill with diagonal shimmer sweep
        ba = clamp(btn_in)
        bw, bh = int(560 * SCALE), int(94 * SCALE)
        bx = (W - bw) // 2
        by = int(1088 * SCALE + (1.0 - min(1.0, btn_in)) * 28 * SCALE)
        draw_elevated_card(img, bx, by, bw, bh, bh // 2, fill=THEME["primary"], border=(59, 130, 246), alpha=ba, shadow_strength=1.2)

        # Subtle shimmer sweep across CTA button (16.8s - 17.65s)
        sh_p = prog(t, 16.80, 17.65)
        if 0.01 < sh_p < 0.99:
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw, bh), radius=bh // 2, fill=255)
            shim = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            sd = ImageDraw.Draw(shim)
            sx = int(-140 * SCALE + sh_p * (bw + 280 * SCALE))
            sd.polygon([(sx, 0), (sx + 90 * SCALE, 0), (sx + 20 * SCALE, bh), (sx - 70 * SCALE, bh)], fill=(255, 255, 255, int(75 * ba)))
            shim = shim.filter(ImageFilter.GaussianBlur(int(12 * SCALE)))
            shim.putalpha(ImageChops.multiply(shim.getchannel("A"), mask))
            img.alpha_composite(shim, (bx, by))

        cl2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd2 = ImageDraw.Draw(cl2)
        tw = measure_tracked_text(cd2, TEXT["cta_button"], fonts["h3"], tracking_px=-0.5 * SCALE)
        draw_tracked_text(cd2, (bx + (bw - tw) / 2.0, by + int(23 * SCALE)), TEXT["cta_button"], fonts["h3"], (255, 255, 255, int(255 * ba)), tracking_px=-0.5 * SCALE)
        draw_centered_tracked(cd2, TEXT["cta_footer"], int(1224 * SCALE) + dy, fonts["small_reg"], (*THEME["text_subtle"], int(255 * o_in)))
        img.alpha_composite(cl2)

    # Downsample 2x -> 1x with LANCZOS for studio-grade anti-aliasing
    final = img.convert("RGB").resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
    final.save(os.path.join(FRAMES_DIR, f"frame_{frame_idx:04d}.png"), compress_level=1)
    return frame_idx


# ==============================================================================
# 5. ORGANIC, WARM, LOW-PASS ACOUSTIC SOUND DESIGN (NumPy DSP)
# ==============================================================================
def one_pole_lowpass(x, cutoff_hz, sr):
    """Smooth warm 1-pole IIR low-pass filter (removes all harsh high frequencies)."""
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
    """Generate warm 1/f pink noise via FFT spectral shaping."""
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n)
    freqs[0] = 1.0
    spec /= np.sqrt(freqs)
    pink = np.fft.irfft(spec, n=n)
    pink /= np.max(np.abs(pink)) + 1e-9
    return pink


def generate_organic_audio(out_wav):
    sr = 44100
    n = int(sr * DURATION)
    mix = np.zeros(n, dtype=np.float64)

    # 1. Warm Ambient Rhodes/Marimba Harmonic Bed (low-pass filtered at 420Hz)
    chords = [
        (0.0, 4.5, [174.61, 220.00, 261.63, 329.63, 392.00]),  # Fmaj9
        (4.5, 9.0, [164.81, 196.00, 246.94, 293.66, 392.00]),  # Em7
        (9.0, 13.5, [146.83, 174.61, 220.00, 261.63, 329.63]), # Dm9
        (13.5, 18.0, [130.81, 164.81, 196.00, 246.94, 293.66]),# Cmaj9
    ]
    bed = np.zeros(n, dtype=np.float64)
    for start, end, freqs in chords:
        i0, i1 = int(start * sr), min(n, int(end * sr))
        lt = np.arange(i1 - i0) / sr
        dur = end - start
        env = np.minimum(1.0, lt / 0.65) * np.minimum(1.0, (dur - lt) / 0.85)
        breath = 0.88 + 0.12 * np.sin(2.0 * math.pi * 0.45 * lt)
        chord_sig = np.zeros_like(lt)
        for f in freqs:
            chord_sig += np.sin(2.0 * math.pi * f * lt) * 0.16
            # Very soft warm 2nd harmonic
            chord_sig += np.sin(2.0 * math.pi * (f * 2.0) * lt) * 0.03
        bed[i0:i1] += chord_sig * env * breath

    # Warm analog low-pass filter @ 420Hz (two passes = gentle 12dB/oct warmth)
    bed = one_pole_lowpass(bed, 420.0, sr)
    bed = one_pole_lowpass(bed, 420.0, sr)
    bed /= np.max(np.abs(bed)) + 1e-9
    mix += bed * AUDIO_VOLUME["bed"]

    # 2. Soft Tactile UI Tap / Pop (iOS keyboard thock: 22ms pitch-drop sine 300Hz->80Hz + muted burst)
    def add_tactile_tap(t_at, vol=1.0):
        dur = 0.028
        i0 = int(t_at * sr)
        m = int(dur * sr)
        if i0 + m >= n:
            return
        lt = np.arange(m) / sr
        # Rapid pitch drop from 300Hz to 80Hz
        freq = 80.0 + 220.0 * np.exp(-lt * 160.0)
        phase = 2.0 * math.pi * np.cumsum(freq) / sr
        thock = np.sin(phase) * np.exp(-lt * 135.0)
        # Tiny muted noise transient
        rng = np.random.default_rng(int(t_at * 1000))
        burst = one_pole_lowpass(rng.standard_normal(m) * np.exp(-lt * 260.0), 900.0, sr) * 0.25
        sig = (thock + burst)
        sig /= np.max(np.abs(sig)) + 1e-9
        mix[i0:i0 + m] += sig * AUDIO_VOLUME["tap"] * vol

    # 3. Airy Breath-Like Transition Whoosh (Gaussian pink noise, warm low-pass)
    def add_whoosh(t_center, span=0.45, vol=1.0):
        i0 = max(0, int((t_center - span / 2) * sr))
        i1 = min(n, int((t_center + span / 2) * sr))
        m = i1 - i0
        if m <= 16:
            return
        pink = make_pink_noise(m, seed=int(t_center * 100))
        lt = np.linspace(-1.0, 1.0, m)
        gauss = np.exp(-4.5 * lt * lt)
        shaped = one_pole_lowpass(pink * gauss, 680.0, sr)
        shaped = one_pole_lowpass(shaped, 520.0, sr)
        shaped /= np.max(np.abs(shaped)) + 1e-9
        mix[i0:i1] += shaped * AUDIO_VOLUME["whoosh"] * vol

    # 4. Warm Wooden Marimba / Kalimba Pluck (no metallic ringing)
    def add_marimba(t_at, freq, vol=1.0):
        dur = 0.55
        i0 = int(t_at * sr)
        m = min(n - i0, int(dur * sr))
        if m <= 16:
            return
        lt = np.arange(m) / sr
        attack = np.minimum(1.0, lt / 0.006)
        # Warm wooden marimba: fundamental + fast-decaying 4th harmonic
        tone = (
            np.sin(2.0 * math.pi * freq * lt) * np.exp(-lt * 7.5)
            + 0.16 * np.sin(2.0 * math.pi * (freq * 4.0) * lt) * np.exp(-lt * 32.0)
        ) * attack
        tone = one_pole_lowpass(tone, 1400.0, sr)
        tone /= np.max(np.abs(tone)) + 1e-9
        mix[i0:i0 + m] += tone * AUDIO_VOLUME["marimba"] * vol

    # Synced organic audio cues to storyboard beats
    add_whoosh(3.65, span=0.55, vol=0.9)   # Browser enters
    add_tactile_tap(5.88, vol=0.65)        # Analyze pill appears
    add_tactile_tap(6.90, vol=1.05)        # Tactile click on Analyze Grammar
    # Gentle rising pentatonic marimba notes during highlight sweep (7.9s - 9.2s)
    pent = [392.00, 440.00, 523.25, 587.33, 659.25]
    for k in range(5):
        add_marimba(7.92 + k * 0.24, pent[k], vol=0.68)
    add_tactile_tap(9.80, vol=0.7)         # Tooltip pop
    add_whoosh(13.10, span=0.50, vol=0.85) # S-V-O breakdown slides in
    add_whoosh(15.85, span=0.55, vol=0.85) # Outro transition
    add_marimba(16.05, 523.25, vol=0.9)    # Warm C5-G5 major resolution
    add_marimba(16.20, 659.25, vol=0.85)

    # Gentle master fade in/out
    fi = int(0.35 * sr)
    fo = int(0.95 * sr)
    mix[:fi] *= np.linspace(0.0, 1.0, fi)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)

    # Soft limiter headroom
    peak = np.max(np.abs(mix)) + 1e-9
    if peak > 0.92:
        mix = mix * (0.92 / peak)

    pcm = (np.clip(mix, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(out_wav, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    print(f"1/3 Synthesizing organic low-pass audio ({DURATION}s)...")
    generate_organic_audio(AUDIO_RAW_PATH)

    print(f"2/3 Rendering {TOTAL_FRAMES} supersampled frames ({W}x{H} -> {OUT_W}x{OUT_H} @ {FPS}fps)...")
    workers = min(8, os.cpu_count() or 4)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(render_frame, range(TOTAL_FRAMES)))

    print("3/3 Encoding H.264 MP4 + loudnorm audio mastering...")
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
        "-i", AUDIO_RAW_PATH,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=180,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        VIDEO_PATH,
    ]
    subprocess.run(cmd, check=True)
    print(f"DONE: {VIDEO_PATH}")


if __name__ == "__main__":
    main()
