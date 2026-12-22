import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

/// Açılış ve ikon zemini: banknot yeşili (native açılışla aynı).
const Color logoSplashBackground = Color(0xFF0E3B2C);

/// Logo katmanlarının tuval oranı (900x897, EmuAstro ile aynı).
const double logoCanvasAspectRatio = 900 / 897;

/// Açılış logosunun katmanları (tool/brand/build_astro_style.py üretir).
/// Tasarım EmuAstro'yla aynı: EMU, altın yay, altta "— G İ D E R —".
abstract final class LogoLayers {
  static const String emu = 'assets/images/brand/splash/emu.png';
  static const String arc = 'assets/images/brand/splash/arc.png';
  static const String gider = 'assets/images/brand/splash/gider.png';
  static const List<String> all = [emu, arc, gider];
}

/// Üç boyutlu "EMU Gider" logosu (durağan).
class EmuGiderLogoMark extends StatelessWidget {
  const EmuGiderLogoMark({super.key, required this.width});

  final double width;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'EmuGider',
      image: true,
      excludeSemantics: true,
      child: SizedBox(
        width: width,
        height: width / logoCanvasAspectRatio,
        child: Stack(
          fit: StackFit.expand,
          children: [for (final layer in LogoLayers.all) _layer(layer)],
        ),
      ),
    );
  }
}

Widget _layer(String asset) => Image.asset(
  asset,
  fit: BoxFit.fill,
  filterQuality: FilterQuality.medium,
  gaplessPlayback: true,
);

/// Açılış ekranının logo genişliği.
double introLogoWidth(Size screen) =>
    (screen.shortestSide * 0.52).clamp(150.0, 260.0);

/// EMU ailesinin açılış dili (EmuAstro ile aynı tasarım, banknot yeşili):
/// önce "EMU" harfleri belirir, ardından altın yay soldan sağa çizilir, en son
/// aralıklı "— G İ D E R —" yazısı yükselerek gelir. Altında EmuEzan'daki
/// gibi ince bir yükleme çubuğu dolar. Bitince [child] yumuşak geçişle
/// görünür. Hareket azaltma açıksa logo durağan gösterilir.
///
/// [child] animasyon bitene kadar kurulmaz; veri yükleme bundan etkilenmez.
class EmuGiderIntro extends StatefulWidget {
  const EmuGiderIntro({super.key, required this.child});

  final Widget child;

  static const Duration animationDuration = Duration(milliseconds: 1500);
  static const Duration holdDuration = Duration(milliseconds: 250);
  static const Duration fadeDuration = Duration(milliseconds: 300);

  @override
  State<EmuGiderIntro> createState() => _EmuGiderIntroState();
}

class _EmuGiderIntroState extends State<EmuGiderIntro>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: EmuGiderIntro.animationDuration,
  );

  bool _started = false;
  bool _finishing = false;
  bool _finished = false;
  Timer? _timer;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_started) return;
    _started = true;
    if (MediaQuery.disableAnimationsOf(context)) {
      _controller.value = 1;
      _timer = Timer(const Duration(milliseconds: 600), _finish);
      return;
    }
    _start();
  }

  Future<void> _start() async {
    // Katmanlar çözülmeden animasyon başlamaz (en fazla 700 ms beklenir).
    await Future.wait([
      for (final asset in LogoLayers.all)
        precacheImage(AssetImage(asset), context, onError: (_, _) {}),
    ]).timeout(const Duration(milliseconds: 700), onTimeout: () => []);
    if (!mounted) return;
    await _controller.forward();
    if (!mounted) return;
    _timer = Timer(EmuGiderIntro.holdDuration, _finish);
  }

  void _finish() {
    if (_finishing || !mounted) return;
    setState(() => _finishing = true);
  }

  @override
  void dispose() {
    _timer?.cancel();
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Stack(
      fit: StackFit.expand,
      children: [
        if (_finishing) widget.child,
        if (!_finished)
          IgnorePointer(
            ignoring: _finishing,
            child: AnimatedOpacity(
              key: const ValueKey('emugider-intro'),
              opacity: _finishing ? 0 : 1,
              duration: EmuGiderIntro.fadeDuration,
              curve: Curves.easeOut,
              onEnd: () {
                if (_finishing && mounted) setState(() => _finished = true);
              },
              child: AnnotatedRegion<SystemUiOverlayStyle>(
                value: SystemUiOverlayStyle.light.copyWith(
                  statusBarColor: Colors.transparent,
                  systemNavigationBarColor: Colors.transparent,
                ),
                child: ColoredBox(
                  color: logoSplashBackground,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      // Arka plan: EmuAstro'daki çarkın para sürümü.
                      RepaintBoundary(
                        child: CustomPaint(
                          painter: _CoinRingPainter(
                            _controller,
                            introLogoWidth(MediaQuery.sizeOf(context)),
                          ),
                        ),
                      ),
                      Center(
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            _AnimatedLogo(
                              animation: _controller,
                              width: introLogoWidth(MediaQuery.sizeOf(context)),
                            ),
                            const SizedBox(height: 28),
                            _ProgressBar(
                              animation: _controller,
                              width:
                                  introLogoWidth(MediaQuery.sizeOf(context)) *
                                  0.5,
                              done: _finishing,
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
      ],
    );
  }
}

class _AnimatedLogo extends AnimatedWidget {
  const _AnimatedLogo({
    required Animation<double> animation,
    required this.width,
  }) : super(listenable: animation);

  final double width;

  // EmuAstro ile aynı sıra: EMU belirir, yay soldan sağa çizilir, en son
  // "— G İ D E R —" hafifçe yükselerek gelir.
  static const _emu = Interval(0, 0.32, curve: Curves.easeOutCubic);
  static const _arc = Interval(0.26, 0.66, curve: Curves.easeInOutCubic);
  static const _word = Interval(0.6, 0.84, curve: Curves.easeOutCubic);

  @override
  Widget build(BuildContext context) {
    final t = (listenable as Animation<double>).value;
    final emu = _emu.transform(t);
    final arc = _arc.transform(t);
    final word = _word.transform(t);

    return Semantics(
      label: 'EmuGider',
      image: true,
      excludeSemantics: true,
      child: SizedBox(
        width: width,
        height: width / logoCanvasAspectRatio,
        child: Stack(
          fit: StackFit.expand,
          children: [
            Opacity(
              opacity: emu,
              child: Transform.scale(
                scale: 0.94 + 0.06 * emu,
                child: _layer(LogoLayers.emu),
              ),
            ),
            ClipRect(clipper: _Wipe(arc), child: _layer(LogoLayers.arc)),
            Opacity(
              opacity: word,
              child: Transform.translate(
                offset: Offset(0, width * 0.04 * (1 - word)),
                child: _layer(LogoLayers.gider),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Açılış arka planı (EmuAstro'daki zodyak çarkı ve yıldızların para
/// sürümü): yeşil zeminde yanıp sönen küçük altın ışıltılar ve logonun
/// arkasında soluk, ince altın çizgili bir çark. Çarkın dilimlerinde burç
/// simgeleri yerine para birimleri durur. Çark belirirken yavaşça döner;
/// logonun önüne geçmeyecek kadar silik kalır.
class _CoinRingPainter extends CustomPainter {
  _CoinRingPainter(this.t, this.logo) : super(repaint: t);

  final Animation<double> t;
  final double logo;

  static const _gold = Color(0xFFE2A93A);
  static const _cream = Color(0xFFF8E9D4);
  static const _glyphs = [
    '₺',
    '\$',
    '€',
    '£',
    '¥',
    '₹',
    '₺',
    '\$',
    '€',
    '£',
    '¥',
    '₩',
  ];

  // Sabit tohumlu ışıltılar: her açılışta aynı düzen.
  static final List<List<double>> _sparks = () {
    final r = math.Random(7);
    return List.generate(
      40,
      (_) => [
        r.nextDouble(),
        r.nextDouble(),
        0.6 + r.nextDouble() * 1.4,
        r.nextDouble(),
        r.nextDouble() < 0.3 ? 1.0 : 0.0, // altın mı
      ],
    );
  }();

  @override
  void paint(Canvas canvas, Size size) {
    final v = t.value;
    // Logonun ortası (altındaki çubuk için ~16 nokta yukarıda).
    final c = Offset(size.width / 2, size.height / 2 - 16);

    final sparkIn = Curves.easeOut.transform((v / 0.35).clamp(0.0, 1.0));
    final paint = Paint();
    for (final s in _sparks) {
      final tw =
          0.35 + 0.65 * (0.5 + 0.5 * math.sin((v * 3 + s[3]) * 2 * math.pi));
      final p = Offset(s[0] * size.width, s[1] * size.height);
      final near = ((p - c).distance / (logo * 0.7)).clamp(0.25, 1.0);
      paint.color = (s[4] == 1 ? _gold : _cream).withValues(
        alpha: 0.45 * tw * sparkIn * near,
      );
      canvas.drawCircle(p, s[2], paint);
    }

    final ringIn = Curves.easeOutCubic.transform((v / 0.5).clamp(0.0, 1.0));
    final rot =
        -math.pi / 6 * (1 - Curves.easeOutCubic.transform(v)) +
        v * math.pi / 40;
    final outer = logo * 0.93;
    final inner = outer * 0.86;
    final alpha = 0.30 * ringIn;
    canvas.save();
    canvas.translate(c.dx, c.dy);
    canvas.scale(0.92 + 0.08 * ringIn);
    canvas.rotate(rot);
    final line = Paint()
      ..style = PaintingStyle.stroke
      ..color = _gold.withValues(alpha: alpha);
    canvas.drawCircle(Offset.zero, outer, line..strokeWidth = 1.1);
    canvas.drawCircle(Offset.zero, inner, line..strokeWidth = 0.8);
    canvas.drawCircle(
      Offset.zero,
      outer * 1.06,
      line
        ..color = _gold.withValues(alpha: alpha * 0.45)
        ..strokeWidth = 0.6,
    );
    line.color = _gold.withValues(alpha: alpha);
    for (var i = 0; i < 12; i++) {
      final a = i * math.pi / 6;
      final d = Offset(math.cos(a), math.sin(a));
      canvas.drawLine(d * inner, d * outer, line..strokeWidth = 0.8);
      // Madeni para kenarı gibi çentikler
      for (var k = 1; k < 6; k++) {
        final b = a + k * math.pi / 36;
        final e = Offset(math.cos(b), math.sin(b));
        canvas.drawLine(
          e * outer,
          e * (outer - (k == 3 ? 6 : 3.5)),
          line..strokeWidth = 0.5,
        );
      }
      final g = a + math.pi / 12;
      final tp = TextPainter(
        text: TextSpan(
          text: _glyphs[i],
          style: TextStyle(
            fontFamily: 'Nunito',
            fontWeight: FontWeight.w700,
            fontSize: logo * 0.075,
            color: _gold,
            height: 1,
          ),
        ),
        textDirection: TextDirection.ltr,
        textScaler: TextScaler.noScaling,
      )..layout();
      final m = (inner + outer) / 2;
      canvas.save();
      canvas.translate(math.cos(g) * m, math.sin(g) * m);
      canvas.rotate(-rot); // simgeler dik kalsın
      canvas.saveLayer(
        null,
        Paint()..color = Color.fromRGBO(0, 0, 0, (alpha * 1.6).clamp(0, 1)),
      );
      tp.paint(canvas, Offset(-tp.width / 2, -tp.height / 2));
      canvas.restore();
      canvas.restore();
    }
    canvas.restore();
  }

  @override
  bool shouldRepaint(_CoinRingPainter o) => o.logo != logo;
}

/// Yayı soldan sağa açar.
class _Wipe extends CustomClipper<Rect> {
  const _Wipe(this.t);

  final double t;

  @override
  Rect getClip(Size size) => Rect.fromLTWH(0, 0, size.width * t, size.height);

  @override
  bool shouldReclip(_Wipe old) => old.t != t;
}

/// İnce yükleme çubuğu (EmuEzan ile aynı): animasyonla dolar, açılış
/// biterken tamamlanır.
class _ProgressBar extends AnimatedWidget {
  const _ProgressBar({
    required Animation<double> animation,
    required this.width,
    required this.done,
  }) : super(listenable: animation);

  final double width;
  final bool done;

  @override
  Widget build(BuildContext context) {
    const height = 3.0;
    final t = (listenable as Animation<double>).value;
    final value = done ? 1.0 : Curves.easeOutCubic.transform(t) * 0.92;
    return Semantics(
      label: 'Yükleniyor',
      value: '${(value * 100).round()}%',
      child: SizedBox(
        width: width,
        height: height,
        child: ClipRRect(
          borderRadius: BorderRadius.circular(height),
          child: ColoredBox(
            color: Colors.white.withValues(alpha: 0.12),
            child: Align(
              alignment: Alignment.centerLeft,
              child: FractionallySizedBox(
                widthFactor: value.clamp(0.0, 1.0),
                heightFactor: 1,
                child: const DecoratedBox(
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      colors: [Color(0xFFE2A93A), Color(0xFFF8E9D4)],
                    ),
                  ),
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
