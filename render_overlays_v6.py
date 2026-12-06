"""Render v6 overlays for the Study in China video with Pango + Noto Naskh Arabic.

BUG FIXED (v5): Noto Sans Arabic draws the three dots of پ as ∵ (ONE dot
on top, TWO below). Behzad says that is "بر عکس" (backwards) — he expects
the traditional Persian/Naskh arrangement ∴ (TWO dots on top, ONE below).
Verified with reference renders: /tmp/pango_pool_sans_crop.png (∵, wrong)
vs /tmp/pango_pool_naskh_crop.png (∴, expected).
FIX: ALL Persian text rendered with Pango (pango-view, the reference-quality
shaper) in "Noto Naskh Arabic Bold". No PIL+raqm, no arabic_reshaper.
Same layout/geometry/colours as v5; only the text rendering path changed.
Outputs: *_v6.png (v3/v4/v5 files untouched).
"""
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw

W, H = 1080, 1920
NAVY = (1, 35, 93)
GOLD = (240, 178, 58)
CREAM = (248, 247, 241)
WHITE = (255, 255, 255)
GRAY = (76, 93, 124)
LIGHT = (232, 236, 242)
ZWNJ = "\u200c"

DIR = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, LC_ALL="C.UTF-8", LANG="C.UTF-8")


def _hex(rgb):
    return "#%02X%02X%02X" % rgb


def render_line(text, font_family, size, fill, rtl):
    """Render ONE line with pango-view -> trimmed RGBA PIL image.

    Font size is in PIXELS (--pixels). Text is passed via a UTF-8 file
    (pango-view reads the text from the positional file argument).
    """
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8",
                                     delete=False) as tf:
        tf.write(text)
        txt_path = tf.name
    out_path = txt_path + ".png"
    cmd = ["pango-view", "--pixels", "--font",
           "%s %d" % (font_family, size),
           "--foreground", _hex(fill), "--background", "transparent",
           "-q", "-o", out_path, txt_path]
    if rtl:
        cmd.insert(1, "--rtl")
    subprocess.run(cmd, check=True, env=ENV,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.unlink(txt_path)
    im = Image.open(out_path).convert("RGBA")
    os.unlink(out_path)
    bbox = im.split()[3].getbbox()
    if bbox is None:
        raise RuntimeError("empty render for %r" % text)
    return im.crop(bbox)


def is_rtl(text):
    return any("\u0600" <= c <= "\u06ff" for c in text)


def fit_line(text, font_family, fill, max_w, start_size):
    """Largest size <= start_size at which the rendered line fits max_w.
    Returns (image, size)."""
    size = start_size
    while size > 20:
        im = render_line(text, font_family, size, fill, is_rtl(text))
        if im.width <= max_w:
            print("  fit %r at %dpx -> %dx%d" % (text, size, im.width, im.height))
            return im, size
        size -= 2
    im = render_line(text, font_family, 20, fill, is_rtl(text))
    print("  fit %r at 20px (min) -> %dx%d" % (text, im.width, im.height))
    return im, 20


def paste_center(base, line_im, cx, y):
    base.alpha_composite(line_im, (int(cx - line_im.width / 2), y))
    return y + line_im.height


def make_bar(path, lines, bar_top, bar_bottom, max_text_w=920):
    """lines: list of (text, fill, start_size). Bar x 60..1020, navy."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, bar_top, 1020, bar_bottom], radius=36,
                        fill=NAVY + (255,))
    rendered = []
    for text, fill, size in lines:
        li, _ = fit_line(text, "Noto Naskh Arabic Bold", fill, max_text_w, size)
        rendered.append(li)
    gap = 14
    total = sum(li.height for li in rendered) + gap * (len(rendered) - 1)
    y = bar_top + (bar_bottom - bar_top - total) // 2
    for li in rendered:
        y = paste_center(im, li, W // 2, y) + gap
    im.save(path)
    print("wrote", path)


# --- caption bars (same geometry as v3/v5) ---
make_bar(DIR + "/bar_levels_v6.png", [
    ("لیسانس، ماستری، دکتورا", WHITE, 64),
    ("دوره یک" + ZWNJ + "ساله زبان چینی", GOLD, 64),
], 1390, 1630)
make_bar(DIR + "/bar_benefits1_v6.png", [
    ("با امکان بورسیه", WHITE, 64),
    ("پروسس کامل از کابل", GOLD, 64),
], 1390, 1630)
make_bar(DIR + "/bar_urgent_v6.png", [
    ("ظرفیت برای سمسترهای 2027", GOLD, 64),
    ("محدود است!", WHITE, 64),
], 1390, 1630)


# --- hook card variants (full navy frames) ---
def hook_card(path, lines):
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle([480, 820, 600, 832], fill=GOLD + (255,))  # gold rule
    y = 900
    for text, fill, size in lines:
        li, _ = fit_line(text, "Noto Naskh Arabic Bold", fill, 960, size)
        y = paste_center(im, li, W // 2, y) + 26
    im.save(path)
    print("wrote", path)


hook1 = ("بدون پول پیش" + ZWNJ + "پرداخت!", GOLD, 92)
hook2 = ("بدون سند تافل و آیلتس!", WHITE, 92)
hook3 = ("پس این فرصت دقیقاً برای توست!", LIGHT, 56)
hook_card(DIR + "/hook_l1_v6.png", [hook1])
hook_card(DIR + "/hook_l12_v6.png", [hook1, hook2])
hook_card(DIR + "/hook_l123_v6.png", [hook1, hook2, hook3])


# --- end card (full cream frame, content vertically centred) ---
def end_card(path):
    im = Image.new("RGBA", (W, H), CREAM + (255,))
    logo = Image.open(DIR + "/logo_transparent.png").convert("RGBA")
    lw = 520
    lh = int(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    lines = [
        ("واتساپ: 0711 613 535", NAVY, 58),
        ("تلفن: 0702 085 262", NAVY, 58),
        ("کابل، چهارراهی پل سرخ، مقابل ملی مارکیت", NAVY, 52),
        ("تعمیر اسلامیک بانک، منزل سوم", NAVY, 52),
        ("info@afghangustar.com", NAVY, 58),
        ("Afghan Gustar Services Company", GRAY, 40),
    ]
    rendered = []
    for text, fill, size in lines:
        if is_rtl(text):
            li, _ = fit_line(text, "Noto Naskh Arabic Bold", fill, 960, size)
        else:
            li, _ = fit_line(text, "DejaVu Sans Bold", fill, 960, size)
        rendered.append(li)
    gap = 30
    block = lh + 70 + sum(li.height for li in rendered) + gap * (len(rendered) - 1)
    y0 = (H - block) // 2
    im.alpha_composite(logo, ((W - lw) // 2, y0))
    y = y0 + lh + 70
    for li in rendered:
        y = paste_center(im, li, W // 2, y) + gap
    im.save(path)
    print("wrote", path)


end_card(DIR + "/card_end_v6.png")
print("ALL V6 OVERLAYS DONE")
