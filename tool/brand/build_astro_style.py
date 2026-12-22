"""EmuGider logosunu EmuAstro ile birebir aynı tasarımda, EmuGider renkleriyle üretir.

EmuAstro'nun logo katmanlarını (EMU, altın yay) alır; EMU harflerini kâğıt para
beyazına boyar, zemin banknot yeşili olur. Altına EmuAstro'daki "— A S T R O —"
ile aynı ölçüde "— G İ D E R —" çizilir. Parıltı yok, para yok.

    python tool/brand/build_astro_style.py ../emuastro

Üretilenler:
  * assets/images/brand/splash/{emu,arc,gider}.png   (900x897 açılış katmanları)
  * iOS AppIcon + LaunchImage, Android mipmap/drawable ikonları, colors.xml
  * tool/brand/icon_preview.png
"""

from __future__ import annotations

import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "images", "brand", "splash")
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")
FONTS = os.path.join(ROOT, "tool", "brand", "fonts")

BACKGROUND = (0x0E, 0x3B, 0x2C)  # banknot yeşili (tasarım EmuAstro, renk EmuGider)
EMU_TINT = (0xF4, 0xF1, 0xE8)    # EMU harfleri: kâğıt para beyazı (EmuAstro'da pembe)
CREAM = (0xF8, 0xE9, 0xD4)
GOLD = (0xE2, 0xA9, 0x3A)
WORD = "GİDER"


def spaced_word(width: int, height: int, font_px: float, spacing: float,
                rule: float, gap: float, rule_h: float, center_y: float,
                weight: str) -> Image.Image:
    """Ortalanmış "— G İ D E R —" (4 kat çözünürlükte çizip küçültür)."""
    s = 4
    img = Image.new("RGBA", (width * s, height * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(os.path.join(FONTS, f"Figtree-{weight}.ttf"),
                              round(font_px * s))
    boxes = [font.getbbox(ch) for ch in WORD]
    widths = [b[2] - b[0] for b in boxes]
    letters = sum(widths) + spacing * s * (len(WORD) - 1)
    _, et, _, eb = font.getbbox("E")
    top = center_y * s - (eb - et) / 2
    x0 = (width * s - letters) / 2
    x = x0
    for ch, b, w in zip(WORD, boxes, widths):
        d.text((x - b[0], top - et), ch, font=font, fill=(*CREAM, 255))
        x += w + spacing * s
    mid = center_y * s
    for side in (-1, 1):
        start = x0 - gap * s if side < 0 else x0 + letters + gap * s
        length = rule * s
        for i in range(int(length)):
            a = int(255 * min(1, 1.6 * (1 - i / length)))
            px = start + side * i
            d.line([(px, mid - rule_h * s / 2), (px, mid + rule_h * s / 2)],
                   fill=(*GOLD, a))
    return img.resize((width, height), Image.LANCZOS)


def word_layer(path_out: str) -> None:
    """EmuAstro intro.dart `_AstroWord` son karesiyle aynı ölçüler (w = 900)."""
    w, h = 900, 897
    font_px = w * 0.1
    # Alignment(0, .9): satır yüksekliği = font_px (height: 1).
    center_y = (1 + 0.9) / 2 * (h - font_px) + font_px / 2
    spaced_word(w, h, font_px, spacing=w * 0.075, rule=w * 0.13,
                gap=w * 0.045, rule_h=w / 230, center_y=center_y,
                weight="600").save(path_out, optimize=True)


def layers() -> list[Image.Image]:
    return [Image.open(os.path.join(OUT, f"{n}.png")).convert("RGBA")
            for n in ("emu", "arc", "gider")]


def recolor_emu(path: str) -> None:
    """Pembe EMU'yu gölgelerini koruyarak beyaza çevirir."""
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    lum = a[..., :3].mean(2, keepdims=True) / a[..., :3].mean(2).max()
    a[..., :3] = np.clip(np.array(EMU_TINT, np.float32) * (0.25 + 0.8 * lum), 0, 255)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(path, optimize=True)


def measure_astro_icon(astro_icon: str):
    """EmuAstro ikonunda logonun kutusu ve ASTRO satırının ölçüleri."""
    a = np.asarray(Image.open(astro_icon).convert("RGB")).astype(np.int32)
    diff = np.abs(a - a[10, 10]).sum(2) > 60
    rows = np.nonzero(diff.any(1))[0]
    breaks = np.nonzero(np.diff(rows) > 1)[0]
    logo_y0, logo_y1 = rows[0], rows[breaks[-1]]
    y0, y1 = rows[breaks[-1] + 1], rows[-1]
    lc = np.nonzero(diff[logo_y0:logo_y1 + 1].any(0))[0]
    wr = diff[y0:y1 + 1]
    cols = np.nonzero(wr.any(0))[0]
    m = (cols.min() + cols.max()) // 2
    ly = np.nonzero(wr[:, m - 120:m + 120].any(1))[0]
    return ((lc.min(), logo_y0, lc.max(), logo_y1),
            ly.max() - ly.min() + 1, y0 + (ly.min() + ly.max()) / 2, a.shape[0])


def app_icon(astro_icon: str) -> Image.Image:
    """EmuAstro ikonuyla aynı yerleşim: logo aynı kutuda, yazı aynı satırda."""
    (bx0, by0, bx1, by1), cap, center, side = measure_astro_icon(astro_icon)
    rng = np.random.default_rng(3)
    noise = rng.normal(0, 2.2, (side, side, 1))
    bg = np.clip(np.array(BACKGROUND, np.float32) + noise, 0, 255).astype(np.uint8)
    icon = Image.fromarray(bg, "RGB").convert("RGBA")

    logo = Image.new("RGBA", (900, 897), (0, 0, 0, 0))
    for l in layers()[:2]:
        logo.alpha_composite(l)
    lb = content_box(layers()[:2])
    crop = logo.crop((lb[0], lb[1], lb[2] + 1, lb[3] + 1))
    w, h = bx1 - bx0 + 1, by1 - by0 + 1
    icon.alpha_composite(crop.resize((w, h), Image.LANCZOS), (bx0, by0))

    font_px = cap / 0.70  # Figtree büyük harf yüksekliği ~0.70 em
    icon.alpha_composite(spaced_word(
        side, side, font_px, spacing=font_px * 0.48, rule=font_px * 0.8,
        gap=font_px * 0.55, rule_h=max(2, font_px / 32), center_y=center,
        weight="800"))
    return icon.convert("RGB")


def content_box(imgs) -> tuple[int, int, int, int]:
    alpha = np.zeros(imgs[0].size[::-1], bool)
    for im in imgs:
        alpha |= np.asarray(im.getchannel("A")) > 150
    ys, xs = np.nonzero(alpha)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def square(logo: Image.Image, box, fill: float, bg) -> Image.Image:
    x0, y0, x1, y1 = box
    side = round(max(x1 - x0, y1 - y0) / fill)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    canvas = Image.new("RGBA", (side, side), bg)
    canvas.alpha_composite(logo, (round(side / 2 - cx), round(side / 2 - cy)))
    return canvas


def write_icons(legacy: Image.Image) -> None:
    ls = layers()
    logo = Image.new("RGBA", ls[0].size, (0, 0, 0, 0))
    for l in ls:
        logo.alpha_composite(l)
    box = content_box(ls)
    adaptive = square(logo, box, 0.56, (0, 0, 0, 0))
    a = np.asarray(logo).astype(np.float32)
    sil = a[..., 3] * np.clip((a[..., :3].max(2) - 50) / 90, 0, 1)
    mono_logo = Image.fromarray(np.dstack(
        [np.full(sil.shape + (3,), 255, np.float32), sil]).astype(np.uint8), "RGBA")
    mono = square(mono_logo, box, 0.56, (0, 0, 0, 0))

    for name, scale in (("mdpi", 1), ("hdpi", 1.5), ("xhdpi", 2),
                        ("xxhdpi", 3), ("xxxhdpi", 4)):
        px = int(48 * scale)
        legacy.resize((px, px), Image.LANCZOS).save(
            os.path.join(RES, f"mipmap-{name}", "ic_launcher.png"), optimize=True)
        px = int(108 * scale)
        adaptive.resize((px, px), Image.LANCZOS).save(
            os.path.join(RES, f"drawable-{name}", "ic_launcher_foreground.png"),
            optimize=True)
        mono.resize((px, px), Image.LANCZOS).save(
            os.path.join(RES, f"drawable-{name}", "ic_launcher_monochrome.png"),
            optimize=True)

    color = "#FF%02X%02X%02X" % BACKGROUND
    with open(os.path.join(RES, "values", "colors.xml"), "w", encoding="utf-8",
              newline="\n") as f:
        f.write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            "<!-- tool/brand/build_astro_style.py ile üretilir. -->\n"
            "<resources>\n"
            f'    <color name="ic_launcher_background">{color}</color>\n'
            f'    <color name="splash_background">{color}</color>\n'
            "</resources>\n")

    iconset = os.path.join(ROOT, "ios", "Runner", "Assets.xcassets",
                           "AppIcon.appiconset")
    with open(os.path.join(iconset, "Contents.json"), encoding="utf-8") as f:
        contents = json.load(f)
    for image in contents["images"]:
        px = round(float(image["size"].split("x")[0])
                   * int(image["scale"].rstrip("x")))
        legacy.resize((px, px), Image.LANCZOS).save(
            os.path.join(iconset, image["filename"]), optimize=True)
    legacy.resize((512, 512), Image.LANCZOS).save(
        os.path.join(ROOT, "tool", "brand", "icon_preview.png"), optimize=True)


def write_launch_image() -> None:
    full = Image.new("RGBA", (900, 897), (*BACKGROUND, 255))
    for l in layers():
        full.alpha_composite(l)
    full = full.convert("RGB")
    folder = os.path.join(ROOT, "ios", "Runner", "Assets.xcassets",
                          "LaunchImage.imageset")
    width = 200
    height = round(width * full.height / full.width)
    for scale, suffix in ((1, ""), (2, "@2x"), (3, "@3x")):
        full.resize((width * scale, height * scale), Image.LANCZOS).save(
            os.path.join(folder, f"LaunchImage{suffix}.png"), optimize=True)


def main() -> None:
    astro = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "emuastro")
    brand = os.path.join(astro, "assets", "brand")
    os.makedirs(OUT, exist_ok=True)
    for old in ("emu.webp", "arc.webp", "para.webp", "gider.webp"):
        p = os.path.join(OUT, old)
        if os.path.exists(p):
            os.remove(p)
    shutil.copyfile(os.path.join(brand, "layer_emu.png"), os.path.join(OUT, "emu.png"))
    recolor_emu(os.path.join(OUT, "emu.png"))
    shutil.copyfile(os.path.join(brand, "layer_arc.png"), os.path.join(OUT, "arc.png"))
    word_layer(os.path.join(OUT, "gider.png"))

    iconset = os.path.join(astro, "ios", "Runner", "Assets.xcassets",
                           "AppIcon.appiconset")
    src = next(os.path.join(iconset, f) for f in os.listdir(iconset) if "1024" in f)
    legacy = app_icon(src)
    write_icons(legacy)
    write_launch_image()


if __name__ == "__main__":
    main()
