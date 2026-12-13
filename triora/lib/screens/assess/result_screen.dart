import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/models.dart';
import '../../core/i18n.dart';
import '../../core/theme.dart';
import '../../services/report_service.dart';
import '../../widgets/common.dart';
import '../common/report_viewer.dart';
import 'adult_spec.dart';
import 'question_flow.dart';

/// Result of an adult assessment, with save and report actions.
class AdultResultScreen extends StatefulWidget {
  final AdultSpec spec;
  final Map<String, Set<int>> answers;
  final AdultResult result;
  final bool stoppedEarly;
  const AdultResultScreen({super.key, required this.spec, required this.answers, required this.result, this.stoppedEarly = false});

  @override
  State<AdultResultScreen> createState() => _AdultResultScreenState();
}

class _AdultResultScreenState extends State<AdultResultScreen> {
  int? _savedId;
  bool _busy = false;

  Future<int> _save() async {
    if (_savedId != null) return _savedId!;
    final id = await widget.spec.save(widget.answers);
    Bus.bump();
    setState(() => _savedId = id);
    return id;
  }

  Future<void> _report() async {
    setState(() => _busy = true);
    try {
      final id = await _save();
      final reportId = await ReportService.assessmentReport(id);
      Bus.bump();
      if (!mounted) return;
      await openReport(context, reportId);
    } catch (e) {
      if (mounted) showSnack(context, '${tr('Could not create the report')}: $e', error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: tAppBar(context, tr('Assessment result')),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.fromLTRB(18, 6, 18, 28),
          children: [
            AdultResultBody(spec: widget.spec, result: widget.result, stoppedEarly: widget.stoppedEarly),
            const SizedBox(height: 8),
            if (_savedId == null)
              PrimaryButton(tr('Save assessment'), icon: Icons.save_outlined, onPressed: _busy ? null : () async {
                await _save();
                if (mounted) showSnack(context, tr('Assessment saved to your records'));
              })
            else
              NoticeBox(tr('Assessment saved to your records'), icon: Icons.check_circle_outline_rounded),
            const SizedBox(height: 10),
            SecondaryButton(_busy ? tr('Creating report...') : tr('Generate PDF report'),
                icon: Icons.picture_as_pdf_outlined, onPressed: _busy ? null : _report),
            const SizedBox(height: 10),
            TextButton.icon(
              onPressed: () => Navigator.of(context).pop(),
              icon: const Icon(Icons.done_rounded),
              label: Text(tr('Done')),
            ),
          ],
        ),
      ),
    );
  }
}

/// Shared rendering of an adult result (also used in assessment history).
class AdultResultBody extends StatelessWidget {
  final AdultSpec spec;
  final AdultResult result;
  final bool stoppedEarly;
  const AdultResultBody({super.key, required this.spec, required this.result, this.stoppedEarly = false});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final r = result;
    final related = spec.moduleId == null ? spec.relatedFrom(r) : const <Module>[];
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      if (r.level >= lvEmergency) _EmergencyBox(),
      UrgencyBanner(r.level, message: r.outcome.v),
      if (stoppedEarly)
        NoticeBox(tr('The assessment stopped early because a warning sign was reported. Please act on this now.'),
            danger: true, icon: Icons.warning_amber_rounded),
      SectionTitle(tr('Recommended next steps'), padding: const EdgeInsets.fromLTRB(2, 8, 2, 8)),
      TCard(
        child: Bullets(r.nextSteps.map((e) => e.v).toList(), icon: Icons.arrow_circle_right_outlined),
      ),
      SectionTitle(tr('Possible explanations')),
      NoticeBox(tr('These are possibilities to discuss with a doctor - not a diagnosis.'), icon: Icons.info_outline_rounded),
      if (r.possible.isEmpty)
        TCard(child: Text(tr('No specific pattern was identified from your answers.'), style: TextStyle(color: c.subtext)))
      else
        ...r.possible.asMap().entries.map((e) => TCard(
              child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Container(
                  width: 28,
                  height: 28,
                  alignment: Alignment.center,
                  decoration: BoxDecoration(color: c.cardAlt, shape: BoxShape.circle),
                  child: Text('${e.key + 1}', style: TextStyle(color: c.primary, fontWeight: FontWeight.w800)),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('${tr('Possible')}: ${e.value.name.v}', style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 15)),
                    const SizedBox(height: 4),
                    Text(e.value.desc.v, style: TextStyle(color: c.subtext, fontSize: 13.5, height: 1.35)),
                  ]),
                ),
              ]),
            )),
      SectionTitle(tr('Why this recommendation')),
      TCard(
        child: Bullets(
          r.reasons.isEmpty ? [tr('No warning signs or risk factors were reported, and your symptoms fit a pattern that usually settles with home care.')] : r.reasons.map((e) => e.v).toList(),
          icon: Icons.psychology_alt_outlined,
        ),
      ),
      if (r.warning.isNotEmpty) ...[
        SectionTitle(tr('Warning signs - get urgent help if')),
        TCard(
          color: c.dangerBg,
          borderColor: Pal.pink.withOpacity(0.4),
          child: Bullets(r.warning.map((e) => e.v).toList(), icon: Icons.warning_amber_rounded, color: Pal.red),
        ),
      ],
      if (r.level <= lvRoutine) ...[
        SectionTitle(tr('Self-care guidance')),
        TCard(child: Bullets(r.selfCare.map((e) => e.v).toList())),
      ] else ...[
        SectionTitle(tr('Self-care guidance')),
        NoticeBox(tr('Because of the urgency level, do not rely on home care alone. Get medical help first.'), danger: true),
      ],
      if (r.avoid.isNotEmpty) ...[
        SectionTitle(tr('Things to avoid')),
        TCard(child: Bullets(r.avoid.map((e) => e.v).toList(), icon: Icons.block_rounded, color: Pal.coral)),
      ],
      if (related.isNotEmpty) ...[
        SectionTitle(tr('Focused guidance for your symptoms')),
        ...related.map((m) => ListRowCard(
              icon: m.icon,
              title: m.name.v,
              subtitle: m.desc.v,
              onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => QuestionFlowScreen(spec: AdultSpec(moduleId: m.id)))),
            )),
      ],
      const SizedBox(height: 6),
      Text(
        tr('Triora gives health guidance only. It does not diagnose and does not replace a qualified doctor. If you are worried, seek medical care.'),
        style: TextStyle(color: c.subtext, fontSize: 12, height: 1.4),
      ),
      const SizedBox(height: 14),
    ]);
  }
}

class _EmergencyBox extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(color: Pal.red, borderRadius: BorderRadius.circular(16)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          const Icon(Icons.emergency_outlined, color: Colors.white, size: 30),
          const SizedBox(width: 10),
          Expanded(
            child: Text(tr('Seek emergency care now'),
                style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w800, fontSize: 19)),
          ),
        ]),
        const SizedBox(height: 8),
        Text(tr('Call 112 (emergency) or 108 (ambulance), or go to the nearest hospital emergency department. Do not drive yourself if you feel unwell.'),
            style: const TextStyle(color: Colors.white, fontSize: 14.5, height: 1.4)),
      ]),
    );
  }
}
