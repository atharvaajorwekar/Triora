import 'package:flutter/material.dart';

import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../widgets/common.dart';

/// Lab values exactly as printed, with careful flags and plain explanations.
class LabValuesList extends StatelessWidget {
  final List<LabValue> values;
  const LabValuesList({super.key, required this.values});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      NoticeBox(tr('Values, units and reference ranges are shown exactly as in the report. Flags only compare a value with the range printed by the lab; what a result means depends on your overall health, so discuss it with your doctor.')),
      ...values.map((v) {
        final flag = v.flag;
        final (label, color, icon) = switch (flag) {
          'H' => (tr('Above range'), Pal.pink, Icons.arrow_upward_rounded),
          'L' => (tr('Below range'), Pal.gold, Icons.arrow_downward_rounded),
          'N' => (tr('Within range'), Pal.seaTeal, Icons.check_rounded),
          _ => (tr('No range printed'), c.subtext, Icons.help_outline_rounded),
        };
        final String? meaning = v.meaning?.v;
        return TCard(
          margin: const EdgeInsets.only(bottom: 10),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              Expanded(child: Text(v.name, style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 15))),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                decoration: BoxDecoration(color: color.withOpacity(0.18), borderRadius: BorderRadius.circular(8)),
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  Icon(icon, size: 14, color: c.text),
                  const SizedBox(width: 3),
                  Text(label, style: TextStyle(fontSize: 11.5, fontWeight: FontWeight.w700, color: c.text)),
                ]),
              ),
            ]),
            const SizedBox(height: 6),
            Row(children: [
              Text(v.value, style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: c.primary)),
              const SizedBox(width: 6),
              Text(v.unit, style: TextStyle(color: c.subtext)),
              const Spacer(),
              if (v.range.isNotEmpty) Text('${tr('Range')}: ${v.range} ${v.unit}', style: TextStyle(color: c.subtext, fontSize: 12.5)),
            ]),
            if (meaning != null) ...[
              const SizedBox(height: 6),
              Text(meaning, style: TextStyle(color: c.text, fontSize: 13, height: 1.35)),
            ],
          ]),
        );
      }),
    ]);
  }
}
