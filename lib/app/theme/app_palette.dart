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

  // Ana vurgu: banknot yeşili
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
    background: Color(0xFFF5F6F3),
    surface: Color(0xFFFFFFFF),
    surfaceGlass: Color(0xE6FFFFFF),
    fieldFill: Color(0xFFF2F4F0),
    divider: Color(0xFFE5E9E4),
    border: Color(0xFFD2D9D3),
    shadow: Color(0x1F0E3B2C),
    green: Color(0xFF145A42),
    greenDeep: Color(0xFF0E3B2C),
    greenSoft: Color(0xFFE4EFE9),
    onGreen: Color(0xFFFFFFFF),
    danger: Color(0xFFB4461F),
    dangerSoft: Color(0xFFFBE9E1),
    textPrimary: Color(0xFF16201C),
    textSecondary: Color(0xFF56605B),
    textTertiary: Color(0xFF8A928D),
  );

  /// Koyu palet: logonun banknot yeşili zemine yakın, vurgu mat yeşil.
  static const AppPalette dark = AppPalette(
    background: Color(0xFF0A1F18),
    surface: Color(0xFF122A22),
    surfaceGlass: Color(0xE6122A22),
    fieldFill: Color(0xFF17332A),
    divider: Color(0xFF1D3A30),
    border: Color(0xFF2C4A3F),
    shadow: Color(0x66000000),
    green: Color(0xFF247454),
    greenDeep: Color(0xFF9CCDB6),
    greenSoft: Color(0xFF173A2E),
    onGreen: Color(0xFFFFFFFF),
    danger: Color(0xFFE07A55),
    dangerSoft: Color(0xFF3A2219),
    textPrimary: Color(0xFFEEF2EF),
    textSecondary: Color(0xFFA8B5AE),
    textTertiary: Color(0xFF7C8A83),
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
