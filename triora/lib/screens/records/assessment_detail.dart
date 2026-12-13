import 'dart:convert';

import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/backend.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../services/report_service.dart';
import '../../widgets/common.dart';
import '../assess/adult_spec.dart';
import '../assess/pediatric.dart';
import '../assess/result_screen.dart';
import '../common/report_viewer.dart';

/// A previously saved assessment, re-rendered in the current language.
class AssessmentDetailScreen extends StatefulWidget {
  final int id;
  const AssessmentDetailScreen({super.key, required this.id});
  @override
  State<AssessmentDetailScreen> createState() => _AssessmentDetailScreenState();
}

class _AssessmentDetailScreenState extends State<AssessmentDetailScreen> {
  DbRow? _a;
  DbRow? _patient;
  List<DbRow> _reports = [];
  Map<String, dynamic> _data = {};
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final a = await Db.byId('assessments', widget.id);
    DbRow? p;
    if (a != null && a['patient_id'] != null) p = await Db.byId('patients', a['patient_id'] as Object);
    final reps = await Db.all('reports', where: 'assessment_id = ?', args: [widget.id], orderBy: 'created DESC');
    Map<String, dynamic> data = {};
    try {
      data = Map<String, dynamic>.from(jsonDecode(a?['data'] as String? ?? '{}') as Map);
    } catch (_) {}
    if (mounted) {
      setState(() {
        _a = a;
        _patient = p;
        _reports = reps;
        _data = data;
      });
    }
  }

  Future<void> _report() async {
    setState(() => _busy = true);
    try {
      final rid = await ReportService.assessmentReport(widget.id);
      Bus.bump();
      await _load();
      if (mounted) await openReport(context, rid);
    } catch (e) {
      if (mounted) showSnack(context, '${tr('Could not create the report')}: $e', error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _delete() async {
    final ok = await confirmDialog(context, tr('Delete assessment?'), tr('This assessment will be removed from this device.'),
        okLabel: tr('Delete'), danger: true);
    if (!ok) return;
    await Db.delete('assessments', widget.id);
    Bus.bump();
    if (mounted) Navigator.of(context).pop();
  }

  Future<Widget>? _bodyFuture;

  /// Re-evaluates the saved answers with the Python engine (in the current language).
  Future<Widget> _buildBody() async {
    final a = _a!;
    final kind = _data['kind'];
    if (kind == 'adult') {
      final (spec, answers) = AdultSpec.fromJson(_data);
      final result = await spec.evaluate(answers);
      return AdultResultBody(spec: spec, result: result);
    }
    if (kind == 'pediatric') {
      final res = await Backend.call('/child/assess', {'input': _data['input'] ?? {}});
      final r = PedResult.fromJson(res);
      return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        UrgencyBanner(r.urgency),
        PedResultBody(result: r),
      ]);
    }
    return Column(children: [UrgencyBanner(a['urgency'] as int? ?? 0), TCard(child: Text('${a['outcome'] ?? ''}'))]);
  }

  Widget _body(BuildContext context) {
    _bodyFuture ??= _buildBody();
    return FutureBuilder<Widget>(
      future: _bodyFuture,
      builder: (context, snap) {
        if (snap.hasError) return NoticeBox('${snap.error}', danger: true);
        if (!snap.hasData) return const Padding(padding: EdgeInsets.all(24), child: Center(child: CircularProgressIndicator()));
        return snap.data!;
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final a = _a;
    return Scaffold(
      appBar: tAppBar(context, tr('Assessment details'), actions: [
        if (a != null) IconButton(tooltip: tr('Delete'), icon: const Icon(Icons.delete_outline_rounded), onPressed: _delete),
      ]),
      body: a == null
          ? const Center(child: CircularProgressIndicator())
          : ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 28), children: [
              TCard(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('${a['title']}', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16, color: c.text)),
                  const SizedBox(height: 4),
                  Text(fmtIso(a['created'], withTime: true), style: TextStyle(color: c.subtext)),
                  if (_patient != null) ...[
                    const SizedBox(height: 4),
                    Text('${tr('Patient')}: ${_patient!['name']} (${_patient!['id']})', style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                  ],
                ]),
              ),
              _body(context),
              SectionTitle(tr('Reports')),
              ..._reports.map((r) => ListRowCard(
                    icon: Icons.picture_as_pdf_outlined,
                    title: '${r['id']}',
                    subtitle: fmtIso(r['created'], withTime: true),
                    iconColor: Pal.coral,
                    onTap: () => openReport(context, r['id'] as String),
                  )),
              SecondaryButton(_busy ? tr('Creating report...') : tr('Generate PDF report'),
                  icon: Icons.picture_as_pdf_outlined, onPressed: _busy ? null : _report),
            ]),
    );
  }
}
