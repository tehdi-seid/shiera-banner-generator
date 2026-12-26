from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps
from django.conf import settings
from .branding import (
    CHARCOAL,
    CORBEAU,
    DEEP_PURPLE,
    GLOOMY_PURPLE,
    GREY_DAWN,
    LAVENDER_CARD,
    PLASTER,
    VIVID_PURPLE,
    WHITE,
    paste_shiera_lockup,
)

WIDTH, HEIGHT = 1080, 1350

THEMES = {
    "cinematic": {
        "top_bg": (18, 17, 23),
        "mid_bg": (34, 28, 58),
        "bottom_bg": (108, 82, 206),
        "bottom_glow": (128, 98, 224),
        "photo_tint": (102, 74, 198),
        "tile_color": (255, 255, 255),
        "tile_alpha": 16,
        "badge_label": "PARTICIPANT",
        "ribbon_bg": (106, 77, 204, 255),
        "notch_bg": (146, 118, 235, 255),
        "card_bg": LAVENDER_CARD,
        "card_text": (22, 16, 40, 255),
        "header_mark": (152, 128, 235, 255),
        "header_text": (244, 242, 250, 255),
        "footer_mark": WHITE,
        "footer_text": (240, 236, 250, 255),
        "divider_alpha": 135,
    },
    "bold": {
        "top_bg": (16, 12, 30),
        "mid_bg": (52, 32, 108),
        "bottom_bg": (126, 86, 222),
        "bottom_glow": (148, 108, 238),
        "photo_tint": (124, 82, 220),
        "tile_color": (196, 178, 255),
        "tile_alpha": 22,
        "badge_label": "OFFICIALLY IN",
        "ribbon_bg": GLOOMY_PURPLE,
        "notch_bg": (176, 148, 250, 255),
        "card_bg": WHITE,
        "card_text": CORBEAU,
        "header_mark": GLOOMY_PURPLE,
        "header_text": WHITE,
        "footer_mark": WHITE,
        "footer_text": WHITE,
        "divider_alpha": 165,
    },
    "minimal": {
        "top_bg": (22, 22, 28),
        "mid_bg": (46, 42, 68),
        "bottom_bg": (96, 76, 172),
        "bottom_glow": (118, 96, 198),
        "photo_tint": (90, 72, 160),
        "tile_color": (234, 234, 234),
        "tile_alpha": 12,
        "badge_label": "SHIERA PARTICIPANT",
        "ribbon_bg": (78, 58, 148, 255),
        "notch_bg": (135, 99, 217, 255),
        "card_bg": PLASTER,
        "card_text": CHARCOAL,
        "header_mark": (166, 146, 232, 255),
        "header_text": PLASTER,
        "footer_mark": PLASTER,
        "footer_text": (228, 226, 238, 255),
        "divider_alpha": 115,
    },
}


def _font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def _lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))


def _fit_text(draw, text, max_width, initial_size, bold=True, min_size=26):
    size = initial_size
    while size > min_size:
        font = _font(size, bold)
        bbox = draw.textbbox((0, 0), text, font=font)
        if bbox[2] - bbox[0] <= max_width:
            return font
        size -= 2
    return _font(min_size, bold)


def _draw_spaced_text(draw, x, y, text, font, fill, tracking=2, align="left"):
    if tracking == 0:
        if align == "right":
            bbox = draw.textbbox((0, 0), text, font=font)
            x -= bbox[2] - bbox[0]
        draw.text((x, y), text, font=font, fill=fill)
        return

    widths = [draw.textbbox((0, 0), ch, font=font)[2] for ch in text]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    cx = x - total_w if align == "right" else x
    for ch, w in zip(text, widths):
        draw.text((cx, y), ch, font=font, fill=fill)
        cx += w + tracking


def _cover_grayscale(photo_path):
    with Image.open(photo_path) as source:
        photo = ImageOps.exif_transpose(source).convert("RGB")
        fitted = ImageOps.fit(
            photo,
            (WIDTH, HEIGHT),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.34),
        )
    gray = ImageOps.grayscale(fitted)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.18)
    gray = ImageEnhance.Brightness(gray).enhance(0.96)
    return gray.convert("RGBA")


def _vertical_gradient(stops):
    """Build a smooth vertical RGB gradient strip resized to canvas dimensions."""
    strip = Image.new("RGB", (1, HEIGHT))
    pixels = strip.load()
    for y in range(HEIGHT):
        pos = y / max(1, HEIGHT - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if pos <= p1 or i == len(stops) - 2:
                local_t = (pos - p0) / max(1e-6, p1 - p0)
                pixels[0, y] = _lerp_color(c0, c1, local_t)
                break
    return strip.resize((WIDTH, HEIGHT)).convert("RGBA")


def _apply_alpha_ramp(layer, ramp_fn):
    mask = Image.new("L", (1, HEIGHT))
    px = mask.load()
    for y in range(HEIGHT):
        pos = y / max(1, HEIGHT - 1)
        px[0, y] = max(0, min(255, int(round(ramp_fn(pos)))))
    alpha = mask.resize((WIDTH, HEIGHT))
    out = layer.copy()
    out.putalpha(alpha)
    return out


def _draw_background_tiles(canvas, color, base_alpha):
    """Draw subtle rotated diamond/square tiles echoing the reference poster."""
    tiles = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    # (center_x, center_y, size, rotated, alpha_factor)
    specs = [
        (135, 365, 165, True, 0.85),
        (375, 250, 145, False, 0.72),
        (705, 250, 145, False, 0.72),
        (945, 365, 165, True, 0.85),
        (140, 565, 165, True, 0.90),
        (940, 565, 165, True, 0.90),
        (40, 815, 145, False, 0.70),
        (1040, 815, 145, False, 0.70),
        (185, 760, 120, True, 0.45),
        (895, 760, 120, True, 0.45),
        (80, 1015, 150, False, 0.65),
        (1000, 1015, 150, False, 0.65),
    ]
    for cx, cy, size, rotated, factor in specs:
        a = int(round(base_alpha * factor))
        tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        tdraw = ImageDraw.Draw(tile)
        tdraw.rounded_rectangle((0, 0, size - 1, size - 1), radius=8, fill=(*color[:3], a))
        if rotated:
            tile = tile.rotate(45, resample=Image.Resampling.BICUBIC, expand=True)
        tiles.alpha_composite(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)))
    canvas.alpha_composite(tiles)


def _draw_top_scrim_and_purple_wash(base_photo, theme):
    # Subtle side-to-center dark vignette so the face pops in the middle
    dark_top = _vertical_gradient([
        (0.0, theme["top_bg"]),
        (0.36, theme["top_bg"]),
        (1.0, theme["top_bg"]),
    ])
    dark_top = _apply_alpha_ramp(dark_top, lambda p: 238 * ((1 - p / 0.36) ** 1.35) if p < 0.36 else 0)

    # Soft monochrome-to-purple duotone wash rising from the lower half
    purple_wash = _vertical_gradient([
        (0.0, theme["mid_bg"]),
        (0.42, theme["mid_bg"]),
        (0.76, theme["photo_tint"]),
        (1.0, theme["bottom_glow"]),
    ])
    purple_wash = _apply_alpha_ramp(
        purple_wash,
        lambda p: 16 if p < 0.25 else 16 + 215 * (((p - 0.25) / 0.75) ** 1.65),
    )

    # Deep rich purple glow bar at the very bottom footer region
    bottom_solid = _vertical_gradient([
        (0.0, theme["bottom_bg"]),
        (0.6, theme["bottom_bg"]),
        (1.0, theme["bottom_glow"]),
    ])
    bottom_solid = _apply_alpha_ramp(
        bottom_solid,
        lambda p: 0 if p < 0.72 else 225 * (((p - 0.72) / 0.28) ** 1.2),
    )

    # Soft horizontal edge vignette to pull focus toward the portrait center
    vignette_strip = Image.new("L", (WIDTH, 1))
    vpx = vignette_strip.load()
    for x in range(WIDTH):
        dist = abs((x / max(1, WIDTH - 1)) - 0.5) * 2.0
        vpx[x, 0] = int(round(135 * (dist ** 2.2)))
    vignette_alpha = vignette_strip.resize((WIDTH, HEIGHT))
    vignette_layer = Image.new("RGBA", (WIDTH, HEIGHT), (*theme["top_bg"], 255))
    vignette_layer.putalpha(vignette_alpha)

    canvas = base_photo.copy()
    canvas.alpha_composite(vignette_layer)
    canvas.alpha_composite(dark_top)
    canvas.alpha_composite(purple_wash)
    canvas.alpha_composite(bottom_solid)
    return canvas


def _draw_footer_divider(canvas, y, alpha):
    line = Image.new("RGBA", (WIDTH, 3), (0, 0, 0, 0))
    px = line.load()
    margin = int(WIDTH * 0.055)
    span = WIDTH - 2 * margin
    for x in range(margin, WIDTH - margin):
        t = (x - margin) / max(1, span)
        # Fade gently at the left and right edges
        edge = min(t / 0.10, (1.0 - t) / 0.10, 1.0)
        a = int(round(alpha * edge))
        px[x, 1] = (232, 226, 255, a)
        px[x, 0] = (232, 226, 255, int(a * 0.25))
        px[x, 2] = (232, 226, 255, int(a * 0.25))
    canvas.alpha_composite(line, (0, int(y)))


def generate_poster(photo_path, participant_name, template_id, output_path):
    theme = THEMES.get(template_id)
    if theme is None:
        raise ValueError("Unknown poster template.")

    name = (participant_name or "Shiera Participant").strip()[:120]

    # 1. High-contrast monochrome portrait blended into the dark-to-purple gradient
    base_photo = _cover_grayscale(photo_path)
    canvas = _draw_top_scrim_and_purple_wash(base_photo, theme)

    # 2. Subtle geometric rotated square tiles behind header/sides
    _draw_background_tiles(canvas, theme["tile_color"], theme["tile_alpha"])

    # 3. Top header row: exact Shiera™ logo lockup (left) + SEE YOU AT / THE EVENT! (right)
    paste_shiera_lockup(
        canvas,
        x=72,
        y=62,
        mark_size=62,
        font_fn=_font,
        mark_color=theme["header_mark"],
        text_color=theme["header_text"],
    )

    draw = ImageDraw.Draw(canvas)
    cta_font = _font(32, bold=False)
    _draw_spaced_text(draw, WIDTH - 72, 58, "SEE YOU AT", cta_font, theme["header_text"], tracking=2, align="right")
    _draw_spaced_text(draw, WIDTH - 72, 98, "THE EVENT!", cta_font, theme["header_text"], tracking=2, align="right")

    # 4. Signature lower-left stepped role ribbon + accent notch + light participant name card
    card_x = 112
    name_font = _fit_text(draw, name, max_width=760, initial_size=62, bold=False, min_size=32)
    name_bbox = draw.textbbox((0, 0), name, font=name_font)
    name_w = name_bbox[2] - name_bbox[0]
    name_h = name_bbox[3] - name_bbox[1]

    pad_x = 34
    card_w = max(360, min(WIDTH - card_x - 84, name_w + pad_x * 2))
    card_h = max(106, name_h + 44)
    card_y = 978

    ribbon_font = _font(28, bold=False)
    badge_text = theme["badge_label"]
    r_bbox = draw.textbbox((0, 0), badge_text, font=ribbon_font)
    ribbon_w = (r_bbox[2] - r_bbox[0]) + 56
    ribbon_h = 52
    ribbon_y = card_y - ribbon_h

    # Small offset purple square notch at top-right of ribbon (reference signature detail)
    notch_size = 34
    draw.rectangle(
        (card_x + ribbon_w, card_y - notch_size, card_x + ribbon_w + notch_size, card_y),
        fill=theme["notch_bg"],
    )

    # Role ribbon
    draw.rectangle((card_x, ribbon_y, card_x + ribbon_w, card_y), fill=theme["ribbon_bg"])
    r_tx = card_x + 26 - r_bbox[0]
    r_ty = ribbon_y + (ribbon_h - (r_bbox[3] - r_bbox[1])) / 2 - r_bbox[1]
    draw.text((r_tx, r_ty), badge_text, font=ribbon_font, fill=WHITE)

    # Main soft lavender/white name card
    draw.rectangle((card_x, card_y, card_x + card_w, card_y + card_h), fill=theme["card_bg"])
    name_tx = card_x + pad_x - name_bbox[0]
    name_ty = card_y + (card_h - name_h) / 2 - name_bbox[1]
    draw.text((name_tx, name_ty), name, font=name_font, fill=theme["card_text"])

    # 5. Thin glowing horizontal divider above footer
    divider_y = 1176
    _draw_footer_divider(canvas, divider_y, theme["divider_alpha"])

    # 6. Footer: compact Shiera™ lockup (left) + event date & location (right)
    paste_shiera_lockup(
        canvas,
        x=72,
        y=1228,
        mark_size=46,
        font_fn=_font,
        mark_color=theme["footer_mark"],
        text_color=theme["footer_text"],
    )

    draw = ImageDraw.Draw(canvas)
    event_title = (settings.EVENT_NAME or "SHIERA HACKATHON").strip().upper()
    event_meta = f"{settings.EVENT_DATE.strip()}  |  {settings.EVENT_LOCATION.strip()}"
    title_font = _fit_text(draw, event_title, max_width=520, initial_size=26, bold=True, min_size=18)
    meta_font = _fit_text(draw, event_meta, max_width=520, initial_size=21, bold=False, min_size=16)

    _draw_spaced_text(draw, WIDTH - 72, 1220, event_title, title_font, theme["footer_text"], tracking=1, align="right")
    _draw_spaced_text(draw, WIDTH - 72, 1260, event_meta, meta_font, (226, 220, 246, 235), tracking=0, align="right")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output_path, "PNG", optimize=True)
    return output_path
