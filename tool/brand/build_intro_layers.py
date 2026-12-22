"""EMU ailesi açılış logosunun ve uygulama ikonlarının EmuGider sürümünü üretir.

    python tool/brand/build_intro_layers.py [EmuBoykot klasörü]

Beyaz EMU harfleri ve yay, ailenin ortak logosudur. Koyu zemin için hazırlanmış
saydam katmanlar EmuBoykot'tan alınır (varsayılan: ../emuboykot-main). Yay
altına boyanır, tepesine (EmuEzan'daki hilal gibi) ₺ işaretli bir madeni para
konur, altına aynı kabartma tarzında kalın "Gider" yazısı çizilir.
Zemin ve ikon düzeni EmuFit / EmuEzan gibidir: koyu zemin, ikonda yalnızca EMU
ve yay.

Üretilenler:
  * assets/images/brand/splash/{emu,arc,para,gider}.webp
  * lib/features/splash/logo_arc_path.g.dart (zemin rengi + yayın çizim sırası)
  * Android: mipmap-*/ic_launcher.png, drawable-*/ic_launcher_foreground.png,
    drawable-*/ic_launcher_monochrome.png, mipmap-anydpi-v26/ic_launcher.xml,
    values/colors.xml
  * iOS: AppIcon.appiconset, LaunchImage.imageset
  * tool/brand/icon_preview.png
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
# "Gider" yazısı EmuEzan'daki "Ezan" gibi kalın ve köşeli. Yazı tipi yalnızca
# bu betik çalışırken kullanılır (Windows'ta Segoe UI Black); uygulamaya
# gömülmez, çıktı resimdir.
FONT = os.environ.get("EMUGIDER_LOGO_FONT", "C:/Windows/Fonts/seguibl.ttf")
OUT = os.path.join(ROOT, "assets", "images", "brand", "splash")
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")

# Gece laciverti zemin (EmuEzan'a yakın).
BACKGROUND = (0x07, 0x0F, 0x26)

# Yay, para ve yazının gölgeden parlağa altın renkleri. (Adları eski "yeşil"
# sürümden kaldı; değerler altındır.)
GREEN_DARK = np.array([0x6B, 0x45, 0x08], np.float32)
GREEN_MID = np.array([0xE0, 0xA8, 0x2E], np.float32)
GREEN_LIGHT = np.array([0xFF, 0xE6, 0x9A], np.float32)


def green_ramp(t: np.ndarray) -> np.ndarray:
    """t: 0 (gölge) .. 1 (parlak)."""
    t = np.clip(t, 0, 1)[..., None]
    low = GREEN_DARK + (GREEN_MID - GREEN_DARK) * np.clip(t / 0.55, 0, 1)
    return low + (GREEN_LIGHT - GREEN_MID) * np.clip((t - 0.55) / 0.45, 0, 1)


def load(path: str) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)


def save_webp(rgba: np.ndarray, path: str) -> None:
    Image.fromarray(rgba.round().clip(0, 255).astype(np.uint8), "RGBA").save(
        path, "WEBP", quality=92, method=6)


def recolor_arc(path_in: str, path_out: str) -> None:
    """Kırmızı yayı altına çevirir; parlaklık (ışık, gölge, ışıma) korunur."""
    img = load(path_in)
    rgb, alpha = img[..., :3], img[..., 3]
    # Kırmızı kanalda parlaklık: koyu kırmızı gölge → koyu yeşil, açık → mint.
    lum = rgb[..., 0] * 0.6 + rgb.mean(2) * 0.4
    body = alpha > 200
    low, high = np.percentile(lum[body], [4, 99])
    save_webp(np.dstack([green_ramp((lum - low) / (high - low)), alpha]), path_out)


def neutralize_red(path_in: str, path_out: str) -> None:
    """EMU harflerindeki kırmızı yansımaları (kaynağın yayından) griye çevirir."""
    img = load(path_in)
    rgb, alpha = img[..., :3], img[..., 3]
    lum = rgb.mean(2, keepdims=True)
    red = np.clip((rgb[..., 0] - (rgb[..., 1] + rgb[..., 2]) / 2) / 25, 0, 1)
    out = rgb + (lum - rgb) * red[..., None]
    save_webp(np.dstack([out, alpha]), path_out)


def word_box(path: str) -> tuple[int, int, int, int]:
    img = load(path)
    ys, xs = np.nonzero(img[..., 3] > 128)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def render_word(text: str, canvas: tuple[int, int], box, path_out: str) -> None:
    """Kelimeyi kabartma olarak çizer: yumuşak kenar, üstten ışık, gölge."""
    scale = 4
    w, h = canvas[0] * scale, canvas[1] * scale
    _, top, _, bottom = box
    target = int((bottom - top) * scale * 0.8)
    font = ImageFont.truetype(FONT, target)
    l, t, r, b = font.getbbox(text)
    size = int(target * target / (b - t))
    font = ImageFont.truetype(FONT, size)
    l, t, r, b = font.getbbox(text)

    mask = Image.new("L", (w, h), 0)
    x = (w - (r - l)) / 2 - l
    y = (bottom * scale - (b - t)) - t
    ImageDraw.Draw(mask).text((x, y), text, fill=255, font=font,
                              stroke_width=int(size * 0.012), stroke_fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(scale * 0.8)).point(
        lambda v: 255 if v > 127 else 0).resize(canvas, Image.LANCZOS)
    m = np.asarray(mask).astype(np.float32) / 255

    surface = np.asarray(mask.filter(ImageFilter.GaussianBlur(5))).astype(
        np.float32) / 255
    surface += np.asarray(mask.filter(ImageFilter.GaussianBlur(2))).astype(
        np.float32) / 255 * 0.6
    dy, dx = np.gradient(surface)
    nz = 0.11
    length = np.sqrt(dx * dx + dy * dy + nz * nz)
    light = np.array([-0.35, -0.62, 0.70])
    light /= np.linalg.norm(light)
    diffuse = np.clip((-dx * light[0] - dy * light[1] + nz * light[2]) / length,
                      0, 1)
    color = green_ramp(diffuse ** 1.3 * 1.1 - 0.05)

    shadow = Image.fromarray((m * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(8))
    shadow = np.roll(np.asarray(shadow).astype(np.float32) / 255, 7, 0) * 0.55
    alpha = np.maximum(m, shadow)
    weight = (m / np.maximum(alpha, 1e-3))[..., None]
    rgb = color * weight + np.zeros(3, np.float32) * (1 - weight)
    save_webp(np.dstack([rgb, alpha * 255]), path_out)


# EmuAstro'daki "— A S T R O —" düzeni: geniş aralıklı büyük harfler (Figtree
# ExtraBold), iki yanda uçlara doğru silinen ince altın çizgiler.
WORD_FONT = os.path.join(ROOT, "tool", "brand", "fonts", "Figtree-800.ttf")
# Harfler eski "Gider" yazısıyla aynı altın tonlarında (üstten açık, alta koyu).
WORD_GOLD = (0xE2, 0xA9, 0x3A)


def render_spaced_word(text: str, path_out: str) -> None:
    """[text]'i EMU harflerinin altına aralıklı, çizgili yazar (720 tuval)."""
    emu = load(os.path.join(OUT, "emu.webp"))
    ys, xs = np.nonzero(emu[..., 3] > 128)
    left, right, emu_bottom = xs.min(), xs.max(), ys.max()
    emu_w = right - left
    scale = 4
    W, H = emu.shape[1] * scale, emu.shape[0] * scale
    cap = emu_w * 0.092 * scale          # büyük harf yüksekliği
    top = (emu_bottom + emu_w * 0.085) * scale
    font = ImageFont.truetype(WORD_FONT, 100)
    l, t, r, b = font.getbbox("E")
    font = ImageFont.truetype(WORD_FONT, int(100 * cap / (b - t)))
    _, et, _, eb = font.getbbox("E")
    spacing = cap * 0.62
    widths = [font.getbbox(ch)[2] - font.getbbox(ch)[0] for ch in text]
    letters_w = sum(widths) + spacing * (len(text) - 1)
    gap, rule = cap * 0.75, emu_w * 0.15 * scale
    x0 = (left + right) / 2 * scale - letters_w / 2

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    x = x0
    for ch, w in zip(text, widths):
        draw.text((x - font.getbbox(ch)[0], top - et), ch, font=font,
                  fill=(255, 255, 255, 255))
        x += w + spacing
    mid = top + cap / 2
    thick = max(scale, cap * 0.05)
    for side in (-1, 1):
        start = x0 - gap if side < 0 else x0 + letters_w + gap
        for i in range(int(rule)):
            a = int(255 * (1 - i / rule) ** 1.2)
            px = start + side * i
            draw.line([(px, mid - thick / 2), (px, mid + thick / 2)],
                      fill=(*WORD_GOLD, a))
    arr = np.asarray(img).astype(np.float32)
    letters = (arr[..., 0] > 250) & (arr[..., 2] > 250)
    yy = (np.arange(H, dtype=np.float32)[:, None] - top) / cap
    ramp = green_ramp(np.clip(1.05 - yy * 0.55, 0, 1))
    arr[..., :3] = np.where(letters[..., None],
                            np.broadcast_to(ramp, arr[..., :3].shape),
                            arr[..., :3])
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
    img = img.resize(emu.shape[1::-1], Image.LANCZOS)
    save_webp(np.asarray(img).astype(np.float32), path_out)


def emboss(mask: Image.Image, path_out: str, blur: float = 5) -> None:
    """Saydam maskeyi render_word'deki gibi altın kabartmaya çevirir."""
    m = np.asarray(mask).astype(np.float32) / 255
    surface = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur))).astype(
        np.float32) / 255
    surface += np.asarray(mask.filter(ImageFilter.GaussianBlur(blur * 0.4))
                          ).astype(np.float32) / 255 * 0.6
    dy, dx = np.gradient(surface)
    nz = 0.11
    length = np.sqrt(dx * dx + dy * dy + nz * nz)
    light = np.array([-0.35, -0.62, 0.70])
    light /= np.linalg.norm(light)
    diffuse = np.clip((-dx * light[0] - dy * light[1] + nz * light[2]) / length,
                      0, 1)
    color = green_ramp(diffuse ** 1.3 * 1.1 - 0.05)
    # Yaydaki gibi hafif altın ışıma.
    glow = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur * 4))).astype(
        np.float32) / 255 * 0.45
    alpha = np.maximum(m, glow)
    weight = (m / np.maximum(alpha, 1e-3))[..., None]
    rgb = color * weight + GREEN_MID * (1 - weight)
    save_webp(np.dstack([rgb, alpha * 255]), path_out)


def render_coin(arc_path: str, path_out: str) -> None:
    """Yayın tepesine kısa bir sap ve ₺ işaretli madeni para."""
    arc = load(arc_path)
    canvas = arc.shape[1], arc.shape[0]
    ys, xs = np.nonzero(arc[..., 3] > 200)
    top = ys.min()
    cx = xs[ys < top + 3].mean()
    column = np.nonzero(arc[:, int(round(cx)), 3] > 200)[0]
    th = column.max() - column.min()  # yay kalınlığı

    scale = 4
    w, h = canvas[0] * scale, canvas[1] * scale
    t, x, base = th * scale, cx * scale, (top + th * 0.3) * scale
    stem_h = t * 0.55
    r = min(t * 1.55, (base - stem_h - t * 0.5) / 2)
    cy = base - stem_h - r
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([x - t * 0.2, base - stem_h - r * 0.2, x + t * 0.2,
                         base + t * 0.2], radius=t * 0.2, fill=255)
    d.ellipse([x - r, cy - r, x + r, cy + r], fill=255)
    mask = mask.resize(canvas, Image.LANCZOS)
    emboss(mask, path_out, blur=max(2, th * 0.12))

    # Oyma: iç halka ve ₺ koyu altınla, yumuşak kenarlı.
    engrave = Image.new("L", (w, h), 0)
    e = ImageDraw.Draw(engrave)
    e.ellipse([x - r * 0.8, cy - r * 0.8, x + r * 0.8, cy + r * 0.8],
              outline=255, width=int(t * 0.13))
    e.text((x, cy + r * 0.05), "₺", fill=255,
           font=ImageFont.truetype(FONT, int(r * 1.25)), anchor="mm")
    em = np.asarray(engrave.resize(canvas, Image.LANCZOS)).astype(
        np.float32)[..., None] / 255
    coin = load(path_out)
    coin[..., :3] = coin[..., :3] * (1 - em * 0.85) + GREEN_DARK * em * 0.85
    save_webp(coin, path_out)


# Paranın sığması için logo tuvalde küçültülüp aşağı kaydırılır (tuval aynı
# kalır). x' = x*FIT + FIT_DX, y' = y*FIT + FIT_DY (0..1 oranlarıyla).
FIT = 0.82
FIT_DX = (1 - FIT) / 2
FIT_DY = 1 - FIT - 0.025


def fit_layer(path: str) -> None:
    img = Image.open(path).convert("RGBA")
    w, h = img.size
    small = img.resize((round(w * FIT), round(h * FIT)), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(small, (round(w * FIT_DX), round(h * FIT_DY)))
    out.save(path, "WEBP", quality=92, method=6)


def write_arc_path(source: str) -> None:
    import re
    with open(source, encoding="utf-8") as f:
        body = f.read()
    body = body[body.index("const double logoCanvasAspectRatio"):]
    body = re.sub(
        r"Offset\(([\d.]+), ([\d.]+)\)",
        lambda m: "Offset(%.4f, %.4f)" % (float(m[1]) * FIT + FIT_DX,
                                          float(m[2]) * FIT + FIT_DY),
        body)
    body = re.sub(
        r"(logoArcStrokeRadius = )([\d.]+)",
        lambda m: "%s%.4f" % (m[1], float(m[2]) * FIT), body)
    color = "0xFF%02X%02X%02X" % BACKGROUND
    target = os.path.join(ROOT, "lib", "features", "splash", "logo_arc_path.g.dart")
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(
            "// Üretildi: tool/brand/build_intro_layers.py. Elle düzenlemeyin.\n"
            "//\n"
            "// Açılış logosundaki yayın orta çizgisi (soldan sağa çizim sırası).\n"
            "// Koordinatlar katman tuvaline oranlıdır (0..1).\n\n"
            "import 'dart:ui';\n\n"
            "/// Açılış zemini (Flutter açılış ekranı ve yerel açılış).\n"
            f"const Color logoSplashBackground = Color({color});\n\n" + body)


def composite(names) -> Image.Image:
    layers = [Image.open(os.path.join(OUT, f"{n}.webp")).convert("RGBA")
              for n in names]
    full = Image.new("RGBA", layers[0].size, (*BACKGROUND, 255))
    for layer in layers:
        full.alpha_composite(layer)
    return full


def content_box(names) -> tuple[int, int, int, int]:
    """Görünür logonun kutusu (gölge ve ışıma hariç)."""
    alpha = np.zeros(Image.open(os.path.join(OUT, f"{names[0]}.webp")).size[::-1])
    for n in names:
        img = load(os.path.join(OUT, f"{n}.webp"))
        visible = (img[..., 3] > 160) & (img[..., :3].max(2) > 70)
        alpha = np.maximum(alpha, visible)
    ys, xs = np.nonzero(alpha)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def icon_square(logo: Image.Image, box, fill: float, mode="RGB") -> Image.Image:
    """Logo kutusu karenin genişliğinin [fill] kadarını kaplar, ortalanır."""
    x0, y0, x1, y1 = box
    side = round((x1 - x0) / fill)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bg = (*BACKGROUND, 255) if mode == "RGB" else (0, 0, 0, 0)
    canvas = Image.new("RGBA", (side, side), bg)
    canvas.alpha_composite(logo, (round(side / 2 - cx), round(side / 2 - cy)))
    return canvas.convert(mode)


def write_icons() -> None:
    # İkonda "Gider" yazısı da var (EmuFit, EmuEzan, EmuMakroFiş gibi).
    names = ("emu", "arc", "para", "gider")
    logo = composite(names)
    box = content_box(names)
    # Ailedeki oranlar: eski ikonda EMU genişliğin ~%62'si, uyarlanabilir ön
    # yüzde 108 dp tuvalin ~%48'i (yazı güvenli alanın içinde).
    legacy = icon_square(logo, box, 0.62)
    adaptive = icon_square(logo, box, 0.48)

    # Temalı ikon (Android 13+): logonun tek renkli silüeti.
    layers = [load(os.path.join(OUT, f"{n}.webp")) for n in names]
    sil = np.zeros(layers[0].shape[:2], np.float32)
    for img in layers:
        bright = np.clip((img[..., :3].max(2) - 60) / 90, 0, 1)
        sil = np.maximum(sil, img[..., 3] / 255 * bright)
    mono_logo = Image.fromarray(
        np.dstack([np.full(sil.shape + (3,), 255, np.float32), sil * 255])
        .astype(np.uint8), "RGBA")
    mono = icon_square(mono_logo, box, 0.48, mode="RGBA")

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

    with open(os.path.join(RES, "mipmap-anydpi-v26", "ic_launcher.xml"), "w",
              encoding="utf-8", newline="\n") as f:
        f.write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            "<!-- tool/brand/build_intro_layers.py ile üretilir. -->\n"
            '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@color/ic_launcher_background" />\n'
            '    <foreground android:drawable="@drawable/ic_launcher_foreground" />\n'
            '    <monochrome android:drawable="@drawable/ic_launcher_monochrome" />\n'
            "</adaptive-icon>\n")

    color = "#FF%02X%02X%02X" % BACKGROUND
    with open(os.path.join(RES, "values", "colors.xml"), "w", encoding="utf-8",
              newline="\n") as f:
        f.write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            "<!-- tool/brand/build_intro_layers.py ile üretilir. -->\n"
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
    """iOS yerel açılışı: logonun son hâli (kelimeyle birlikte)."""
    full = composite(("emu", "arc", "para", "gider")).convert("RGB")
    folder = os.path.join(ROOT, "ios", "Runner", "Assets.xcassets",
                          "LaunchImage.imageset")
    width = 200
    height = round(width * full.height / full.width)
    for scale, suffix in ((1, ""), (2, "@2x"), (3, "@3x")):
        full.resize((width * scale, height * scale), Image.LANCZOS).save(
            os.path.join(folder, f"LaunchImage{suffix}.png"), optimize=True)


def main_word_only() -> None:
    """Yalnız alt yazıyı (GİDER) yeniden çizer, ikon ve iOS açılışını günceller.
    Kaynak katmanlar (../emuboykot-main) gerekmez."""
    render_spaced_word("GİDER", os.path.join(OUT, "gider.webp"))
    write_launch_image()
    write_icons()


def main() -> None:
    if "--word-only" in sys.argv:
        main_word_only()
        return
    sibling = (sys.argv[1] if len(sys.argv) > 1
               else os.path.join(ROOT, "..", "emuboykot-main"))
    source = os.path.join(sibling, "assets", "images", "brand", "splash")
    os.makedirs(OUT, exist_ok=True)
    neutralize_red(os.path.join(source, "emu.webp"), os.path.join(OUT, "emu.webp"))
    recolor_arc(os.path.join(source, "arc.webp"), os.path.join(OUT, "arc.webp"))
    canvas = Image.open(os.path.join(source, "emu.webp")).size
    for name in ("emu", "arc"):
        fit_layer(os.path.join(OUT, f"{name}.webp"))
    render_coin(os.path.join(OUT, "arc.webp"), os.path.join(OUT, "para.webp"))
    write_arc_path(os.path.join(sibling, "lib", "features", "splash",
                                "logo_arc_path.g.dart"))
    render_spaced_word("GİDER", os.path.join(OUT, "gider.webp"))
    write_launch_image()
    write_icons()


if __name__ == "__main__":
    main()
