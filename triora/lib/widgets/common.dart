import 'package:flutter/material.dart';

import '../core/i18n.dart';
import '../core/theme.dart';
import '../core/utils.dart';

// ---------------------------------------------------------------------------
// Reusable Triora design-system components.
// ---------------------------------------------------------------------------

PreferredSizeWidget tAppBar(BuildContext context, String title, {List<Widget>? actions, PreferredSizeWidget? bottom}) {
  final c = context.c;
  return AppBar(
    title: Text(title, style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 19)),
    backgroundColor: c.bg,
    foregroundColor: c.text,
    surfaceTintColor: Colors.transparent,
    elevation: 0,
    scrolledUnderElevation: 0,
    centerTitle: false,
    actions: actions,
    bottom: bottom,
  );
}

class TCard extends StatelessWidget {
  final Widget child;
  final Color? color;
  final EdgeInsetsGeometry padding;
  final VoidCallback? onTap;
  final Color? borderColor;
  final EdgeInsetsGeometry margin;
  const TCard({
    super.key,
    required this.child,
    this.color,
    this.padding = const EdgeInsets.all(16),
    this.onTap,
    this.borderColor,
    this.margin = const EdgeInsets.only(bottom: 12),
  });

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Container(
      margin: margin,
      decoration: BoxDecoration(
        color: color ?? c.card,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: borderColor ?? c.border, width: 1),
        boxShadow: [BoxShadow(color: c.shadow, blurRadius: 14, offset: const Offset(0, 4))],
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: BorderRadius.circular(16),
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: onTap,
          child: Padding(padding: padding, child: child),
        ),
      ),
    );
  }
}

class IconBadge extends StatelessWidget {
  final IconData icon;
  final Color? color;
  final Color? bg;
  final double size;
  const IconBadge(this.icon, {super.key, this.color, this.bg, this.size = 44});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(color: bg ?? c.cardAlt, borderRadius: BorderRadius.circular(size * 0.3)),
      child: Icon(icon, color: color ?? c.primary, size: size * 0.52),
    );
  }
}

class SectionTitle extends StatelessWidget {
  final String title;
  final Widget? trailing;
  final EdgeInsetsGeometry padding;
  const SectionTitle(this.title, {super.key, this.trailing, this.padding = const EdgeInsets.fromLTRB(2, 18, 2, 10)});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: padding,
      child: Row(children: [
        Expanded(
          child: Text(title, style: TextStyle(fontSize: 17, fontWeight: FontWeight.w700, color: context.c.text)),
        ),
        if (trailing != null) trailing!,
      ]),
    );
  }
}

class ListRowCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final String? subtitle;
  final Widget? trailing;
  final VoidCallback? onTap;
  final Color? iconColor;
  final Color? iconBg;
  const ListRowCard({
    super.key,
    required this.icon,
    required this.title,
    this.subtitle,
    this.trailing,
    this.onTap,
    this.iconColor,
    this.iconBg,
  });

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return TCard(
      onTap: onTap,
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
      margin: const EdgeInsets.only(bottom: 10),
      child: Row(children: [
        IconBadge(icon, color: iconColor, bg: iconBg, size: 42),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(title, style: TextStyle(fontWeight: FontWeight.w600, fontSize: 15, color: c.text)),
            if (subtitle != null && subtitle!.isNotEmpty) ...[
              const SizedBox(height: 3),
              Text(subtitle!, style: TextStyle(fontSize: 13, color: c.subtext)),
            ],
          ]),
        ),
        if (trailing != null) trailing! else if (onTap != null) Icon(Icons.chevron_right_rounded, color: c.subtext),
      ]),
    );
  }
}

class EmptyState extends StatelessWidget {
  final IconData icon;
  final String title;
  final String message;
  final Widget? action;
  const EmptyState({super.key, required this.icon, required this.title, required this.message, this.action});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 22, horizontal: 16),
      child: Column(children: [
        Container(
          width: 74,
          height: 74,
          decoration: BoxDecoration(color: c.cardAlt, shape: BoxShape.circle),
          child: Icon(icon, size: 36, color: c.accent),
        ),
        const SizedBox(height: 12),
        Text(title, textAlign: TextAlign.center, style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15, color: c.text)),
        const SizedBox(height: 4),
        Text(message, textAlign: TextAlign.center, style: TextStyle(color: c.subtext, fontSize: 13)),
        if (action != null) ...[const SizedBox(height: 12), action!],
      ]),
    );
  }
}

class PrimaryButton extends StatelessWidget {
  final String label;
  final VoidCallback? onPressed;
  final IconData? icon;
  final Color? color;
  final bool expand;
  const PrimaryButton(this.label, {super.key, this.onPressed, this.icon, this.color, this.expand = true});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final style = FilledButton.styleFrom(
      backgroundColor: color ?? c.primary,
      foregroundColor: color == null ? c.onPrimary : Colors.white,
      minimumSize: Size(expand ? double.infinity : 0, 52),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      textStyle: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
    );
    return icon == null
        ? FilledButton(onPressed: onPressed, style: style, child: Text(label))
        : FilledButton.icon(onPressed: onPressed, style: style, icon: Icon(icon, size: 20), label: Text(label));
  }
}

class SecondaryButton extends StatelessWidget {
  final String label;
  final VoidCallback? onPressed;
  final IconData? icon;
  final bool expand;
  const SecondaryButton(this.label, {super.key, this.onPressed, this.icon, this.expand = true});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final style = OutlinedButton.styleFrom(
      foregroundColor: c.primary,
      side: BorderSide(color: c.primary.withOpacity(0.6)),
      minimumSize: Size(expand ? double.infinity : 0, 50),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      textStyle: const TextStyle(fontWeight: FontWeight.w600, fontSize: 15),
    );
    return icon == null
        ? OutlinedButton(onPressed: onPressed, style: style, child: Text(label))
        : OutlinedButton.icon(onPressed: onPressed, style: style, icon: Icon(icon, size: 20), label: Text(label));
  }
}

InputDecoration fieldDeco(BuildContext context, String label, {String? hint, IconData? icon, Widget? suffix}) {
  final c = context.c;
  OutlineInputBorder b(Color col, [double w = 1]) =>
      OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: BorderSide(color: col, width: w));
  return InputDecoration(
    labelText: label,
    hintText: hint,
    prefixIcon: icon == null ? null : Icon(icon, color: c.accent),
    suffixIcon: suffix,
    filled: true,
    fillColor: c.card,
    labelStyle: TextStyle(color: c.subtext),
    hintStyle: TextStyle(color: c.subtext.withOpacity(0.7)),
    contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
    border: b(c.border),
    enabledBorder: b(c.border),
    focusedBorder: b(c.primary, 1.6),
    errorBorder: b(Pal.red),
    focusedErrorBorder: b(Pal.red, 1.6),
  );
}

class AppField extends StatelessWidget {
  final TextEditingController controller;
  final String label;
  final String? hint;
  final IconData? icon;
  final TextInputType? keyboard;
  final int maxLines;
  final String? Function(String?)? validator;
  final bool obscure;
  final int? maxLength;
  final ValueChanged<String>? onChanged;
  const AppField(
    this.controller,
    this.label, {
    super.key,
    this.hint,
    this.icon,
    this.keyboard,
    this.maxLines = 1,
    this.validator,
    this.obscure = false,
    this.maxLength,
    this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: TextFormField(
        controller: controller,
        keyboardType: keyboard,
        maxLines: obscure ? 1 : maxLines,
        obscureText: obscure,
        maxLength: maxLength,
        validator: validator,
        onChanged: onChanged,
        style: TextStyle(color: context.c.text),
        decoration: fieldDeco(context, label, hint: hint, icon: icon),
      ),
    );
  }
}

String? requiredField(String? v) => (v == null || v.trim().isEmpty) ? tr('This field is required') : null;

String? optionalNumber(String? v) {
  if (v == null || v.trim().isEmpty) return null;
  return double.tryParse(v.trim()) == null ? tr('Enter a valid number') : null;
}

/// Selectable answer tile used in questionnaires.
class OptionTile extends StatelessWidget {
  final String label;
  final bool selected;
  final bool multi;
  final VoidCallback onTap;
  final int level;
  const OptionTile({super.key, required this.label, required this.selected, required this.onTap, this.multi = false, this.level = 0});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final selColor = c.primary;
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 160),
        decoration: BoxDecoration(
          color: selected ? c.mint : c.card,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: selected ? selColor : c.border, width: selected ? 1.6 : 1),
        ),
        child: Material(
          color: Colors.transparent,
          child: InkWell(
            borderRadius: BorderRadius.circular(14),
            onTap: onTap,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
              child: Row(children: [
                Icon(
                  multi
                      ? (selected ? Icons.check_box_rounded : Icons.check_box_outline_blank_rounded)
                      : (selected ? Icons.radio_button_checked_rounded : Icons.radio_button_unchecked_rounded),
                  color: selected ? selColor : c.subtext,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(label,
                      style: TextStyle(fontSize: 15, color: c.text, fontWeight: selected ? FontWeight.w600 : FontWeight.w400)),
                ),
                if (level >= 3) const Icon(Icons.warning_amber_rounded, color: Pal.red, size: 20),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}

class UrgencyBanner extends StatelessWidget {
  final int level;
  final String? message;
  const UrgencyBanner(this.level, {super.key, this.message});

  @override
  Widget build(BuildContext context) {
    final u = urgencyStyle(level);
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(color: u.color, borderRadius: BorderRadius.circular(16)),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(u.icon, color: u.fg, size: 30),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(tr('Urgency').toUpperCase(),
                style: TextStyle(color: u.fg.withOpacity(0.85), fontSize: 11, fontWeight: FontWeight.w700, letterSpacing: 1)),
            const SizedBox(height: 2),
            Text(urgencyLabel(level), style: TextStyle(color: u.fg, fontSize: 19, fontWeight: FontWeight.w800)),
            if (message != null) ...[
              const SizedBox(height: 6),
              Text(message!, style: TextStyle(color: u.fg, fontSize: 14, height: 1.35)),
            ],
          ]),
        ),
      ]),
    );
  }
}

class UrgencyChip extends StatelessWidget {
  final int level;
  const UrgencyChip(this.level, {super.key});

  @override
  Widget build(BuildContext context) {
    final u = urgencyStyle(level);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(color: u.color, borderRadius: BorderRadius.circular(8)),
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(u.icon, size: 14, color: u.fg),
        const SizedBox(width: 4),
        Text(urgencyLabel(level), style: TextStyle(color: u.fg, fontSize: 11.5, fontWeight: FontWeight.w700)),
      ]),
    );
  }
}

class NoticeBox extends StatelessWidget {
  final String text;
  final IconData icon;
  final bool danger;
  const NoticeBox(this.text, {super.key, this.icon = Icons.info_outline_rounded, this.danger = false});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(14),
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: danger ? c.dangerBg : c.warmBg,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: danger ? Pal.pink.withOpacity(0.5) : Pal.gold.withOpacity(0.6)),
      ),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(icon, color: danger ? Pal.red : c.warmText, size: 22),
        const SizedBox(width: 10),
        Expanded(
          child: Text(text, style: TextStyle(color: danger ? (c.dark ? Colors.white : Pal.red) : c.warmText, fontSize: 13.5, height: 1.35)),
        ),
      ]),
    );
  }
}

class Bullets extends StatelessWidget {
  final List<String> items;
  final IconData icon;
  final Color? color;
  const Bullets(this.items, {super.key, this.icon = Icons.check_circle_outline_rounded, this.color});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: items
          .map((e) => Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Padding(padding: const EdgeInsets.only(top: 1), child: Icon(icon, size: 18, color: color ?? c.accent)),
                  const SizedBox(width: 10),
                  Expanded(child: Text(e, style: TextStyle(fontSize: 14, height: 1.4, color: c.text))),
                ]),
              ))
          .toList(),
    );
  }
}

class DetailRow extends StatelessWidget {
  final String label;
  final String value;
  const DetailRow(this.label, this.value, {super.key});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        SizedBox(width: 130, child: Text(label, style: TextStyle(color: c.subtext, fontSize: 13.5))),
        Expanded(child: Text(value.isEmpty ? '-' : value, style: TextStyle(color: c.text, fontSize: 14, fontWeight: FontWeight.w500))),
      ]),
    );
  }
}

class MetricTile extends StatelessWidget {
  final String label;
  final String value;
  final IconData icon;
  final Color? color;
  const MetricTile({super.key, required this.label, required this.value, required this.icon, this.color});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(color: c.cardAlt, borderRadius: BorderRadius.circular(14)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(icon, size: 20, color: color ?? c.primary),
        const SizedBox(height: 8),
        Text(value, style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: c.text)),
        const SizedBox(height: 2),
        Text(label, maxLines: 2, overflow: TextOverflow.ellipsis, style: TextStyle(fontSize: 12, color: c.subtext)),
      ]),
    );
  }
}

class ProgressHeader extends StatelessWidget {
  final int step;
  final int total;
  const ProgressHeader({super.key, required this.step, required this.total});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final v = total == 0 ? 0.0 : (step + 1) / total;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text('${tr('Step')} ${step + 1} / $total', style: TextStyle(color: c.subtext, fontSize: 13, fontWeight: FontWeight.w600)),
      const SizedBox(height: 8),
      TweenAnimationBuilder<double>(
        tween: Tween(begin: 0, end: v),
        duration: const Duration(milliseconds: 350),
        builder: (context, value, _) => ClipRRect(
          borderRadius: BorderRadius.circular(8),
          child: LinearProgressIndicator(value: value, minHeight: 8, backgroundColor: c.cardAlt, color: c.primary),
        ),
      ),
    ]);
  }
}

class SelectChip extends StatelessWidget {
  final String label;
  final bool selected;
  final VoidCallback onTap;
  const SelectChip(this.label, {super.key, required this.selected, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 160),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 9),
        decoration: BoxDecoration(
          color: selected ? c.primary : c.card,
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: selected ? c.primary : c.border),
        ),
        child: Text(label,
            style: TextStyle(color: selected ? c.onPrimary : c.text, fontSize: 13.5, fontWeight: FontWeight.w600)),
      ),
    );
  }
}

Future<bool> confirmDialog(BuildContext context, String title, String message, {String? okLabel, bool danger = false}) async {
  final c = context.c;
  final r = await showDialog<bool>(
    context: context,
    builder: (ctx) => AlertDialog(
      backgroundColor: c.card,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
      title: Text(title, style: TextStyle(color: c.text, fontWeight: FontWeight.w700)),
      content: Text(message, style: TextStyle(color: c.subtext)),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(tr('Cancel'))),
        FilledButton(
          style: FilledButton.styleFrom(backgroundColor: danger ? Pal.red : c.primary, foregroundColor: Colors.white),
          onPressed: () => Navigator.pop(ctx, true),
          child: Text(okLabel ?? tr('Confirm')),
        ),
      ],
    ),
  );
  return r ?? false;
}

void showSnack(BuildContext context, String msg, {bool error = false}) {
  ScaffoldMessenger.of(context).hideCurrentSnackBar();
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(
    content: Text(msg),
    behavior: SnackBarBehavior.floating,
    backgroundColor: error ? Pal.red : Pal.navy,
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
  ));
}

Future<DateTime?> pickDate(BuildContext context, {DateTime? initial, DateTime? first, DateTime? last}) {
  final now = DateTime.now();
  return showDatePicker(
    context: context,
    initialDate: initial ?? now,
    firstDate: first ?? DateTime(1900),
    lastDate: last ?? DateTime(now.year + 10),
  );
}

Future<TimeOfDay?> pickTime(BuildContext context, {TimeOfDay? initial}) =>
    showTimePicker(context: context, initialTime: initial ?? TimeOfDay.now());

/// Field-like button that opens a picker.
class PickerField extends StatelessWidget {
  final String label;
  final String value;
  final IconData icon;
  final VoidCallback onTap;
  const PickerField({super.key, required this.label, required this.value, required this.icon, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(14),
        child: InputDecorator(
          decoration: fieldDeco(context, label, icon: icon),
          child: Text(value.isEmpty ? tr('Select') : value, style: TextStyle(color: context.c.text, fontSize: 15)),
        ),
      ),
    );
  }
}

/// Simple labelled segmented choice (e.g. sex, severity).
class ChoiceRow extends StatelessWidget {
  final List<String> values;
  final List<String> labels;
  final String? selected;
  final ValueChanged<String> onChanged;
  const ChoiceRow({super.key, required this.values, required this.labels, required this.selected, required this.onChanged});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Wrap(spacing: 8, runSpacing: 8, children: [
        for (var i = 0; i < values.length; i++)
          SelectChip(labels[i], selected: selected == values[i], onTap: () => onChanged(values[i])),
      ]),
    );
  }
}

class FieldLabel extends StatelessWidget {
  final String text;
  const FieldLabel(this.text, {super.key});
  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(bottom: 8, left: 2),
        child: Text(text, style: TextStyle(color: context.c.subtext, fontSize: 13, fontWeight: FontWeight.w600)),
      );
}

// ---------------------------------------------------------------------------
// Triora logo – teal cross-and-heart mark on a white rounded tile.
// ---------------------------------------------------------------------------
class TrioraLogo extends StatelessWidget {
  final double size;
  const TrioraLogo({super.key, this.size = 72});

  @override
  Widget build(BuildContext context) => Container(
        width: size,
        height: size,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(size * 0.24),
          boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.12), blurRadius: size * 0.15, offset: Offset(0, size * 0.04))],
        ),
        child: Image.asset('assets/triora_icon.png', width: size, height: size, filterQuality: FilterQuality.high),
      );
}

String initialsOf(String name) {
  final parts = name.trim().split(RegExp(r'\s+')).where((e) => e.isNotEmpty).toList();
  if (parts.isEmpty) return '?';
  if (parts.length == 1) return parts.first.substring(0, 1).toUpperCase();
  return (parts.first.substring(0, 1) + parts.last.substring(0, 1)).toUpperCase();
}

/// Shows a stored date nicely.
String niceDate(Object? iso) => fmtIso(iso);
