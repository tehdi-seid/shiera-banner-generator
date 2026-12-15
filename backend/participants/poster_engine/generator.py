from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from django.conf import settings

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

def _gradient(image, top_alpha=0, bottom_alpha=220):
    # Build a 1-pixel-wide alpha gradient and scale it across the poster.
    strip = Image.new("RGBA", (1, HEIGHT))
    pixels = strip.load()
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        alpha = int(top_alpha + (bottom_alpha - top_alpha) * (t ** 1.7))
        pixels[0, y] = (5, 8, 15, alpha)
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

    draw = ImageDraw.Draw(image)
    white = (255, 255, 255, 255)
    soft = (235, 238, 245, 255)
    name = (participant_name or "Hackathon Participant").strip()[:120]

    if template_id == "cinematic":
        image = _gradient(image, 15, 235)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((76, 760, 500, 824), radius=32, fill=(255, 255, 255, 245))
        draw.text((99, 775), "ACCEPTED PARTICIPANT", font=_font(27, True), fill=(15, 18, 25, 255))
        draw.text((76, 880), "I'm joining", font=_font(48), fill=soft)
        draw.text((76, 948), settings.EVENT_NAME, font=_fit_text(draw, settings.EVENT_NAME, 930, 76), fill=white)
        draw.text((76, 1080), name, font=_fit_text(draw, name, 930, 58), fill=white)
        draw.text((76, 1170), f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}", font=_fit_text(draw, f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}", 930, 30, False, 22), fill=soft)
        draw.rectangle((0, 1300, WIDTH, HEIGHT), fill=(248, 246, 238, 255))
        draw.text((76, 1310), settings.EVENT_TAGLINE.upper(), font=_font(22, True), fill=(20, 25, 35, 255))

    elif template_id == "bold":
        image = _gradient(image, 0, 175)
        draw = ImageDraw.Draw(image)
        accent = (200, 255, 61, 255)
        draw.rectangle((0, 0, WIDTH, 22), fill=accent)
        draw.rounded_rectangle((68, 730, 490, 800), radius=8, fill=accent)
        draw.text((90, 746), "OFFICIALLY IN", font=_font(31, True), fill=(10, 15, 12, 255))
        draw.text((68, 845), "I'M", font=_font(68, True), fill=white)
        draw.text((68, 910), "JOINING", font=_font(112, True), fill=accent)
        draw.text((68, 1050), settings.EVENT_NAME, font=_fit_text(draw, settings.EVENT_NAME, 930, 54), fill=white)
        draw.text((68, 1130), name, font=_fit_text(draw, name, 930, 48), fill=white)
        draw.text((68, 1200), f"{settings.EVENT_DATE}  •  {settings.EVENT_LOCATION}", font=_fit_text(draw, f"{settings.EVENT_DATE}  •  {settings.EVENT_LOCATION}", 930, 27, False, 20), fill=soft)
        draw.rectangle((0, 1300, WIDTH, HEIGHT), fill=accent)
        draw.text((68, 1310), settings.EVENT_TAGLINE.upper(), font=_font(22, True), fill=(10, 15, 12, 255))

    elif template_id == "minimal":
        # A light editorial panel makes this design visibly distinct.
        image = Image.alpha_composite(image, Image.new("RGBA", image.size, (0, 0, 0, 35)))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((55, 780, 1025, 1280), radius=24, fill=(248, 249, 252, 242))
        navy = (20, 31, 52, 255)
        muted = (77, 89, 108, 255)
        draw.text((95, 825), "HACKATHON / PARTICIPANT", font=_font(25, True), fill=muted)
        draw.text((95, 890), "ACCEPTED.", font=_font(83, True), fill=navy)
        draw.text((95, 1000), name, font=_fit_text(draw, name, 870, 58), fill=navy)
        draw.text((95, 1095), settings.EVENT_NAME, font=_fit_text(draw, settings.EVENT_NAME, 870, 43), fill=navy)
        draw.text((95, 1170), f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}", font=_fit_text(draw, f"{settings.EVENT_DATE}  |  {settings.EVENT_LOCATION}", 870, 27, False, 20), fill=muted)
        draw.rectangle((55, 1240, 1025, 1250), fill=(39, 105, 214, 255))
    else:
        raise ValueError("Unknown poster template.")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(output_path, "PNG", optimize=True)
    return output_path
