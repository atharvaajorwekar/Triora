import 'package:flutter/material.dart';

/// Sea Breeze (primary identity) + Sunset Vibes (accents & alerts).
class Pal {
  // Sea Breeze
  static const paleAqua = Color(0xFFE0F7FA);
  static const softMint = Color(0xFFB2EBE2);
  static const seaTeal = Color(0xFF4DB6AC);
  static const deepTeal = Color(0xFF00796B);
  static const navy = Color(0xFF023047);
  // Sunset Vibes
  static const cream = Color(0xFFFFE5B4);
  static const gold = Color(0xFFFFC371);
  static const coral = Color(0xFFFF8A65);
  static const pink = Color(0xFFFF5E62);
  static const red = Color(0xFFD84343);
}

/// Theme-aware semantic colours used by every screen.
class AppColors {
  final bool dark;
  const AppColors(this.dark);

  Color get bg => dark ? const Color(0xFF011C28) : const Color(0xFFF4FAFA);
  Color get card => dark ? const Color(0xFF05324A) : Colors.white;
  Color get cardAlt => dark ? const Color(0xFF0A4058) : Pal.paleAqua;
  Color get mint => dark ? const Color(0xFF0E4B5F) : Pal.softMint;
  Color get text => dark ? const Color(0xFFE8F7F8) : Pal.navy;
  Color get subtext => dark ? const Color(0xFFA8C7D0) : const Color(0xFF4D6976);
  Color get primary => dark ? Pal.seaTeal : Pal.deepTeal;
  Color get onPrimary => dark ? Pal.navy : Colors.white;
  Color get accent => Pal.seaTeal;
  Color get border => dark ? const Color(0xFF15516B) : const Color(0xFFD3EAEA);
  Color get warmBg => dark ? const Color(0xFF3A2D15) : const Color(0xFFFFF4DE);
  Color get warmText => dark ? Pal.cream : const Color(0xFF7A4A00);
  Color get dangerBg => dark ? const Color(0xFF4A1A1E) : const Color(0xFFFDE8E8);
  Color get shadow => dark ? Colors.black.withOpacity(0.25) : const Color(0xFF00796B).withOpacity(0.07);
}

extension CtxColors on BuildContext {
  AppColors get c => AppColors(Theme.of(this).brightness == Brightness.dark);
  TextTheme get tt => Theme.of(this).textTheme;
}

ThemeData buildTheme(bool dark) {
  final c = AppColors(dark);
  final scheme = ColorScheme(
    brightness: dark ? Brightness.dark : Brightness.light,
    primary: c.primary,
    onPrimary: c.onPrimary,
    primaryContainer: c.mint,
    onPrimaryContainer: c.text,
    secondary: Pal.seaTeal,
    onSecondary: Pal.navy,
    secondaryContainer: c.mint,
    onSecondaryContainer: c.text,
    tertiary: Pal.coral,
    onTertiary: Colors.white,
    error: Pal.red,
    onError: Colors.white,
    surface: c.card,
    onSurface: c.text,
    outline: c.border,
  );
  final base = ThemeData(
    useMaterial3: true,
    brightness: dark ? Brightness.dark : Brightness.light,
    colorScheme: scheme,
    scaffoldBackgroundColor: c.bg,
    dividerColor: c.border,
    visualDensity: VisualDensity.standard,
  );
  return base.copyWith(
    textTheme: base.textTheme.apply(bodyColor: c.text, displayColor: c.text),
  );
}

/// Urgency levels used everywhere: 0 home care, 1 routine, 2 urgent, 3 emergency.
class UrgencyStyle {
  final Color color;
  final Color fg;
  final IconData icon;
  const UrgencyStyle(this.color, this.fg, this.icon);
}

UrgencyStyle urgencyStyle(int level) {
  switch (level) {
    case 3:
      return const UrgencyStyle(Pal.red, Colors.white, Icons.emergency_outlined);
    case 2:
      return const UrgencyStyle(Pal.pink, Colors.white, Icons.local_hospital_outlined);
    case 1:
      return const UrgencyStyle(Pal.gold, Pal.navy, Icons.event_available_outlined);
    default:
      return const UrgencyStyle(Pal.seaTeal, Pal.navy, Icons.home_outlined);
  }
}
