import 'package:emugider/app/theme/app_palette.dart';
import 'package:emugider/app/theme/app_theme.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('paletler logoyla uyumlu: açıkta lacivert, koyuda altın', () {
    expect(AppPalette.light.green, const Color(0xFF14285A));
    expect(AppPalette.dark.background, const Color(0xFF070F26));
    expect(AppPalette.dark.green, const Color(0xFFE0A82E));
  });

  test('vurgu üstündeki yazı her iki temada okunur', () {
    for (final p in [AppPalette.light, AppPalette.dark]) {
      final a = p.green.computeLuminance();
      final b = p.onGreen.computeLuminance();
      final ratio = a > b ? (a + 0.05) / (b + 0.05) : (b + 0.05) / (a + 0.05);
      expect(ratio, greaterThan(4.5));
    }
  });

  test('koyu palet koyu zeminli', () {
    expect(AppPalette.dark.background.computeLuminance(), lessThan(0.1));
    expect(AppPalette.dark.textPrimary.computeLuminance(), greaterThan(0.6));
  });

  test('lerp uçlarda paletleri verir', () {
    expect(AppPalette.light.lerp(AppPalette.dark, 0), AppPalette.light);
    expect(AppPalette.light.lerp(AppPalette.dark, 1), AppPalette.dark);
  });

  test('temalar paleti taşır', () {
    expect(AppTheme.light().extension<AppPalette>(), AppPalette.light);
    expect(AppTheme.dark().extension<AppPalette>(), AppPalette.dark);
    expect(AppTheme.dark().brightness, Brightness.dark);
  });

  test('bildirim şeridi her iki temada okunur', () {
    for (final theme in [AppTheme.light(), AppTheme.dark()]) {
      final bar = theme.snackBarTheme;
      final bg = bar.backgroundColor!.computeLuminance();
      final fg = bar.contentTextStyle!.color!.computeLuminance();
      final ratio = (bg > fg
          ? (bg + 0.05) / (fg + 0.05)
          : (fg + 0.05) / (bg + 0.05));
      expect(ratio, greaterThan(4.5), reason: '${theme.brightness}');
    }
  });
}
