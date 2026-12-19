from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from django.conf import settings
from .branding import (
    CORBEAU,
    GLOOMY_PURPLE,
    GREY_DAWN,
    PLASTER,
    WHITE,
    paste_shiera_lockup,
)

WIDTH, HEIGHT = 1080, 1350


def _font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def _cover(photo):
    photo = ImageOps.exif_transpose(photo).convert("RGB")
    return ImageOps.fit(photo, (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS, centering=(0.5, 0.42)).convert("RGBA")


def _gradient(image, top_alpha=35, bottom_alpha=235, color=(18, 9, 40)):
    # Corbeau gradient overlay for high-contrast Shiera™ logo & typography.
    strip = Image.new("RGBA", (1, HEIGHT))
    pixels = strip.load()
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        alpha = int(top_alpha + (bottom_alpha - top_alpha) * (t ** 1.7))
        pixels[0, y] = (*color, alpha)
    overlay = strip.resize((WIDTH, HEIGHT))
    return Image.alpha_composite(image, overlay)


def _fit_text(draw, text, max_width, initial_size, bold=True, min_size=28):
    size = initial_size
    while size > min_size:
        font = _font(size, bold)
        if draw.textbbox((0, 0), text, font=font)[2] <= max_width:
            return font
        size -= 2
    return _font(min_size, bold)


def generate_poster(photo_path, participant_name, template_id, output_path):
    with Image.open(photo_path) as source:
        image = _cover(source)

    name = (participant_name or "Shiera Participant").strip()[:120]

    if template_id == "cinematic":
        image = _gradient(image, 55, 240, color=CORBEAU[:3])
        paste_shiera_lockup(image, 76, 68, 66, _font, mark_color=GLOOMY_PURPLE, text_color=PLASTER)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((76, 760, 500, 824), radius=32, fill=(*PLASTER[:3], 245))
        draw.text((99, 775), "ACCEPTED PARTICIPANT", font=_font(27, True), fill=CORBEAU)
        draw.text((76, 880), "I'm joining", font=_font(48), fill=GREY_DAWN)
        draw.text((76, 948), settings.EVENT_NAME, font=_fit_text(draw, settings.EVENT_NAME, 930, 76), fill=WHITE)
        draw.text((76, 1080), name, font=_fit_text(draw, name, 930, 58), fill=PLASTER)
        draw.text(
            (76, 1170),
            f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}",
            font=_fit_text(draw, f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}", 930, 30, False, 22),
            fill=GREY_DAWN,
        )
        draw.rectangle((0, 1300, WIDTH, HEIGHT), fill=PLASTER)
        draw.text((76, 1310), settings.EVENT_TAGLINE.upper(), font=_font(22, True), fill=CORBEAU)

    elif template_id == "bold":
        image = _gradient(image, 60, 235, color=CORBEAU[:3])
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, WIDTH, 22), fill=GLOOMY_PURPLE)
        paste_shiera_lockup(image, 68, 76, 66, _font, mark_color=GLOOMY_PURPLE, text_color=PLASTER)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((68, 730, 490, 800), radius=8, fill=GLOOMY_PURPLE)
        draw.text((90, 746), "OFFICIALLY IN", font=_font(31, True), fill=WHITE)
        draw.text((68, 845), "I'M", font=_font(68, True), fill=WHITE)
        draw.text((68, 910), "JOINING", font=_font(112, True), fill=GLOOMY_PURPLE)
        draw.text((68, 1050), settings.EVENT_NAME, font=_fit_text(draw, settings.EVENT_NAME, 930, 54), fill=WHITE)
        draw.text((68, 1130), name, font=_fit_text(draw, name, 930, 48), fill=PLASTER)
        draw.text(
            (68, 1200),
            f"{settings.EVENT_DATE}  •  {settings.EVENT_LOCATION}",
            font=_fit_text(draw, f"{settings.EVENT_DATE}  •  {settings.EVENT_LOCATION}", 930, 27, False, 20),
            fill=GREY_DAWN,
        )
        draw.rectangle((0, 1300, WIDTH, HEIGHT), fill=GLOOMY_PURPLE)
        draw.text((68, 1310), settings.EVENT_TAGLINE.upper(), font=_font(22, True), fill=WHITE)

    elif template_id == "minimal":
        image = Image.alpha_composite(image, Image.new("RGBA", image.size, (*CORBEAU[:3], 42)))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((55, 740, 1025, 1280), radius=24, fill=(*PLASTER[:3], 246))
        paste_shiera_lockup(image, 95, 780, 54, _font, mark_color=GLOOMY_PURPLE, text_color=CORBEAU)
        draw = ImageDraw.Draw(image)
        muted = (79, 70, 104, 255)
        draw.text((95, 855), "SHIERA / PARTICIPANT", font=_font(24, True), fill=muted)
        draw.text((95, 905), "ACCEPTED.", font=_font(83, True), fill=CORBEAU)
        draw.text((95, 1015), name, font=_fit_text(draw, name, 870, 58), fill=CORBEAU)
        draw.text((95, 1105), settings.EVENT_NAME, font=_fit_text(draw, settings.EVENT_NAME, 870, 43), fill=CORBEAU)
        draw.text(
            (95, 1175),
            f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}",
            font=_fit_text(draw, f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}", 870, 27, False, 20),
            fill=muted,
        )
        draw.rectangle((55, 1240, 1025, 1252), fill=GLOOMY_PURPLE)
    else:
        raise ValueError("Unknown poster template.")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(output_path, "PNG", optimize=True)
    return output_path
