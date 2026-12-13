import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../widgets/common.dart';
import '../records/assessment_detail.dart';
import 'adult_spec.dart';
import 'question_flow.dart';
import 'symptom_picker.dart';

/// ASSESS tab - start a symptom assessment, pick a common concern or resume one.
class AssessHome extends StatefulWidget {
  const AssessHome({super.key});
  @override
  State<AssessHome> createState() => _AssessHomeState();
}

class _AssessHomeState extends State<AssessHome> {
  List<DbRow> _recent = [];

  @override
  void initState() {
    super.initState();
    Bus.rev.addListener(_load);
    _load();
  }

  @override
  void dispose() {
    Bus.rev.removeListener(_load);
    super.dispose();
  }

  Future<void> _load() async {
    final r = await Db.all('assessments', orderBy: 'created DESC', limit: 3);
    if (mounted) setState(() => _recent = r);
  }

  Future<void> _go(Widget page) async {
    await Navigator.of(context).push(MaterialPageRoute(builder: (_) => page));
    if (mounted) setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final resume = AdultSpec.loadProgress();
    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.fromLTRB(18, 16, 18, 28),
          children: [
            Text(tr('Health Assessment'), style: TextStyle(fontSize: 26, fontWeight: FontWeight.w800, color: c.text)),
            const SizedBox(height: 4),
            Text(tr("Tell us what you're experiencing."), style: TextStyle(fontSize: 15, color: c.subtext)),
            const SizedBox(height: 16),
            // Search (opens the symptom selector with the keyboard ready)
            InkWell(
              borderRadius: BorderRadius.circular(14),
              onTap: () => _go(const SymptomPickerScreen(focusSearch: true)),
              child: IgnorePointer(
                child: TextField(
                  readOnly: true,
                  decoration: fieldDeco(context, tr('Search symptoms'), hint: tr('e.g. fever, cough, headache'), icon: Icons.search_rounded),
                ),
              ),
            ),
            const SizedBox(height: 12),
            PrimaryButton(tr('Start assessment'), icon: Icons.play_arrow_rounded, onPressed: () => _go(const SymptomPickerScreen())),
            if (resume != null) ...[
              const SizedBox(height: 14),
              TCard(
                color: c.warmBg,
                borderColor: Pal.gold.withOpacity(0.6),
                child: Row(children: [
                  Icon(Icons.history_toggle_off_rounded, color: c.warmText),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(tr('Unfinished assessment'), style: TextStyle(fontWeight: FontWeight.w700, color: c.warmText)),
                      Text('${resume.$1.title}${resume.$4 == null ? '' : ' · ${fmtIso(resume.$4!.toIso8601String(), withTime: true)}'}',
                          style: TextStyle(color: c.text, fontSize: 13)),
                    ]),
                  ),
                  IconButton(
                    tooltip: tr('Discard'),
                    onPressed: () {
                      AdultSpec.clearProgress();
                      setState(() {});
                    },
                    icon: Icon(Icons.close_rounded, color: c.subtext),
                  ),
                  FilledButton(
                    onPressed: () => _go(QuestionFlowScreen(spec: resume.$1, initialAnswers: resume.$2, initialStep: resume.$3)),
                    child: Text(tr('Resume')),
                  ),
                ]),
              ),
            ],
            SectionTitle(tr('Common Health Concerns')),
            LayoutBuilder(builder: (context, box) {
              final cols = box.maxWidth > 560 ? 3 : 2;
              const gap = 10.0;
              final w = (box.maxWidth - gap * (cols - 1)) / cols;
              return Wrap(spacing: gap, runSpacing: gap, children: [
                for (final m in Content.I.modules)
                  SizedBox(
                    width: w,
                    child: _ConcernCard(
                      icon: m.icon,
                      title: m.name.v,
                      desc: m.desc.v,
                      onTap: () => _go(QuestionFlowScreen(spec: AdultSpec(moduleId: m.id))),
                    ),
                  ),
              ]);
            }),
            if (_recent.isNotEmpty) ...[
              SectionTitle(tr('Previous assessments')),
              ..._recent.map((a) => ListRowCard(
                    icon: Icons.assignment_outlined,
                    title: a['title'] as String,
                    subtitle: fmtIso(a['created'], withTime: true),
                    trailing: UrgencyChip(a['urgency'] as int? ?? 0),
                    onTap: () => _go(AssessmentDetailScreen(id: a['id'] as int)),
                  )),
            ],
            const SizedBox(height: 10),
            Text(tr('Triora gives health guidance only. It does not diagnose and does not replace a qualified doctor. If you are worried, seek medical care.'),
                style: TextStyle(color: c.subtext, fontSize: 12, height: 1.4)),
          ],
        ),
      ),
    );
  }
}

class _ConcernCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final String desc;
  final VoidCallback onTap;
  const _ConcernCard({required this.icon, required this.title, required this.desc, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return TCard(
      margin: EdgeInsets.zero,
      padding: const EdgeInsets.all(14),
      onTap: onTap,
      child: SizedBox(
        height: 110 * AppState.I.textScale + 24,
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          IconBadge(icon, size: 40),
          const SizedBox(height: 10),
          Text(title, maxLines: 2, overflow: TextOverflow.ellipsis, style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 14.5)),
          const SizedBox(height: 3),
          Expanded(
            child: Text(desc, maxLines: 2, overflow: TextOverflow.ellipsis, style: TextStyle(color: c.subtext, fontSize: 12)),
          ),
          Row(children: [
            Text(tr('Start'), style: TextStyle(color: c.primary, fontWeight: FontWeight.w700, fontSize: 12.5)),
            Icon(Icons.chevron_right_rounded, size: 18, color: c.primary),
          ]),
        ]),
      ),
    );
  }
}
