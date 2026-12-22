"""EmuGider mağaza görsellerini üretir (App Store + Google Play).

Önce gerçek ekranlar üretilir, sonra bu betik onları başlıklı mağaza
görsellerine dönüştürür:

    flutter test tool/store/store_screens_test.dart --plain-name telefon
    flutter test tool/store/store_screens_test.dart --plain-name tablet
    python tool/store/build_store_assets.py          # Pillow gerekir

Çıktılar store_assets/ altındadır; manifest.csv her dosyanın adını,
boyutunu, oranını ve biçimini listeler. Bütün görseller alfa kanalı
olmayan 24 bit RGB PNG'dir (Google Play simgesi hariç: 32 bit RGBA PNG).
Ekrandaki harcamalar örnek veridir ve görselde "örnek" diye yazılır.
"""

from __future__ import annotations

import csv
import json
import math
import os
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "store_assets")
SCREENS = os.path.join(OUT, "source", "screens")
FONTS = os.path.join(ROOT, "assets", "fonts")
BRAND = os.path.join(ROOT, "assets", "images", "brand")
ICON_1024 = os.path.join(
    ROOT, "ios", "Runner", "Assets.xcassets", "AppIcon.appiconset",
    "Icon-App-1024x1024@1x.png",
)

# Renkler: ikon/açılış zemini ve uygulama yeşilleri (lib/app/theme/app_palette.dart).
MINT = (0xF2, 0xD3, 0x8A)        # açık altın (vurgu)
WHITE = (0xFF, 0xFF, 0xFF)
SUB = (0xDC, 0xEB, 0xE3)
NOTE = (0xE6, 0xC2, 0x6E)


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONTS, f"Nunito-{weight}.ttf"), size)


@dataclass(frozen=True)
class Slide:
    no: int
    screen: str
    title: str
    subtitle: str
    sample: bool  # ekranda örnek tutarlar var mı
    title_en: str
    subtitle_en: str
    benefit: str
    theme: str  # green | cream | night
    popout: bool = False  # rects.json'daki kart büyütülüp öne çıkarılır
    second: str | None = None  # ekranın sol yarısında gösterilen ikinci hâli
    text_bottom: bool = False  # yazı altta, cihaz üstten taşar


SLIDES = [
    Slide(1, "ozet_yaziyor", "Yaz, Ekle, bitti",
          "“taksi 250” yaz; ad ve tutar kendiliğinden ayrılsın.",
          True, "Type it, add it, done",
          "Type “taxi 250”; the name and amount are split for you.",
          "Harcamayı tek satırla, saniyeler içinde kaydetmek", "green", popout=True),
    Slide(2, "gecmis_kategori", "Paran nereye gidiyor?",
          "Harcamaların kategorilere ayrılır, ayın dağılımı grafikte.",
          True, "Where does your money go?",
          "Expenses are sorted into categories; see the month on a chart.",
          "Ay içinde en çok neye harcandığını anlamak", "cream"),
    Slide(3, "ozet", "Bütçen kontrol altında",
          "Ne kadar kaldığını ve günde ne harcayabileceğini gör.",
          True, "Stay on budget",
          "See what's left and your daily allowance.",
          "Ay sonunu getirmek, bütçeyi aşmamak", "green", popout=True),
    Slide(4, "gecmis_takvim", "Her günün hesabı takvimde",
          "Her günün altında o gün ne kadar harcadığın yazar.",
          True, "Every day on the calendar",
          "Each day shows how much you spent that day.",
          "Günlük harcamayı takvimde bir bakışta görmek", "cream"),
    Slide(5, "koyu_ozet", "Koyu görünüm",
          "Açık, koyu ya da telefonunla aynı.",
          True, "Dark mode",
          "Light, dark or the same as your phone.",
          "Akşam gözü yormadan kullanmak", "night", second="ozet"),
    Slide(6, "gecmis_gune_ekle", "Unuttuğun günü sonra ekle",
          "Takvimden günü seç, harcamayı o güne yaz.",
          True, "Add a missed day later",
          "Pick the day on the calendar and log it there.",
          "Geçmiş günlerin kayıtlarını tamamlamak", "cream"),
    Slide(7, "disa_aktar", "PDF, Word ya da Excel",
          "Aylık raporunu al, harcamalarını yedekle.",
          False, "PDF, Word or Excel",
          "Get monthly reports and back up your expenses.",
          "Raporu paylaşmak ve verileri yedeklemek", "green", text_bottom=True),
    Slide(8, "ayarlar", "Hesap yok, reklam yok",
          "İnternete bağlanmaz; yazdıkların cihazında kalır.",
          False, "No account, no ads",
          "Works offline; what you type stays on your device.",
          "Mali verilerin gizli kalması", "cream"),
]

SAMPLE_NOTE = "Ekrandaki harcamalar örnektir"


# ---------------------------------------------------------------- yardımcılar

THEMES = {
    # üst renk, alt renk, ışık, ışık gücü, başlık, alt başlık, not
    "green": ((0x0E, 0x3B, 0x2C), (0x1B, 0x6A, 0x4D), (0x2F, 0x8A, 0x66), 120, WHITE, SUB, NOTE),
    "cream": ((0xFB, 0xF8, 0xEF), (0xE9, 0xE2, 0xCC), (0xFF, 0xFF, 0xFF), 160,
              (0x0E, 0x3B, 0x2C), (0x3D, 0x55, 0x4B), (0x7A, 0x62, 0x24)),
    "night": ((0x05, 0x10, 0x0D), (0x0C, 0x26, 0x1D), (0x1D, 0x54, 0x40), 130, WHITE, SUB, NOTE),
}


def gradient(w: int, h: int, theme: str = "green") -> Image.Image:
    """Dikey geçiş + cihazın arkasında yumuşak ışık."""
    top, bottom, light, power = THEMES[theme][:4]
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        col.putpixel((0, y), tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    base = col.resize((w, h), Image.NEAREST)
    glow = Image.new("L", (w, h), 0)
    r = w * 0.62
    cy = h * 0.42
    ImageDraw.Draw(glow).ellipse((w / 2 - r, cy - r, w / 2 + r, cy + r), fill=power)
    glow = soft_blur(glow, w * 0.18)
    return Image.composite(Image.new("RGB", (w, h), light), base, glow)


def soft_blur(mask: Image.Image, radius: float) -> Image.Image:
    """Büyük yarıçaplı bulanıklığı küçültülmüş kopyada yapar (hızlı, aynı görünüm)."""
    k = 8
    small = mask.resize((max(1, mask.width // k), max(1, mask.height // k)), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(radius / k))
    return small.resize(mask.size, Image.BICUBIC)


def rounded_mask(size: tuple[int, int], radius: int, ss: int = 4) -> Image.Image:
    w, h = size
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def wrap(text: str, f: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    """Satır sayısını artırmadan en dar genişliği seçer; böylece son satırda
    tek kelime kalmaz, satırlar dengeli olur."""
    n = len(_greedy(text, f, max_w))
    lo, hi = 1, max_w
    while lo < hi:
        mid = (lo + hi) // 2
        if len(_greedy(text, f, mid)) <= n:
            hi = mid
        else:
            lo = mid + 1
    return _greedy(text, f, lo)


def _greedy(text: str, f: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if f.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw: ImageDraw.ImageDraw, lines: list[str], f, y: int, w: int,
                  color, line_h: int) -> int:
    for line in lines:
        draw.text((w / 2, y), line, font=f, fill=color, anchor="mt")
        y += line_h
    return y


def with_status_bar(screen: Image.Image, tablet: bool) -> Image.Image:
    """Flutter testi durum çubuğunu çizmez; cihazdaki gibi saat, sinyal, wifi
    ve pil eklenir (telefonda Dynamic Island ile)."""
    k = 3  # kenar yumuşatma
    scr = screen.convert("RGB")
    pt = scr.width / (1032 if tablet else 402)
    bar_h = round((24 if tablet else 60) * pt)
    strip = scr.crop((0, 0, scr.width, bar_h)).resize((scr.width * k, bar_h * k))
    dark_bg = sum(scr.getpixel((scr.width // 2, 4))) < 380
    ink = (255, 255, 255) if dark_bg else (0x10, 0x16, 0x14)
    faint = (120, 135, 128)
    u = pt * k
    d = ImageDraw.Draw(strip)
    cy = (13 if tablet else 32) * u
    size = 13 if tablet else 17
    d.text(((24 if tablet else 62) * u, cy), "9:41", font=font("Bold", round(size * u)),
           fill=ink, anchor="lm" if tablet else "mm")
    g = size / 17
    right = strip.width - (20 if tablet else 33) * u
    # pil
    bw, bh = 25 * g * u, 12.5 * g * u
    x0 = right - bw
    d.rounded_rectangle((x0, cy - bh / 2, right, cy + bh / 2), 3.8 * g * u, outline=faint,
                        width=max(1, round(1.1 * g * u)))
    m = 2.1 * g * u
    d.rounded_rectangle((x0 + m, cy - bh / 2 + m, right - m, cy + bh / 2 - m), 2.2 * g * u, fill=ink)
    d.rounded_rectangle((right + 1.1 * g * u, cy - 2.1 * g * u, right + 2.6 * g * u,
                         cy + 2.1 * g * u), 0.8 * g * u, fill=faint)
    # wifi
    wx, wy = x0 - 15.5 * g * u, cy + 5.6 * g * u
    for rad in (11.6, 7.7):
        q = rad * g * u
        d.arc((wx - q, wy - q, wx + q, wy + q), 226, 314, fill=ink, width=round(2.3 * g * u))
    q = 4 * g * u
    d.pieslice((wx - q, wy - q, wx + q, wy + q), 226, 314, fill=ink)
    # sinyal
    sx = wx - 30 * g * u
    for i, hh in enumerate((4.2, 6.6, 9.2, 12)):
        if tablet:
            break
        bx = sx + i * 4.9 * u
        d.rounded_rectangle((bx, cy + 6 * u - hh * u, bx + 3.2 * u, cy + 6 * u), 0.9 * u, fill=ink)
    if not tablet:
        mid = strip.width / 2
        d.rounded_rectangle((mid - 62 * u, 14 * u, mid + 62 * u, 50.5 * u), 18.2 * u, fill=(0, 0, 0))
    scr.paste(strip.resize((scr.width, bar_h), Image.LANCZOS), (0, 0))
    return scr


def drop_shadow(canvas: Image.Image, box, radius: int, blur: float, dy: int, power: int) -> None:
    mask = Image.new("L", canvas.size, 0)
    x0, y0, x1, y1 = box
    ImageDraw.Draw(mask).rounded_rectangle((x0, y0 + dy, x1, y1 + dy), radius, fill=power)
    canvas.paste(Image.new("RGB", canvas.size, (2, 18, 13)), (0, 0), soft_blur(mask, blur))


def place_screen(canvas: Image.Image, scr: Image.Image, x: int, y: int, sw: int,
                 bezel: bool, tablet: bool) -> None:
    """Ekranı koyar: App Store'da cihaz çerçeveli, Google Play'de çerçevesiz kart."""
    sh = round(sw * scr.height / scr.width)
    scr = scr.resize((sw, sh), Image.LANCZOS)
    radius = round(sw * (0.022 if tablet else 0.137))
    drop_shadow(canvas, (x, y, x + sw, y + sh), radius, sw * 0.05, round(sw * 0.03), 135)
    if bezel:
        b = round(sw * (0.024 if tablet else 0.027))
        e = max(3, round(sw * 0.006))
        for grow, color in ((b + e, (0x6E, 0x78, 0x73)), (b + round(e * 0.35), (0x2B, 0x32, 0x2F)),
                            (b, (0x05, 0x07, 0x06))):
            size = (sw + 2 * grow, sh + 2 * grow)
            canvas.paste(Image.new("RGB", size, color), (x - grow, y - grow),
                         rounded_mask(size, radius + grow, 2))
    canvas.paste(scr, (x, y), rounded_mask((sw, sh), radius, 2))


def place_popout(canvas: Image.Image, scr: Image.Image, rect, x: int, y: int, sw: int,
                 zoom: float) -> None:
    """Gerçek ekrandaki kartı aynı yerde büyütüp öne çıkarır."""
    k = sw / scr.width
    l, t, r_, b = (round(v) for v in rect)
    card = scr.crop((l, t, r_, b))
    size = (round(card.width * k * zoom), round(card.height * k * zoom))
    cx = x + (l + r_) / 2 * k
    px, py = round(cx - size[0] / 2), round(y + t * k - size[1] * 0.02)  # üstteki kartı örtmesin
    radius = round(size[0] * 0.066)
    drop_shadow(canvas, (px, py, px + size[0], py + size[1]), radius, sw * 0.03,
                round(sw * 0.018), 120)
    canvas.paste(card.resize(size, Image.LANCZOS), (px, py), rounded_mask(size, radius, 2))


def compose(slide: Slide, w: int, h: int, kind: str, bezel: bool) -> Image.Image:
    tablet = kind == "tablet"

    def load(name: str) -> Image.Image:
        return with_status_bar(Image.open(os.path.join(SCREENS, kind, f"{name}.png")), tablet)

    screen = load(slide.screen)
    canvas = gradient(w, h, slide.theme)
    title_c, sub_c, note_c = THEMES[slide.theme][4:]
    unit = min(w, h * 0.5) if not tablet else w * 0.72
    title_f = font("ExtraBold", round(unit * (0.108 if not tablet else 0.086)))
    sub_f = font("SemiBold", round(unit * (0.047 if not tablet else 0.038)))
    note_f = font("SemiBold", round(unit * (0.027 if not tablet else 0.022)))
    text_w = round(w * (0.88 if not tablet else 0.94))
    t_lines = wrap(slide.title, title_f, text_w)
    s_lines = wrap(slide.subtitle, sub_f, text_w)
    t_h, s_h = round(title_f.size * 1.08), round(sub_f.size * 1.30)
    gap = round(sub_f.size * 0.55)
    note_h = round(note_f.size * 2.1)
    block = len(t_lines) * t_h + gap + len(s_lines) * s_h + note_h

    # Yazı alanı bütün görsellerde aynı yükseklikte: cihazlar aynı hizada başlar.
    zone = 2 * t_h + gap + 2 * s_h + note_h if not tablet else t_h + gap + s_h + note_h
    margin = round(h * 0.042)
    sw = round(w * (0.84 if not tablet else 0.86))
    sh = round(sw * screen.height / screen.width)
    x = (w - sw) // 2
    if slide.text_bottom:
        y_text = h - margin - zone + (zone - block) // 2
        y = h - margin - zone - round(h * 0.03) - sh
    else:
        y_text = margin + max(0, (zone - block) // 2)
        y = margin + zone + round(h * 0.03)

    if slide.second:
        # Aynı ekran: solda açık, sağda koyu; çapraz kesim.
        mask = Image.new("L", screen.size, 0)
        sx, sy = screen.size
        ImageDraw.Draw(mask).polygon([(0, 0), (sx * 0.62, 0), (sx * 0.38, sy), (0, sy)], fill=255)
        screen.paste(load(slide.second), (0, 0), mask)
    place_screen(canvas, screen, x, y, sw, bezel, tablet)
    if slide.popout:
        with open(os.path.join(SCREENS, kind, "rects.json"), encoding="utf-8") as fp:
            rect = json.load(fp)[slide.screen]
        place_popout(canvas, screen, rect, x, y, sw, 1.22 if not tablet else 1.5)

    d = ImageDraw.Draw(canvas)
    y_text = draw_centered(d, t_lines, title_f, y_text, w, title_c, t_h) + gap
    y_text = draw_centered(d, s_lines, sub_f, y_text, w, sub_c, s_h)
    if slide.sample:
        d.text((w / 2, y_text + round(note_f.size * 0.6)), SAMPLE_NOTE, font=note_f,
               fill=note_c, anchor="mt")
    return canvas


def brand_logo(height: int) -> Image.Image:
    """Açılış katmanlarını (EMU + yay + GİDER) üst üste koyup tek logo yapar."""
    layers = [Image.open(os.path.join(BRAND, "splash", f"{n}.png")).convert("RGBA")
              for n in ("arc", "emu", "gider")]
    logo = Image.new("RGBA", layers[0].size, (0, 0, 0, 0))
    for layer in layers:
        logo = Image.alpha_composite(logo, layer)
    logo = logo.crop(logo.getbbox())
    return logo.resize((round(logo.width * height / logo.height), height), Image.LANCZOS)


def feature_graphic() -> Image.Image:
    w, h = 1024, 500
    canvas = gradient(w, h)
    logo = brand_logo(300)
    lx = 96
    canvas.paste(logo, (lx, (h - logo.height) // 2), logo)
    d = ImageDraw.Draw(canvas)
    tx = lx + logo.width + 64
    max_w = w - tx - 72
    f1 = font("ExtraBold", 50)
    f2 = font("SemiBold", 26)
    lines = wrap("Harcamalarını yaz, gün gün topla", f1, max_w)
    sub = wrap("Hesap yok · İnternet gerekmez · Veriler cihazında", f2, max_w)
    total = len(lines) * 60 + 20 + len(sub) * 36
    y = (h - total) // 2
    for line in lines:
        d.text((tx, y), line, font=f1, fill=WHITE)
        y += 60
    y += 20
    for line in sub:
        d.text((tx, y), line, font=f2, fill=MINT)
        y += 36
    return canvas


# ---------------------------------------------------------------- dışa aktarma

TARGETS = [
    # (klasör, mağaza, önek, genişlik, yükseklik, ekran türü, çerçeve, not)
    ("appstore/iphone_6.9", "App Store", "emugider_appstore_tr", 1290, 2796, "phone", True,
     "iPhone 6.9\" (1290x2796)"),
    ("appstore/iphone_6.3", "App Store", "emugider_appstore_iphone63_tr", 1206, 2622, "phone",
     True, "iPhone 6.3\" (1206x2622)"),
    ("appstore/iphone_6.5", "App Store", "emugider_appstore_iphone65_tr", 1284, 2778, "phone",
     True, "iPhone 6.5\" (1284x2778)"),
    ("appstore/ipad_13", "App Store", "emugider_appstore_ipad13_tr", 2064, 2752, "tablet", True,
     "iPad 13\" (2064x2752)"),
    ("googleplay/phone", "Google Play", "emugider_googleplay_tr", 1440, 2560, "phone", False,
     "Telefon 9:16 (1440x2560)"),
]

IPAD_SLIDES = {1, 2, 3, 4, 5, 6, 7, 8}  # iPad: arayüz 600 noktalık sütunda, 8 ekranın hepsi ayrışıyor


def ratio_str(w: int, h: int) -> str:
    g = math.gcd(w, h)
    return f"{w // g}:{h // g} (~{w / h:.4f})"


def save_rgb(img: Image.Image, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert("RGB").save(path, "PNG", optimize=True)


def main() -> None:
    rows = []

    def record(path: str, store: str, use: str, alpha: bool = False) -> None:
        im = Image.open(path)
        rows.append({
            "dosya": os.path.relpath(path, OUT).replace("\\", "/"),
            "magaza": store,
            "kullanim": use,
            "genislik_px": im.width,
            "yukseklik_px": im.height,
            "oran": ratio_str(im.width, im.height),
            "bicim": f"PNG {'32 bit RGBA' if alpha else '24 bit RGB, alfa yok'}",
            "boyut_kb": round(os.path.getsize(path) / 1024),
        })

    for folder, store, prefix, w, h, kind, bezel, note in TARGETS:
        for s in SLIDES:
            if kind == "tablet" and s.no not in IPAD_SLIDES:
                continue
            path = os.path.join(OUT, folder, f"{prefix}_{s.no:02d}.png")
            save_rgb(compose(s, w, h, kind, bezel), path)
            record(path, store, f"{note} · {s.no}. {s.title}")
            print("OK", os.path.relpath(path, ROOT))

    fg = os.path.join(OUT, "googleplay", "feature_graphic", "emugider_googleplay_tr_feature.png")
    save_rgb(feature_graphic(), fg)
    record(fg, "Google Play", "Öne çıkan görsel (feature graphic) 1024x500")
    print("OK", os.path.relpath(fg, ROOT))

    icon = os.path.join(OUT, "googleplay", "icon", "emugider_googleplay_icon_512.png")
    os.makedirs(os.path.dirname(icon), exist_ok=True)
    Image.open(ICON_1024).convert("RGBA").resize((512, 512), Image.LANCZOS).save(
        icon, "PNG", optimize=True)
    record(icon, "Google Play", "Uygulama simgesi 512x512", alpha=True)
    print("OK", os.path.relpath(icon, ROOT))

    with open(os.path.join(OUT, "manifest.csv"), "w", newline="", encoding="utf-8-sig") as fp:
        wr = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)

    with open(os.path.join(OUT, "metinler.csv"), "w", newline="", encoding="utf-8-sig") as fp:
        wr = csv.writer(fp)
        wr.writerow(["sira", "ekran", "fayda", "baslik_tr", "alt_baslik_tr",
                     "baslik_en", "alt_baslik_en", "ornek_veri_notu"])
        for s in SLIDES:
            wr.writerow([s.no, s.screen, s.benefit, s.title, s.subtitle,
                         s.title_en, s.subtitle_en, "evet" if s.sample else "hayır"])
    print("OK manifest.csv, metinler.csv")


if __name__ == "__main__":
    main()
