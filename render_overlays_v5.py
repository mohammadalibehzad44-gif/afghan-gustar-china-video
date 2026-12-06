"""Render FIXED v5 overlays for the Study in China video.

BUG FIXED (v3/v4): PIL + raqm (HarfBuzz) shaping with Noto Sans Arabic
displaced the DOTS of Persian letters horizontally (e.g. in "بدون پول
پیش‌پرداخت!" the 3 dots of ش sat over the ی, the dots of پ/ی were shifted
toward the word start). language="fa" vs "ar" made no difference (byte
identical output); Noto Naskh Arabic + raqm was better but still shifted.
FIX: arabic_reshaper + python-bidi (presentation forms — dots are baked
into the glyphs, so they cannot drift), drawn with plain PIL (NO raqm).
Same Noto fonts, sizes, colours, layout and positions as v3.
Outputs: *_v5.png (v3 files untouched).
"""
import os

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
NAVY = (1, 35, 93, 255)
GOLD = (240, 178, 58, 255)
CREAM = (248, 247, 241, 255)
WHITE = (255, 255, 255, 255)
GRAY = (76, 93, 124, 255)
ZWNJ = "\u200c"

SANS_B = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
SANS_XB = "/usr/share/fonts/truetype/noto/NotoSansArabic-ExtraBold.ttf"
NASKH_B = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
# Noto Sans Arabic has NO Latin glyphs (verified via cmap) — v3 used DejaVu
# Sans Bold for the Latin lines (see render_endcard_v3.py); keep that.
LATIN_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

DIR = os.path.dirname(os.path.abspath(__file__))

_RESHAPER = arabic_reshaper.ArabicReshaper(configuration={
    "delete_harakat": False,   # keep the tanwin in "دقیقاً"
    "support_ligatures": True,
    "support_zwnj": True,
})

def visual(text):
    """Logical RTL string -> visual-order string with presentation forms."""
    return get_display(_RESHAPER.reshape(text))

def is_rtl(text):
    return any("\u0600" <= c <= "\u06ff" for c in text)

def font(path, size):
    # BASIC layout engine: NO raqm/bidi. The strings we draw are already in
    # visual order (arabic_reshaper + python-bidi). Pillow's default raqm
    # engine would run the bidi algorithm a SECOND time and reverse the
    # word order back (verified: hook line came out mirrored).
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.BASIC)

def fit_font(path, text, max_w, start_size):
    """Largest size <= start_size at which the (reshaped) text fits max_w."""
    v = visual(text) if is_rtl(text) else text
    size = start_size
    while size > 20:
        f = font(path, size)
        tmp = Image.new("RGBA", (10, 10))
        d = ImageDraw.Draw(tmp)
        bbox = d.textbbox((0, 0), v, font=f)
        if bbox[2] - bbox[0] <= max_w:
            return f
        size -= 2
    return font(path, 20)

def draw_center(draw, cx, y, text, f, fill):
    """Draw text centred at (cx, y=top). Returns bottom y. RTL via reshaper."""
    v = visual(text) if is_rtl(text) else text
    bbox = draw.textbbox((0, 0), v, font=f)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((cx - w / 2 - bbox[0], y - bbox[1]), v, font=f, fill=fill)
    return y + h

def rounded_bar(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)

def make_bar(path, lines, bar_top, bar_bottom, max_text_w=920):
    """lines: list of (text, fill, start_size, font_path). Bar x 60..1020."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rounded_bar(d, [60, bar_top, 1020, bar_bottom], 36, NAVY)
    fonts, heights = [], []
    for text, fill, size, fpath in lines:
        f = fit_font(fpath, text, max_text_w, size)
        fonts.append(f)
        v = visual(text) if is_rtl(text) else text
        tmp = Image.new("RGBA", (10, 10))
        dd = ImageDraw.Draw(tmp)
        bb = dd.textbbox((0, 0), v, font=f)
        heights.append(bb[3] - bb[1])
    gap = 14
    total = sum(heights) + gap * (len(lines) - 1)
    y = bar_top + (bar_bottom - bar_top - total) // 2
    for (text, fill, size, fpath), f, hh in zip(lines, fonts, heights):
        y = draw_center(d, W // 2, y, text, f, fill) + gap
    im.save(path)
    print("wrote", path)

# --- caption bars (same geometry as v3) ---
make_bar(DIR + "/bar_levels_v5.png", [
    ("لیسانس، ماستری، دکتورا", WHITE, 64, SANS_B),
    (("دوره یک" + ZWNJ + "ساله زبان چینی"), GOLD, 64, SANS_B),
], 1390, 1630)
make_bar(DIR + "/bar_benefits1_v5.png", [
    ("با امکان بورسیه", WHITE, 64, SANS_B),
    ("پروسس کامل از کابل", GOLD, 64, SANS_B),
], 1390, 1630)
make_bar(DIR + "/bar_urgent_v5.png", [
    ("ظرفیت برای سمسترهای 2027", GOLD, 64, SANS_B),
    ("محدود است!", WHITE, 64, SANS_B),
], 1390, 1630)

# --- hook card variants (full navy frames) ---
def hook_card(path, lines):
    im = Image.new("RGBA", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.rectangle([480, 820, 600, 832], fill=GOLD)  # gold rule
    y = 900
    for text, fill, size, fpath in lines:
        f = fit_font(fpath, text, 960, size)
        y = draw_center(d, W // 2, y, text, f, fill) + 26
    im.save(path)
    print("wrote", path)

hook1 = ("بدون پول پیش" + ZWNJ + "پرداخت!", GOLD, 92, SANS_XB)
hook2 = ("بدون سند تافل و آیلتس!", WHITE, 92, SANS_XB)
hook3 = ("پس این فرصت دقیقاً برای توست!", (232, 236, 242, 255), 56, SANS_B)
hook_card(DIR + "/hook_l1_v5.png", [hook1])
hook_card(DIR + "/hook_l12_v5.png", [hook1, hook2])
hook_card(DIR + "/hook_l123_v5.png", [hook1, hook2, hook3])

def draw_phone_line(draw, cx, y, text, f, fill):
    """Line like 'واتساپ: 0711 613 535'. python-bidi reverses the order of
    space-separated digit groups ('535 613 0711'), so compose manually:
    number (LTR) on the left, reshaped label (with colon) on the right.
    Returns bottom y."""
    label, number = text.split(": ", 1)
    label_v = visual(label + ":")
    gap = 24
    tmp = Image.new("RGBA", (10, 10))
    dd = ImageDraw.Draw(tmp)
    bb_num = dd.textbbox((0, 0), number, font=f)
    bb_lab = dd.textbbox((0, 0), label_v, font=f)
    w_num = bb_num[2] - bb_num[0]
    w_lab = bb_lab[2] - bb_lab[0]
    total = w_num + gap + w_lab
    x = cx - total / 2
    h = max(bb_num[3] - bb_num[1], bb_lab[3] - bb_lab[1])
    draw.text((x - bb_num[0], y - bb_num[1]), number, font=f, fill=fill)
    draw.text((x + w_num + gap - bb_lab[0], y - bb_lab[1]), label_v, font=f, fill=fill)
    return y + h

# --- end card (full cream frame, content vertically centred) ---
def end_card(path):
    im = Image.new("RGBA", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    logo = Image.open(DIR + "/logo_transparent.png").convert("RGBA")
    lw = 520
    lh = int(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    lines = [
        ("واتساپ: 0711 613 535", NAVY, 58, NASKH_B),
        ("تلفن: 0702 085 262", NAVY, 58, NASKH_B),
        ("کابل، چهارراهی پل سرخ، مقابل ملی مارکیت", NAVY, 52, NASKH_B),
        ("تعمیر اسلامیک بانک، منزل سوم", NAVY, 52, NASKH_B),
        ("info@afghangustar.com", NAVY, 58, LATIN_B),
        ("Afghan Gustar Services Company", GRAY, 40, LATIN_B),
    ]
    fonts, heights = [], []
    for text, fill, size, fpath in lines:
        f = fit_font(fpath, text, 960, size)
        fonts.append(f)
        v = visual(text) if is_rtl(text) else text
        tmp = Image.new("RGBA", (10, 10))
        dd = ImageDraw.Draw(tmp)
        bb = dd.textbbox((0, 0), v, font=f)
        heights.append(bb[3] - bb[1])
    gap = 30
    block = lh + 70 + sum(heights) + gap * (len(lines) - 1)
    y0 = (H - block) // 2
    im.paste(logo, ((W - lw) // 2, y0), logo)
    y = y0 + lh + 70
    for (text, fill, size, fpath), f in zip(lines, fonts):
        if ": " in text and any(ch.isdigit() for ch in text):
            y = draw_phone_line(d, W // 2, y, text, f, fill) + gap
        else:
            y = draw_center(d, W // 2, y, text, f, fill) + gap
    im.save(path)
    print("wrote", path)

end_card(DIR + "/card_end_v5.png")
