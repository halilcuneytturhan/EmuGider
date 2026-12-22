import 'package:flutter/material.dart';

/// EmuGider renk paleti. Ekranlar renkleri `context.palette` ile okur; açık
/// ve koyu temanın her biri kendi paletini taşır.
@immutable
class AppPalette extends ThemeExtension<AppPalette> {
  const AppPalette({
    required this.background,
    required this.surface,
    required this.surfaceGlass,
    required this.fieldFill,
    required this.divider,
    required this.border,
    required this.shadow,
    required this.green,
    required this.greenDeep,
    required this.greenSoft,
    required this.onGreen,
    required this.danger,
    required this.dangerSoft,
    required this.textPrimary,
    required this.textSecondary,
    required this.textTertiary,
  });

  // Zeminler
  final Color background;
  final Color surface;
  final Color surfaceGlass;
  final Color fieldFill;
  final Color divider;
  final Color border;
  final Color shadow;

  // Ana vurgu (adı eski yeşil sürümden kaldı): açıkta lacivert, koyuda altın
  final Color green;
  final Color greenDeep;
  final Color greenSoft;
  final Color onGreen;

  // Uyarı
  final Color danger;
  final Color dangerSoft;

  // Metin
  final Color textPrimary;
  final Color textSecondary;
  final Color textTertiary;

  static const AppPalette light = AppPalette(
    background: Color(0xFFF4F5F9),
    surface: Color(0xFFFFFFFF),
    surfaceGlass: Color(0xE6FFFFFF),
    fieldFill: Color(0xFFF1F3F8),
    divider: Color(0xFFE6E9F0),
    border: Color(0xFFD3D8E3),
    shadow: Color(0x1F0B1A3E),
    green: Color(0xFF14285A),
    greenDeep: Color(0xFF0B1A3E),
    greenSoft: Color(0xFFE7EBF5),
    onGreen: Color(0xFFFFFFFF),
    danger: Color(0xFFB4461F),
    dangerSoft: Color(0xFFFBE9E1),
    textPrimary: Color(0xFF141A2B),
    textSecondary: Color(0xFF555C6E),
    textTertiary: Color(0xFF8A90A0),
  );

  /// Koyu palet: logonun gece laciverti zemin, vurgu logodaki altın.
  static const AppPalette dark = AppPalette(
    background: Color(0xFF070F26),
    surface: Color(0xFF101A36),
    surfaceGlass: Color(0xE6101A36),
    fieldFill: Color(0xFF16223F),
    divider: Color(0xFF1C2849),
    border: Color(0xFF2A3858),
    shadow: Color(0x66000000),
    green: Color(0xFFE0A82E),
    greenDeep: Color(0xFFF0C25A),
    greenSoft: Color(0xFF2A2512),
    onGreen: Color(0xFF0B1A3E),
    danger: Color(0xFFE07A55),
    dangerSoft: Color(0xFF3A2219),
    textPrimary: Color(0xFFEEF0F6),
    textSecondary: Color(0xFFA9B0C2),
    textTertiary: Color(0xFF7B8399),
  );

  @override
  AppPalette copyWith() => this;

  @override
  AppPalette lerp(covariant AppPalette? other, double t) {
    if (other == null) return this;
    if (t <= 0) return this;
    if (t >= 1) return other;
    Color l(Color a, Color b) => Color.lerp(a, b, t)!;
    return AppPalette(
      background: l(background, other.background),
      surface: l(surface, other.surface),
      surfaceGlass: l(surfaceGlass, other.surfaceGlass),
      fieldFill: l(fieldFill, other.fieldFill),
      divider: l(divider, other.divider),
      border: l(border, other.border),
      shadow: l(shadow, other.shadow),
      green: l(green, other.green),
      greenDeep: l(greenDeep, other.greenDeep),
      greenSoft: l(greenSoft, other.greenSoft),
      onGreen: l(onGreen, other.onGreen),
      danger: l(danger, other.danger),
      dangerSoft: l(dangerSoft, other.dangerSoft),
      textPrimary: l(textPrimary, other.textPrimary),
      textSecondary: l(textSecondary, other.textSecondary),
      textTertiary: l(textTertiary, other.textTertiary),
    );
  }
}

extension PaletteX on BuildContext {
  /// Etkin temanın paleti (tema eklentisi yoksa açık palet).
  AppPalette get palette =>
      Theme.of(this).extension<AppPalette>() ?? AppPalette.light;
}
