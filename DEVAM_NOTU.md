# EmuGider devam notu

Son güncelleme: 22 Aralık 2026. Yeni oturumda önce bunu okuyun.

> **Doğru klasör:** `C:\Users\cavus\Desktop\Emu Technologies\EmuGider` (git deposu, GitHub ile eşli).
> Yanındaki `EmuGider-main` 13 Aralık'tan kalma git'siz ESKİ bir kopyadır; orada çalışmayın.

## Durum
- Dal: `main` (GitHub: halilcuneytturhan/EmuGider; eski adı gidertakip).
- App Store'da yayında: 1.0.1. TestFlight'taki son derleme: 1.2.0 (1).
- 1.2.0 (1) **22.12.2026 20:17'de Apple incelemesine gönderildi** (Waiting for Review). Yayın elle.
- Android: Play Console'a henüz bir şey yüklenmedi.

## Yapılanlar
1. **İkon ve açılış** (EMU ailesi, koyu zemin, "Gider" yazılı ikon). Araçlar: `tool/brand/`.
2. **iPad düzeni:** arayüz en fazla 600 nokta genişliğinde ortalanmış sütunda
   (`lib/core/widgets/max_width_frame.dart`; `main_shell.dart`, `legal_document_screen.dart`,
   alt sayfa teması). Telefon değişmedi.
3. **Mağaza görselleri** `store_assets/`: App Store iPhone 6.9" / 6.5" / iPad 13" (8'er),
   Google Play 8 telefon + öne çıkan görsel + 512 simge, TR+EN metinler (`metinler.csv`).
   Üretim: `tool/store/` (README: `store_assets/README.md`).
4. **PR #1** (ikon-uyumu) main'e birleştirildi.
5. **iOS / Codemagic:** `codemagic.yaml` (ios-testflight), `PrivacyInfo.xcprivacy`,
   `ITSAppUsesNonExemptEncryption=false`, iPhone yalnız dikey. Ayrıntı README'de
   "iOS derleme ve TestFlight" bölümünde.
6. **Apple tarafı:** App ID `com.emugider.emugider`, "EmuGider App Store" profili,
   App Store Connect'te "EmuGider: Gider Takibi" kaydı, TestFlight iç test grubu.

7. **03.12.2026:** iOS 1.0 (com.emugider.emugider) Apple incelemesini geçti ("Pending Developer
   Release"). 01.12'de yapılan `com.emugider.app` değişikliği **geri alındı** (kullanıcı kararı:
   onaylı uygulamayı korumak). Sürüm 1.0.1'e yükseltildi; veri sorumlusu / destek e-postası
   düzeltmesi 1.0.1 güncellemesiyle çıkacak.

8. **03.12.2026:** 1.0 yayına alındı (Release This Version). Alt menü EmuFit gibi cam kapsül
   oldu (`lib/app/navigation/app_nav_bar.dart`, Cupertino ikonlar). Mağaza görselleri yeni
   alt menüyle yeniden üretildi.

9. **04.12.2026 — 1.1.0 (`v1.1` dalı, henüz main'e birleştirilmedi):** koyu mod (Ayarlar >
   Görünüm), simgeden "Harcama ekle" kısayolu (`quick_actions`), 10. harcamadan sonra puanlama
   isteği + "Uygulamayı değerlendir" (`in_app_review`, App Store ID 6839507831). Renkler
   `AppPalette` tema eklentisinde; ekranlar `context.palette` / `context.text` kullanır.
   Yol haritası: 1.2 Plus altyapısı (49,99 TL tek seferlik) + bütçe, grafik, ay karşılaştırması,
   kategoriler; 1.3 tekrarlayan gider, kilit, arama, Excel; 1.4 fiş fotoğrafı, çoklu para birimi,
   yıl özeti, otomatik yedek, akıllı tutar; 1.5 ana ekran widget'ı.

10. **13.12.2026 — Yeni logo (lacivert-altın):** kullanıcı yeşili istemedi, EmuEzan tarzı istedi.
    Zemin gece laciverti `#070F26`, yay ve "Gider" altın; yayın tepesinde (EmuEzan'daki hilal
    gibi) kabartmalı **₺ madeni para**; "Gider" yazısı kalın/köşeli **Segoe UI Black**
    (yalnızca üretimde kullanılır, `EMUGIDER_LOGO_FONT` ile değiştirilebilir; Windows yolu
    varsayılan). Paraya yer açmak için logo tuvalde %82'ye küçültüldü (`FIT` sabitleri), yay
    çizim yolu (`logo_arc_path.g.dart`) aynı oranla dönüştürülüyor. Yeni katman
    `assets/images/brand/splash/para.webp`; açılış animasyonunda yaydan sonra büyüyerek gelir.
    Üretim: `python tool/brand/build_intro_layers.py` (kaynak katmanlar `../emuboykot-main`).
    Android/iOS ikonları, açılış renkleri (colors.xml, LaunchScreen.storyboard) güncellendi.
    Elenen renk/süs önizlemeleri: `Desktop\gidertakip-main\logo_onizleme\`.
11. **13.12.2026 — Kategoriler + grafik + aylık bütçe** (1.2 yol haritasındakiler, şimdilik
    HERKESE AÇIK; Plus'a bağlanıp bağlanmayacağı kullanıcıyla konuşulmadı):
    - `lib/core/models/category.dart`: 8 kategori, addan anahtar kelimeyle tahmin
      (`ExpenseCategory.guess`). Düzenleme sayfasında elle seçilebilir; listede renkli ikon
      (`features/shared/category_badge.dart`).
    - Geçmiş: "<Ay> kategorileri" halka grafik + çubuklar (`history/category_breakdown.dart`).
    - Ayarlar > Aylık bütçe (ayar anahtarı `budget_kurus`); Özet'te `today/budget_card.dart`
      (kalan, ilerleme, %80 turuncu, aşımda kırmızı, günlük harcanabilir).
    - Veritabanı **4. sürüm**: `expenses.category` sütunu; yükseltmede eski kayıtlara tahmin.
    - CSV yedek biçimi DEĞİŞMEDİ (geri yüklemede kategori addan yeniden tahmin edilir).
    - Hızlı ekleme ve hatırlatıcı zaten vardı, dokunulmadı.
    - Testler: `category_test`, `budget_test`, `migration_v4_test` (toplam 65 test geçiyor).
12. **13.12.2026 — Mağaza görselleri yeniden üretildi:** lacivert-altın zemin, 3. görsel kategori
    grafiği, 4. görsel "Bütçen kontrol altında". iPhone 6.3" seti artık betikte
    (`TARGETS`). Play öne çıkan görselinde ₺'li logo. App Store Connect / Play'e YÜKLENMEDİ.

13. **22.12.2026 — Logo yazısı EmuAstro düzenine geçti:** kalın "Gider" yerine EmuAstro'daki
    "— A S T R O —" gibi aralıklı **"— G İ D E R —"** (Figtree ExtraBold, eski "Gider" ile aynı altın; iki yanda
    silinen altın çizgiler). Lacivert zemin, altın yay ve ₺ parası aynı kaldı. Üretim:
    `python tool/brand/build_intro_layers.py --word-only` (kaynak katman gerekmez; font
    `tool/brand/fonts/`). Yenilenenler: `splash/gider.webp`, iOS/Android ikonları, iOS LaunchImage,
    Play simgesi + öne çıkan görsel. RENKLER DEĞİŞMEDİ (kullanıcı isteği): yalnız yazının düzeni değişti.
    Cihazda (TestFlight) henüz bakılmadı.

14. **22.12.2026 — Uygulama renkleri logoyla uyumlu + sadeleştirme:** palet yeşilden çıktı
    (`app_palette.dart`): açık temada lacivert `#14285A`, koyu temada logodaki gece laciverti zemin
    `#070F26` + altın vurgu `#E0A82E` (altın üstünde lacivert yazı). Alan adları (`green` vb.) eski
    sürümden kaldı. PDF başlığı ve bildirim rengi lacivert; açılış çubuğu altın. Yazılar büyüdü
    (`app_text.dart`: tutar 52, başlık 28, gövde 17…), dokunma alanı 56, giriş satırı 62 yükseklik.
    Özet sadeleşti: başlık "Bugün", kart "Bugün harcadığın / N harcama", "Başka güne ekle",
    "Bugün eklenenler". Mağaza görselleri yeni görünümle yeniden üretildi (ASC/Play'e yüklenmedi).
    66 test geçiyor. Bu ortamda Flutter 3.47.8 /opt/fl'ye kurulup testler ve görseller çalıştırıldı.

15. **22.12.2026 — Logo tasarımı EmuAstro'nun aynısı, renk banknot yeşili (kullanıcı kararı):**
    sarı-lacivert beğenilmedi. Logo artık EmuAstro'nun katmanları (EMU + altın yay) + altta aralıklı
    "— G İ D E R —"; **para yok, parıltı/neon yok**, ikonda EmuAstro ile aynı boyut ve yerleşim.
    Renk: zemin banknot yeşili `#0E3B2C`, EMU kâğıt para beyazı, yay altın, yazı krem.
    Üretim: `python tool/brand/build_astro_style.py ../emuastro` (eski `build_intro_layers.py`
    ve `logo_arc_path.g.dart` silindi). Katmanlar `assets/images/brand/splash/{emu,arc,gider}.png`.
    Açılış animasyonu EmuAstro'yla aynı (1,5 sn: EMU → yay soldan sağa → GİDER, altın→krem çubuk);
    arkada EmuAstro'daki zodyak çarkının para sürümü (`_CoinRingPainter`: soluk altın çark, burç
    yerine ₺ $ € £ ¥ ₹ ₩, yanıp sönen küçük ışıltılar).
    Uygulama içi palet banknot yeşili (açık `#145A42`, koyu zemin `#0A1F18`, vurgu `#247454`);
    PDF, bildirim, mağaza görselleri de yeşil. Madde 14'teki lacivert-altın GEÇERSİZ.

16. **22.12.2026 — 1.2.0 hazırlığı:** `pubspec.yaml` 1.2.0+1. Depo adı değişince GitHub Pages adresi
    de değişti: `/gidertakip/legal/…` artık 404, doğrusu `/EmuGider/legal/…`. Yayındaki 1.0.1
    hâlâ eski (kırık) gizlilik/destek adresini gösterir; 1.2.0 yayınlanınca düzelir.
    App Store Connect 1.2.0 taslağına yazılanlar: açıklama, "What's New", destek ve gizlilik
    adresleri, yeni yeşil görseller (iPhone 6.3" ve iPad 13", 8'er). 66 test geçiyor.

17. **22.12.2026 — Mağaza görselleri v2** (App Store'a yüklendi, iPhone 6.3" ve iPad 13"): yeşil/krem/gece
    zeminler, durum çubuklu cihaz, öne çıkan kartlar, koyu görünüm görseli. Sıra ve tasarım:
    `store_assets/README.md`. Ekran testini telefon ve tablet için AYRI çalıştırın; birlikte tablet düşüyor.
    Google Play seti de üretildi, yüklenmedi. Görselleri değiştirmek için 20:06'daki ilk gönderim geri
    çekildi; App Store Connect'teki "Developer Rejected / Removed" bundandır, Apple'ın reddi değil.

## >>> KALDIĞIMIZ YER (22.12.2026) <<<
1. **iOS 1.2.0 (1) alındı** (yeni Codemagic hesabı, commit 710e235), TestFlight'ta iç test grubu
   `emugroup`ta ve App Store Connect'te 1.2.0 taslağına bağlı. "EmuGider App Store" profili kullanıcı
   onayıyla yeni sertifikaya (15.12.2027) geçirildi; eski Codemagic hesabından artık derlenemez.
   Yeni hesapta build sayacı 1'den başladı: aynı sürümde numara tekrar etmediği sürece sorun olmaz.
2. **Sıradaki adım:** Apple'ın sonucunu bekle (48 saate kadar). Onaylanırsa App Store Connect'te elle
   "Release"; reddedilirse App Review'daki mesajı oku. İnceleme notunda "ekran kaydı ekli" yazıyor ama
   sayfada ekli dosya görülmedi; Apple isterse iPhone'dan ekran kaydı gerekir.
3. Yayına almadan önce telefonda bakılacaklar (denendiği teyit edilmedi): yeni açılış animasyonu, koyu modda kategori/bütçe, 1.0.1'den
   güncellemede eski harcamaların durması (veritabanı v3→v4), "Harcama ekle" kısayolu.

## Önceki durum (09.12.2026)
- 1.0.1 App Store'da yayında (05.12.2026). Ekran görüntüleri için yeni "iPhone with Dynamic
  Island (medium display)" bölümü 1206×2622 istiyor: `store_assets/appstore/iphone_6.3/`.
- `v1.1` main'e birleştirildi (sürüm 1.1.0+1): koyu mod, simgeden "Harcama ekle", puanlama.
1. Codemagic: main → iOS TestFlight derlemesi.
2. Telefonda dene: kısayol (uygulama kapalıyken), "Sistem" görünümü, koyu mod ekranları.
3. App Store Connect'te 1.1.0 sürümünü aç, derlemeyi seç, "What's New" yaz, incelemeye gönder.
4. Sonra 1.2: Plus (tek seferlik 49.99 TL; Paid Apps sözleşmesi/banka/vergi ZATEN TAMAM),
   bütçe, grafikler, ay karşılaştırma, kategoriler.
- Ortak PDF dışa aktarma şablonu: `docs/EMU_PDF_SABLONU.md` (EmuAstro ve EmuMini'ye uygulandı).
- Çin anakarası uyumluluk uyarıları: China mainland satıştan kaldırılabilir (son tarih 31.01.2027).

## Bilinmesi gerekenler
- Paket kimliği `com.emugider.emugider` kalacak (derleme yüklendi, değişmez).
  **Bundan sonraki tüm yeni EMU uygulamaları `com.emu<ad>.app` olmalı** (EmuFit, EmuEzan gibi);
  Apple'a kaydetmeden önce iOS, Android ve codemagic.yaml'da kontrol edin.
- Codemagic **kişisel hesap**: ayarlar soldaki **Settings** menüsünde ("Team settings" yok).
  Ortak anahtar "EmuFit ASC"; mevcut Apple Distribution sertifikası kullanılır, yenisi 409 verir.
- Codemagic derlemesi sarı ("post-processing failed") görünür: yükleme başarılı, sadece dış beta
  incelemesine gönderim düşüyor (TestFlight > Test Information boş). İç test için sorun değil.
- Apple uyarısı: Nisan 2027'den itibaren Xcode 27 / iOS 27 SDK şart; `xcode: latest` kendiliğinden geçer.
- Kullanıcı Apple/Codemagic adımlarını sıfırdan, ekranına göre adım adım anlatılmasını istiyor.

## Ayrıntılı notlar
- `YAYIN_NOTLARI.md`: App Store gönderim adımları, Google Play adımları, kontrol listesi.
- `store_assets/appstore_metinleri.md`: App Store Connect'e yapıştırılacak ad, alt başlık,
  tanıtım metni, açıklama, anahtar kelimeler (TR/EN), kategori, App Review notu.

## Açık kalan zorunlu iş
- Veri sorumlusu ve destek e-postası metinlere işlendi (30 Kasım 2026); yeni derleme gerekli.
- GitHub Pages'in açık olduğu (gizlilik adresi) telefondan kontrol edilmeli.

## Yapılacaklar
1. Telefondaki testten çıkan hataları düzeltmek, yeni Codemagic derlemesi almak.
2. App Store'a gönderim (Distribution sekmesi): açıklama/anahtar kelime (`store_assets/metinler.csv`),
   görseller, gizlilik politikası adresi (docs/legal GitHub Pages), yaş derecesi, App Privacy
   ("veri toplanmıyor"), derlemeyi seçip incelemeye göndermek.
3. İsteğe bağlı: TestFlight > Test Information doldurulursa Codemagic derlemesi yeşil olur.
4. Google Play: yayın anahtarı (`android/key.properties`), `flutter build appbundle`,
   Play Console kaydı ve görseller (`store_assets/googleplay/`).
5. Henüz yapılmayan özellik: ana ekran widget'ı.
