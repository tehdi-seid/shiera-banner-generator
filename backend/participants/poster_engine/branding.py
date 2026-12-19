from PIL import Image, ImageDraw

# Shiera™ Style Guide Brand Colors (page 7)
GLOOMY_PURPLE = (135, 99, 217, 255)   # #8763D9
CORBEAU = (18, 9, 40, 255)            # #120928
GREY_DAWN = (185, 193, 206, 255)      # #B9C1CE
PLASTER = (234, 234, 234, 255)        # #EAEAEA
BLACK_WASH = (12, 13, 14, 255)        # #0C0D0E
WHITE = (255, 255, 255, 255)

_TOP_PATH_CMDS = [
    ("M", 50.0, 12.2),
    ("C", 55.2, 7.0, 66.2, 6.8, 73.6, 14.2),
    ("L", 85.4, 26.0),
    ("C", 92.2, 32.8, 94.0, 41.2, 91.6, 46.8),
    ("C", 90.8, 48.2, 88.8, 48.6, 86.2, 48.4),
    ("C", 79.0, 48.0, 74.5, 47.4, 71.0, 45.8),
    ("C", 61.5, 41.5, 54.0, 34.2, 50.0, 24.5),
    ("C", 46.0, 34.2, 38.5, 41.5, 29.0, 45.8),
    ("C", 25.5, 47.4, 21.0, 48.0, 13.8, 48.4),
    ("C", 11.2, 48.6, 9.2, 48.2, 8.4, 46.8),
    ("C", 6.0, 41.2, 7.8, 32.8, 14.6, 26.0),
    ("L", 26.4, 14.2),
    ("C", 33.8, 6.8, 44.8, 7.0, 50.0, 12.2),
    ("Z",),
]


def _sample_path(cmds, mirror_y=False, scale=1.0, offset=(0.0, 0.0), steps=28):
    def tx(x, y):
        if mirror_y:
            y = 100.0 - y
        return (offset[0] + x * scale, offset[1] + y * scale)

    pts = []
    cur = (0.0, 0.0)
    for cmd in cmds:
        op = cmd[0]
        if op in ("M", "L"):
            cur = (cmd[1], cmd[2])
            pts.append(tx(*cur))
        elif op == "C":
            p0 = cur
            p1 = (cmd[1], cmd[2])
            p2 = (cmd[3], cmd[4])
            p3 = (cmd[5], cmd[6])
            for i in range(1, steps + 1):
                t = i / steps
                mt = 1.0 - t
                x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
                y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
                pts.append(tx(x, y))
            cur = p3
    return pts


def render_shiera_mark(size, color=GLOOMY_PURPLE):
    """Render the anti-aliased Shiera™ icon mark as a transparent RGBA Pillow image."""
    supersample = 4
    ss = size * supersample
    mask = Image.new("L", (ss, ss), 0)
    draw = ImageDraw.Draw(mask)
    scale = ss / 100.0
    draw.polygon(_sample_path(_TOP_PATH_CMDS, mirror_y=False, scale=scale), fill=255)
    draw.polygon(_sample_path(_TOP_PATH_CMDS, mirror_y=True, scale=scale), fill=255)

    rgba = color if len(color) == 4 else (*color, 255)
    icon = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    fill_layer = Image.new("RGBA", (ss, ss), rgba)
    icon.paste(fill_layer, (0, 0), mask)
    return icon.resize((size, size), Image.Resampling.LANCZOS)


def paste_shiera_lockup(canvas, x, y, mark_size, font_fn, mark_color=GLOOMY_PURPLE, text_color=PLASTER):
    """Paste the Shiera™ full horizontal logo lockup (mark + wordmark + TM) onto an RGBA canvas."""
    mark = render_shiera_mark(mark_size, mark_color)
    canvas.alpha_composite(mark, (int(x), int(y)))

    draw = ImageDraw.Draw(canvas)
    word_font = font_fn(int(round(mark_size * 0.78)), bold=False)
    tm_font = font_fn(max(10, int(round(mark_size * 0.16))), bold=False)

    word_x = x + mark_size + int(round(mark_size * 0.24))
    bbox = draw.textbbox((0, 0), "Shiera", font=word_font)
    text_h = bbox[3] - bbox[1]
    word_y = y + (mark_size - text_h) / 2 - bbox[1]
    draw.text((word_x, word_y), "Shiera", font=word_font, fill=text_color)

    word_right = word_x + draw.textbbox((0, 0), "Shiera", font=word_font)[2]
    draw.text((word_right + 3, word_y + bbox[1] + int(round(mark_size * 0.04))), "TM", font=tm_font, fill=text_color)
