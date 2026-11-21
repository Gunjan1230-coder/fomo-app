"""Drawing helpers (no Streamlit needed): round cartoon avatars and the downloadable PNG share card.
Only needs Pillow + numpy, which Streamlit already installs."""
import base64
import io
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# (background, skin, hair, hair style, glasses, beard, shirt)
AVATAR_SPECS = [
    ("#c9b60b", "#e8b98a", "#2b2b2b", "short", "sun", False, "#2d3142"),
    ("#1fa3c4", "#e8b98a", "#6b4a32", "bald", "round", False, "#1d3557"),
    ("#ef8a1f", "#c68642", "#1a1a1a", "short", "none", True, "#2d6a4f"),
    ("#52c7c4", "#f1c9a5", "#5a3825", "long", "none", False, "#e76f51"),
    ("#7b6cf0", "#f1c9a5", "#d9a441", "side", "none", False, "#ffffff"),
    ("#2d7ff9", "#8d5524", "#1a1a1a", "bun", "none", False, "#f4a261"),
    ("#f08060", "#8d5524", "#1a1a1a", "curly", "none", True, "#264653"),
    ("#f2c94c", "#f1c9a5", "#1a1a1a", "bob", "none", False, "#e63946"),
    ("#6ab0f5", "#e8b98a", "#7b3f00", "side", "sun", False, "#e9c46a"),
    ("#3dbb8a", "#c68642", "#2b2b2b", "long", "none", False, "#3a0ca3"),
    ("#7e5c9e", "#f1c9a5", "#e4e4e4", "short", "round", True, "#2b2d42"),
    ("#7b73f2", "#f1c9a5", "#3b2a20", "short", "none", False, "#f8f9fa"),
    ("#b0308a", "#8d5524", "#101010", "short", "none", True, "#e5e5e5"),
    ("#9d78c2", "#f1c9a5", "#f2d16b", "bob", "none", False, "#ef476f"),
    ("#7a3b3b", "#f1c9a5", "#c0502b", "long", "none", False, "#118ab2"),
    ("#e76f51", "#e8b98a", "#1a1a1a", "bun", "round", False, "#ffffff"),
    ("#2a9d8f", "#c68642", "#101010", "curly", "none", False, "#f4a261"),
    ("#8338ec", "#f1c9a5", "#101010", "side", "none", True, "#ffbe0b"),
]


def _shade(hex_colour, k):
    h = hex_colour.lstrip("#")
    return tuple(max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (0, 2, 4))


def draw_avatar(idx, px=160):
    """Round flat-style avatar. idx=None gives the grey 'nobody picked yet' silhouette."""
    S = px * 4
    B = lambda x0, y0, x1, y1: (x0 * S, y0 * S, x1 * S, y1 * S)
    if idx is None:
        layer = Image.new("RGBA", (S, S), (201, 205, 214, 255))
        d = ImageDraw.Draw(layer)
        d.ellipse(B(.12, .72, .88, 1.3), fill="white")
        d.ellipse(B(.34, .22, .66, .60), fill="white")
    else:
        bg, skin, hair, style, glasses, beard, shirt = AVATAR_SPECS[idx % len(AVATAR_SPECS)]
        dark = _shade(skin, .86)
        layer = Image.new("RGBA", (S, S), bg)
        d = ImageDraw.Draw(layer)
        # hair behind the head
        if style == "long":
            d.ellipse(B(.26, .17, .74, .82), fill=hair)
        elif style == "bob":
            d.rounded_rectangle(B(.28, .20, .72, .64), radius=S * .10, fill=hair)
        elif style == "curly":
            for a in range(0, 360, 30):
                import math
                cx, cy = .5 + .20 * math.cos(math.radians(a)), .36 + .20 * math.sin(math.radians(a))
                d.ellipse(B(cx - .085, cy - .085, cx + .085, cy + .085), fill=hair)
        # body, neck, head
        d.ellipse(B(.10, .70, .90, 1.30), fill=shirt)
        d.rectangle(B(.43, .52, .57, .75), fill=dark)
        d.polygon([(S * .42, S * .72), (S * .58, S * .72), (S * .5, S * .84)], fill=dark)
        d.ellipse(B(.305, .38, .345, .50), fill=skin)
        d.ellipse(B(.655, .38, .695, .50), fill=skin)
        d.ellipse(B(.335, .23, .665, .63), fill=skin)
        # hair in front
        if style in ("short", "side", "long", "bun", "bob", "curly"):
            d.pieslice(B(.315, .195, .685, .56), 180, 360, fill=hair)
        if style == "side":
            d.ellipse(B(.33, .20, .58, .37), fill=hair)
        if style == "bun":
            d.ellipse(B(.42, .08, .58, .24), fill=hair)
        if style == "curly":
            for cx in (.38, .46, .54, .62):
                d.ellipse(B(cx - .06, .17, cx + .06, .29), fill=hair)
        if style == "bob":
            d.rounded_rectangle(B(.305, .28, .36, .56), radius=S * .02, fill=hair)
            d.rounded_rectangle(B(.64, .28, .695, .56), radius=S * .02, fill=hair)
        # face
        ink = (43, 43, 58)
        if glasses == "sun":
            d.rounded_rectangle(B(.365, .40, .495, .485), radius=S * .03, fill=ink)
            d.rounded_rectangle(B(.505, .40, .635, .485), radius=S * .03, fill=ink)
            d.line([(S * .49, S * .42), (S * .51, S * .42)], fill=ink, width=int(S * .012))
        else:
            for cx in (.435, .565):
                d.ellipse(B(cx - .016, .428, cx + .016, .46), fill=ink)
            if glasses == "round":
                w = int(S * .011)
                d.ellipse(B(.37, .395, .495, .495), outline=ink, width=w)
                d.ellipse(B(.505, .395, .63, .495), outline=ink, width=w)
                d.line([(S * .495, S * .44), (S * .505, S * .44)], fill=ink, width=w)
        if beard:
            d.pieslice(B(.325, .30, .675, .67), 0, 180, fill=hair)
            d.arc(B(.44, .53, .56, .60), 20, 160, fill=_shade(skin, 1.05), width=int(S * .012))
        else:
            d.ellipse(B(.485, .49, .515, .52), fill=dark)
            d.arc(B(.44, .52, .56, .60), 20, 160, fill=(122, 59, 59), width=int(S * .012))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, S - 1, S - 1), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(layer, (0, 0), mask)
    return out.resize((px, px), Image.LANCZOS)


def avatar_png(idx, px=160):
    buf = io.BytesIO()
    draw_avatar(idx, px).save(buf, "PNG")
    return buf.getvalue()


def avatar_b64(idx, px=160):
    return base64.b64encode(avatar_png(idx, px)).decode()


# ------------------------------------------------------------------ share card (PNG)
_BOLD = ["DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf"]
_REG = ["DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "arial.ttf", "Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"]


def _font(size, bold=False):
    names = list(_BOLD if bold else _REG)
    try:                                           # matplotlib ships DejaVu, handy on minimal servers
        import matplotlib
        d = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
        names.append(os.path.join(d, "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"))
    except Exception:
        pass
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except Exception:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _gradient(w, h, colours):
    a, b, c = (np.array(_hex(x), dtype=float) for x in colours)
    ys, xs = np.mgrid[0:h, 0:w]
    t = ((xs / w) * .55 + (ys / h) * .45)[..., None]
    arr = np.where(t < .5, a + (b - a) * (t / .5), b + (c - b) * ((t - .5) / .5))
    return Image.fromarray(arr.astype("uint8"), "RGB").convert("RGBA")


def _over(img, fn):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(layer))
    return Image.alpha_composite(img, layer)


def _centre(d, text, y, font, fill, W):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill)


def make_card_png(colours, name, avatar_idx, year, title, chips, habits, date_str):
    """chips: list of strings or None | habits: list of strings or None | name: string or None. Returns PNG bytes."""
    W, HMAX, pad = 1080, 2000, 70
    img = _gradient(W, HMAX, colours)
    img = _over(img, lambda d: [d.ellipse((-180, -180, 360, 360), fill=(255, 255, 255, 40)),
                                d.ellipse((760, 260, 1300, 800), fill=(255, 255, 255, 30)),
                                d.ellipse((-140, 900, 320, 1360), fill=(255, 255, 255, 26))])
    d = ImageDraw.Draw(img)
    y = 80
    _centre(d, "FOMOMETER  ·  MY CHECK-IN", y, _font(30, True), (255, 255, 255), W)
    y += 90
    av = draw_avatar(avatar_idx, 300)
    img = _over(img, lambda dd: dd.ellipse((W / 2 - 165, y - 15, W / 2 + 165, y + 315), fill=(255, 255, 255, 255)))
    img.alpha_composite(av.resize((300, 300), Image.LANCZOS), (int(W / 2 - 150), y))
    d = ImageDraw.Draw(img)
    y += 350
    if name:
        _centre(d, name, y, _font(78, True), (255, 255, 255), W)
        y += 100
        if year:
            _centre(d, year, y, _font(36), (255, 255, 255), W)
            y += 60
    y += 20
    tf = _font(52, True)
    tw = d.textlength(title, font=tf)
    box = (W / 2 - tw / 2 - 50, y, W / 2 + tw / 2 + 50, y + 100)
    d.rounded_rectangle(box, radius=50, fill=(255, 255, 255))
    d.text((W / 2 - tw / 2, y + 17), title, font=tf, fill=_hex(colours[1]))
    y += 150
    if chips:
        cf = _font(38, True)
        for c in chips:
            img = _over(img, lambda dd: dd.rounded_rectangle((pad, y, W - pad, y + 100), radius=50,
                                                              fill=(255, 255, 255, 70), outline=(255, 255, 255, 150), width=3))
            d = ImageDraw.Draw(img)
            _centre(d, c, y + 26, cf, (255, 255, 255), W)
            y += 122
        y += 20
    if habits:
        d.text((pad + 10, y), "My top habits", font=_font(46, True), fill=(255, 255, 255))
        y += 80
        hf = _font(40)
        for i, h in enumerate(habits):
            d.ellipse((pad + 10, y + 8, pad + 58, y + 56), fill=(255, 255, 255))
            nf = _font(30, True)
            d.text((pad + 34 - d.textlength(str(i + 1), font=nf) / 2, y + 13), str(i + 1), font=nf, fill=_hex(colours[1]))
            d.text((pad + 85, y + 3), h, font=hf, fill=(255, 255, 255))
            y += 78
        y += 10
    y += 20
    _centre(d, f"{date_str}  ·  made with FoMOMeter", y, _font(28), (255, 255, 255), W)
    y += 90
    img = img.crop((0, 0, W, y))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.size[0] - 1, img.size[1] - 1), radius=64, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    buf = io.BytesIO()
    out.save(buf, "PNG")
    return buf.getvalue()
