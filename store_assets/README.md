# EmuGider mağaza görselleri

Üretim: `flutter test tool/store/store_screens_test.dart --plain-name telefon`,
`... --plain-name tablet` (ikisini ayrı çalıştırın), ardından
`python tool/store/build_store_assets.py`. Dosya listesi: `manifest.csv`. Metinler (TR + EN): `metinler.csv`.

## Klasörler
- `appstore/iphone_6.3/` 1206x2622, 8 görsel (Dynamic Island orta ekran)
- `appstore/iphone_6.9/` 1290x2796, 8 görsel (`emugider_appstore_tr_01..08.png`)
- `appstore/iphone_6.5/` 1284x2778, 8 görsel
- `appstore/ipad_13/` 2064x2752, 8 görsel (`emugider_appstore_ipad13_tr_01..08.png`). Uygulama iPad'de
  en fazla 600 noktalık ortalanmış bir sütunda çalışır (`lib/core/widgets/max_width_frame.dart`), görseller de bunu gösterir.
- `googleplay/phone/` 1440x2560 (9:16), 8 görsel, cihaz çerçevesi yok
- `googleplay/feature_graphic/` 1024x500
- `googleplay/icon/` 512x512, 32 bit PNG
- `source/screens/` gerçek uygulama ekranları (Flutter ile render edildi, örnek veriyle)

Hepsi alfa kanalı olmayan 24 bit RGB PNG'dir (Play simgesi hariç).

## Sıra
1 Yaz, Ekle, bitti · 2 Paran nereye gidiyor? · 3 Bütçen kontrol altında · 4 Her günün hesabı takvimde ·
5 Koyu görünüm · 6 Unuttuğun günü sonra ekle · 7 PDF, Word ya da Excel · 8 Hesap yok, reklam yok

## Tasarım
Üç zemin sırayla: banknot yeşili, krem ve (koyu görünüm için) gece yeşili; değerler
`build_store_assets.py` içindeki `THEMES`. Cihaz kadrajdan taşar, durum çubuğu betikte çizilir,
1 ve 3'te gerçek ekrandaki kart büyütülüp öne çıkarılır (yeri `rects.json`'dan gelir).
Yazı tipi Nunito (ExtraBold başlık, SemiBold alt başlık), uygulamaya gömülü olan font.
Tutar gösteren ekranlarda "Ekrandaki harcamalar örnektir" yazısı var.
Gösterilmeyenler (uygulamada yok): tekrarlayan gider, fiş, banka bağlantısı, bulut.

## Resmî kaynaklar
- https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
- https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots
- https://developer.apple.com/app-store/product-page/
- https://support.google.com/googleplay/android-developer/answer/9866151

Not: Apple'da hangi iPhone boyutunun zorunlu olduğu bilgisi sayfadan tam olarak okunamadı.
Yüklemeden önce App Store Connect'te kontrol edin. 6.9" ve 6.5" setlerinin ikisi de hazır.
