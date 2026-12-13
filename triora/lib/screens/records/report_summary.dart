import 'package:flutter/material.dart';

import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../widgets/common.dart';

/// Shows an uploaded report explained in simple words.
/// Used on the upload review screen and when opening a saved document.
class ReportSummaryView extends StatelessWidget {
  final ReportSummary s;
  const ReportSummaryView({super.key, required this.s});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final (Color tone, IconData icon) = switch (s.level) {
      'urgent' => (Pal.red, Icons.warning_amber_rounded),
      'attention' => (Pal.gold, Icons.info_outline_rounded),
      'ok' => (Pal.seaTeal, Icons.check_circle_outline_rounded),
      _ => (c.primary, Icons.description_outlined),
    };
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      // 1. In short
      Container(
        margin: const EdgeInsets.only(bottom: 12),
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: tone.withOpacity(0.12),
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: tone.withOpacity(0.55)),
        ),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Icon(icon, color: tone),
            const SizedBox(width: 8),
            Expanded(child: Text(tr('Your report in short'), style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16, color: c.text))),
          ]),
          const SizedBox(height: 10),
          Text('${tr('This report is about')}: ${s.title.v}', style: TextStyle(color: c.text, fontWeight: FontWeight.w600, height: 1.35)),
          const SizedBox(height: 6),
          Text(s.overview.v, style: TextStyle(color: c.text, height: 1.4)),
          const SizedBox(height: 10),
          Text(s.action.v, style: TextStyle(color: c.text, fontWeight: FontWeight.w700, height: 1.4)),
        ]),
      ),

      // 2. Details printed on the report
      if (s.details.isNotEmpty) ...[
        SectionTitle(tr('Details on the report')),
        TCard(child: Column(children: [for (final d in s.details) DetailRow(d.$1.v, d.$2)])),
      ],

      // 3. Test results explained
      if (s.tests.isNotEmpty) ...[
        SectionTitle(tr('Your test results explained')),
        for (final t in s.tests) _TestCard(t),
      ],

      // 4. Body readings
      if (s.readings.isNotEmpty) ...[
        SectionTitle(tr('Body readings')),
        TCard(
          child: Column(children: [
            for (var i = 0; i < s.readings.length; i++) ...[
              if (i > 0) Divider(height: 18, color: c.border),
              _ReadingRow(s.readings[i]),
            ],
          ]),
        ),
      ],

      // 5. Medicines written on the report
      if (s.medicines.isNotEmpty) ...[
        SectionTitle(tr('Medicines written on the report')),
        TCard(
          child: Column(children: [
            for (var i = 0; i < s.medicines.length; i++) ...[
              if (i > 0) Divider(height: 18, color: c.border),
              Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const IconBadge(Icons.medication_outlined, size: 36),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('${s.medicines[i].form.v}: ${s.medicines[i].name}',
                        style: TextStyle(color: c.text, fontWeight: FontWeight.w700)),
                    const SizedBox(height: 3),
                    Text('${tr('How to take')}: ${s.medicines[i].how.v}', style: TextStyle(color: c.text, height: 1.35)),
                  ]),
                ),
              ]),
            ],
          ]),
        ),
      ],

      // 6. What the doctor or lab wrote
      if (s.notes.isNotEmpty) ...[
        SectionTitle(tr('What the doctor or lab wrote')),
        TCard(child: Bullets(s.notes, icon: Icons.notes_rounded)),
      ],

      // 7. Medical words in simple language
      if (s.words.isNotEmpty) ...[
        SectionTitle(tr('Medical words made simple')),
        TCard(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            for (final w in s.words)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 4),
                child: RichText(
                  text: TextSpan(style: TextStyle(color: c.text, fontSize: 14, height: 1.35), children: [
                    TextSpan(text: '${w.$1[0].toUpperCase()}${w.$1.substring(1)}', style: const TextStyle(fontWeight: FontWeight.w700)),
                    TextSpan(text: '  =  ${w.$2.v}'),
                  ]),
                ),
              ),
          ]),
        ),
      ],

      const SizedBox(height: 4),
      NoticeBox(tr('This explanation helps you understand your report. It is not a diagnosis. Your doctor will tell you what it means for you.')),
    ]);
  }
}

class _TestCard extends StatelessWidget {
  final SimpleTest t;
  const _TestCard(this.t);

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final (Color color, IconData icon) = switch (t.flag) {
      'H' => (Pal.pink, Icons.arrow_upward_rounded),
      'L' => (Pal.gold, Icons.arrow_downward_rounded),
      'N' => (Pal.seaTeal, Icons.check_rounded),
      _ => (c.subtext, Icons.remove_rounded),
    };
    final rangeNote = t.rangeSource == 'usual' ? tr('usual range') : tr('from your report');
    return TCard(
      margin: const EdgeInsets.only(bottom: 10),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(child: Text(t.name, style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 15))),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
            decoration: BoxDecoration(color: color.withOpacity(0.18), borderRadius: BorderRadius.circular(10)),
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              Icon(icon, size: 14, color: c.text),
              const SizedBox(width: 4),
              Text(t.status.v, style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: c.text)),
            ]),
          ),
        ]),
        const SizedBox(height: 6),
        Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
          Text(t.value, style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: c.primary)),
          const SizedBox(width: 6),
          Padding(padding: const EdgeInsets.only(bottom: 2), child: Text(t.unit, style: TextStyle(color: c.subtext))),
        ]),
        if (t.range.isNotEmpty) ...[
          const SizedBox(height: 2),
          Text('${tr('Normal range')}: ${t.range} ${t.unit}  ($rangeNote)', style: TextStyle(color: c.subtext, fontSize: 12.5)),
        ],
        if (t.about != null) ...[
          const SizedBox(height: 8),
          Text('${tr('What is this?')} ${t.about!.v}', style: TextStyle(color: c.text, fontSize: 13.5, height: 1.35)),
        ],
        if (t.meaning != null) ...[
          const SizedBox(height: 4),
          Text('${tr('What it may mean:')} ${t.meaning!.v}', style: TextStyle(color: c.text, fontSize: 13.5, height: 1.35)),
        ],
      ]),
    );
  }
}

class _ReadingRow extends StatelessWidget {
  final SimpleReading r;
  const _ReadingRow(this.r);

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final color = switch (r.level) { 'alert' => Pal.red, 'warn' => Pal.gold, _ => Pal.seaTeal };
    return Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Container(margin: const EdgeInsets.only(top: 5), width: 10, height: 10, decoration: BoxDecoration(color: color, shape: BoxShape.circle)),
      const SizedBox(width: 10),
      Expanded(
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('${r.name.v}: ${r.value}', style: TextStyle(color: c.text, fontWeight: FontWeight.w700)),
          const SizedBox(height: 2),
          Text(r.status.v, style: TextStyle(color: c.text, height: 1.35)),
        ]),
      ),
    ]);
  }
}
