import 'dart:async';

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
                  child: Center(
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
                              introLogoWidth(MediaQuery.sizeOf(context)) * 0.5,
                          done: _finishing,
                        ),
                      ],
                    ),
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

/// Yayı soldan sağa açar.
class _Wipe extends CustomClipper<Rect> {
  const _Wipe(this.t);

  final double t;

  @override
  Rect getClip(Size size) =>
      Rect.fromLTWH(0, 0, size.width * t, size.height);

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
