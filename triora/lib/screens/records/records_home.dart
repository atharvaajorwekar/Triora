import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../services/report_service.dart';
import '../../widgets/common.dart';
import '../assess/document_analysis.dart';
import '../common/report_viewer.dart';
import 'assessment_detail.dart';
import 'document_detail.dart';
import 'patients.dart';

/// RECORDS tab - documents, assessment history, patients, follow-ups, reports.
class RecordsHome extends StatefulWidget {
  const RecordsHome({super.key});
  @override
  State<RecordsHome> createState() => _RecordsHomeState();
}

class _RecordsHomeState extends State<RecordsHome> with SingleTickerProviderStateMixin {
  late final TabController _tabs = TabController(length: 5, vsync: this);
  String _query = '';
  int _days = 0; // 0 = all time
  bool _newestFirst = true;
  String _docCat = 'all';
  int _urgency = -1;
  String _assessType = 'all';

  List<DbRow> _docs = [];
  List<DbRow> _assess = [];
  List<DbRow> _patients = [];
  List<DbRow> _follow = [];
  List<DbRow> _reports = [];

  @override
  void initState() {
    super.initState();
    _tabs.addListener(() {
      if (!_tabs.indexIsChanging && mounted) setState(() {});
    });
    Bus.rev.addListener(_load);
    _load();
  }

  @override
  void dispose() {
    Bus.rev.removeListener(_load);
    _tabs.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    final docs = await Db.all('documents', orderBy: 'created DESC');
    final assess = await Db.all('assessments', orderBy: 'created DESC');
    final patients = await Db.all('patients', orderBy: 'created DESC');
    final follow = await Db.all('followups', orderBy: 'due');
    final reports = await Db.all('reports', orderBy: 'created DESC');
    if (!mounted) return;
    setState(() {
      _docs = docs;
      _assess = assess;
      _patients = patients;
      _follow = follow;
      _reports = reports;
    });
  }

  List<DbRow> _filter(List<DbRow> rows, String dateKey, String Function(DbRow) text) {
    final q = _query.toLowerCase();
    final since = _days == 0 ? null : DateTime.now().subtract(Duration(days: _days));
    final out = rows.where((r) {
      if (q.isNotEmpty && !text(r).toLowerCase().contains(q)) return false;
      if (since != null) {
        final d = parseDt(r[dateKey]);
        if (d == null || d.isBefore(since)) return false;
      }
      return true;
    }).toList();
    out.sort((a, b) {
      final cmp = '${a[dateKey]}'.compareTo('${b[dateKey]}');
      return _newestFirst ? -cmp : cmp;
    });
    return out;
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      body: SafeArea(
        child: NestedScrollView(
          headerSliverBuilder: (context, _) => [
            SliverToBoxAdapter(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(18, 16, 18, 8),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(tr('Records'), style: TextStyle(fontSize: 26, fontWeight: FontWeight.w800, color: c.text)),
                  const SizedBox(height: 4),
                  Text(tr('Your documents, assessments, patients and reports'), style: TextStyle(color: c.subtext)),
                  const SizedBox(height: 14),
                  TextField(
                    onChanged: (v) => setState(() => _query = v.trim()),
                    style: TextStyle(color: c.text),
                    decoration: fieldDeco(context, tr('Search records'), icon: Icons.search_rounded),
                  ),
                  const SizedBox(height: 10),
                  SingleChildScrollView(
                    scrollDirection: Axis.horizontal,
                    child: Row(children: [
                      for (final d in const [0, 7, 30, 365]) ...[
                        SelectChip(
                          d == 0 ? tr('All time') : (d == 7 ? tr('Last 7 days') : (d == 30 ? tr('Last 30 days') : tr('Last year'))),
                          selected: _days == d,
                          onTap: () => setState(() => _days = d),
                        ),
                        const SizedBox(width: 8),
                      ],
                      SelectChip(_newestFirst ? tr('Newest first') : tr('Oldest first'), selected: false,
                          onTap: () => setState(() => _newestFirst = !_newestFirst)),
                    ]),
                  ),
                ]),
              ),
            ),
            SliverToBoxAdapter(
              child: TabBar(
                controller: _tabs,
                isScrollable: true,
                tabAlignment: TabAlignment.start,
                labelColor: c.primary,
                unselectedLabelColor: c.subtext,
                indicatorColor: c.primary,
                dividerColor: c.border,
                labelStyle: const TextStyle(fontWeight: FontWeight.w700),
                tabs: [
                  Tab(text: tr('Documents')),
                  Tab(text: tr('Assessments')),
                  Tab(text: tr('Patients')),
                  Tab(text: tr('Follow-ups')),
                  Tab(text: tr('Reports')),
                ],
              ),
            ),
          ],
          body: TabBarView(controller: _tabs, children: [
            _documentsTab(context),
            _assessmentsTab(context),
            _patientsTab(context),
            _followupsTab(context),
            _reportsTab(context),
          ]),
        ),
      ),
    );
  }

  Widget _list(List<Widget> children) => ListView(padding: const EdgeInsets.fromLTRB(18, 12, 18, 28), children: children);

  // ---------------- Documents
  Widget _documentsTab(BuildContext context) {
    var rows = _filter(_docs, 'created', (r) => '${r['title']} ${r['category']}');
    if (_docCat != 'all') rows = rows.where((r) => r['category'] == _docCat).toList();
    return _list([
      Wrap(spacing: 8, runSpacing: 8, children: [
        SelectChip(tr('All'), selected: _docCat == 'all', onTap: () => setState(() => _docCat = 'all')),
        for (final k in documentCategories) SelectChip(categoryLabel(k), selected: _docCat == k, onTap: () => setState(() => _docCat = k)),
      ]),
      const SizedBox(height: 12),
      if (rows.isEmpty)
        EmptyState(
          icon: Icons.folder_open_outlined,
          title: tr('No documents'),
          message: tr('Documents you analyse and save in the Assess section are stored here.'),
        ),
      ...rows.map((d) => ListRowCard(
            icon: _docIcon(d['file_type'] as String?),
            title: '${d['title']}',
            subtitle: '${categoryLabel(d['category'] as String? ?? 'medical')} · ${(d['file_type'] ?? '').toString().toUpperCase()} · ${fmtIso(d['created'])}',
            iconBg: d['category'] == 'lab' ? context.c.warmBg : null,
            iconColor: d['category'] == 'lab' ? context.c.warmText : null,
            onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => DocumentDetailScreen(id: d['id'] as int))),
          )),
    ]);
  }

  IconData _docIcon(String? t) {
    switch (t) {
      case 'pdf':
        return Icons.picture_as_pdf_outlined;
      case 'jpg':
      case 'jpeg':
      case 'png':
        return Icons.image_outlined;
      case 'docx':
        return Icons.article_outlined;
      default:
        return Icons.description_outlined;
    }
  }

  // ---------------- Assessments
  Widget _assessmentsTab(BuildContext context) {
    var rows = _filter(_assess, 'created', (r) => '${r['title']} ${r['outcome'] ?? ''}');
    if (_urgency >= 0) rows = rows.where((r) => r['urgency'] == _urgency).toList();
    if (_assessType != 'all') {
      rows = rows.where((r) => _assessType == 'pediatric' ? r['type'] == 'pediatric' : r['type'] != 'pediatric').toList();
    }
    return _list([
      Wrap(spacing: 8, runSpacing: 8, children: [
        SelectChip(tr('All'), selected: _assessType == 'all' && _urgency < 0, onTap: () => setState(() {
              _assessType = 'all';
              _urgency = -1;
            })),
        SelectChip(tr('Adult'), selected: _assessType == 'adult', onTap: () => setState(() => _assessType = 'adult')),
        SelectChip(tr('Child (IMCI)'), selected: _assessType == 'pediatric', onTap: () => setState(() => _assessType = 'pediatric')),
        for (var l = 3; l >= 0; l--)
          SelectChip(urgencyLabel(l), selected: _urgency == l, onTap: () => setState(() => _urgency = _urgency == l ? -1 : l)),
      ]),
      const SizedBox(height: 12),
      if (rows.isEmpty)
        EmptyState(icon: Icons.assignment_outlined, title: tr('No assessments'), message: tr('Completed assessments are saved here in date order.')),
      ...rows.map((a) => TCard(
            onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => AssessmentDetailScreen(id: a['id'] as int))),
            margin: const EdgeInsets.only(bottom: 10),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Icon(a['type'] == 'pediatric' ? Icons.child_care_outlined : Icons.monitor_heart_outlined, color: context.c.accent, size: 20),
                const SizedBox(width: 8),
                Expanded(child: Text(fmtIso(a['created'], withTime: true), style: TextStyle(color: context.c.subtext, fontSize: 12.5))),
                UrgencyChip(a['urgency'] as int? ?? 0),
              ]),
              const SizedBox(height: 8),
              Text('${a['title']}', style: TextStyle(fontWeight: FontWeight.w700, color: context.c.text, fontSize: 15)),
              if ((a['outcome'] ?? '').toString().isNotEmpty) ...[
                const SizedBox(height: 3),
                Text('${tr('Outcome')}: ${a['outcome']}', style: TextStyle(color: context.c.subtext, fontSize: 13)),
              ],
            ]),
          )),
    ]);
  }

  // ---------------- Patients
  Widget _patientsTab(BuildContext context) {
    final rows = _filter(_patients, 'created', (r) => '${r['name']} ${r['id']} ${r['guardian'] ?? ''} ${r['phone'] ?? ''}');
    return _list([
      PrimaryButton(tr('Register new patient'), icon: Icons.person_add_alt_1_outlined, onPressed: () async {
        await Navigator.of(context).push(MaterialPageRoute(builder: (_) => const PatientFormScreen()));
      }),
      const SizedBox(height: 12),
      if (rows.isEmpty) EmptyState(icon: Icons.people_outline_rounded, title: tr('No patients'), message: tr('Registered patients appear here.')),
      ...rows.map((p) => ListRowCard(
            icon: Icons.person_outline_rounded,
            title: '${p['name']}',
            subtitle: '${p['id']} · ${sexLabel(p['sex'])} · ${fmtIso(p['dob'])}',
            onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => PatientDetailScreen(id: p['id'] as String))),
          )),
    ]);
  }

  // ---------------- Follow-ups
  Widget _followupsTab(BuildContext context) {
    final rows = _filter(_follow, 'due', (r) => '${r['reason'] ?? ''} ${r['patient_id'] ?? ''}');
    final pending = rows.where((f) => f['status'] == 'pending').toList();
    final history = rows.where((f) => f['status'] != 'pending').toList();
    String patientName(Object? id) {
      for (final p in _patients) {
        if (p['id'] == id) return '${p['name']}';
      }
      return '${id ?? ''}';
    }

    Widget card(DbRow f) {
      final due = parseDt(f['due']) ?? DateTime.now();
      final overdue = f['status'] == 'pending' && due.isBefore(DateTime.now());
      return TCard(
        margin: const EdgeInsets.only(bottom: 10),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            IconBadge(Icons.event_repeat_outlined, color: overdue ? Pal.red : null, size: 40),
            const SizedBox(width: 12),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(patientName(f['patient_id']), style: TextStyle(fontWeight: FontWeight.w700, color: context.c.text)),
                Text('${fmtDate(due)} · ${overdue ? tr('Overdue') : followStatus(f['status'] as String?)}',
                    style: TextStyle(color: overdue ? Pal.red : context.c.subtext, fontSize: 13)),
              ]),
            ),
          ]),
          if ((f['reason'] ?? '').toString().isNotEmpty) ...[
            const SizedBox(height: 6),
            Text('${f['reason']}', style: TextStyle(color: context.c.text, fontSize: 13.5)),
          ],
          if ((f['notes'] ?? '').toString().isNotEmpty) Text('${tr('Notes')}: ${f['notes']}', style: TextStyle(color: context.c.subtext, fontSize: 13)),
          if (f['status'] == 'pending')
            Row(mainAxisAlignment: MainAxisAlignment.end, children: [
              TextButton(
                onPressed: () async {
                  await Db.update('followups', {'status': 'missed', 'completed': Db.now()}, f['id'] as int);
                  Bus.bump();
                },
                child: Text(tr('Mark missed')),
              ),
              FilledButton(
                onPressed: () async {
                  final notes = await _askNotes(context);
                  if (notes == null) return;
                  await Db.update('followups', {'status': 'done', 'notes': notes, 'completed': Db.now()}, f['id'] as int);
                  Bus.bump();
                },
                child: Text(tr('Mark completed')),
              ),
            ]),
        ]),
      );
    }

    return _list([
      SectionTitle(tr('Upcoming follow-ups'), padding: const EdgeInsets.fromLTRB(2, 0, 2, 10)),
      if (pending.isEmpty)
        EmptyState(icon: Icons.event_available_outlined, title: tr('No pending follow-ups'), message: tr('Schedule follow-ups from a child assessment result.')),
      ...pending.map(card),
      SectionTitle(tr('Follow-up visit history')),
      if (history.isEmpty) Text(tr('No completed follow-ups yet.'), style: TextStyle(color: context.c.subtext)),
      ...history.map(card),
    ]);
  }

  Future<String?> _askNotes(BuildContext context) {
    final ctl = TextEditingController();
    return showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: ctx.c.card,
        title: Text(tr('Follow-up visit notes'), style: TextStyle(color: ctx.c.text)),
        content: AppField(ctl, tr('How is the patient doing?'), maxLines: 3),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: Text(tr('Cancel'))),
          FilledButton(onPressed: () => Navigator.pop(ctx, ctl.text.trim()), child: Text(tr('Save'))),
        ],
      ),
    );
  }

  // ---------------- Reports
  Widget _reportsTab(BuildContext context) {
    final rows = _filter(_reports, 'created', (r) => '${r['title']} ${r['id']}');
    return _list([
      SecondaryButton(tr('Verify a report'), icon: Icons.qr_code_2_rounded,
          onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const VerifyReportScreen()))),
      const SizedBox(height: 12),
      if (rows.isEmpty)
        EmptyState(icon: Icons.picture_as_pdf_outlined, title: tr('No reports yet'), message: tr('PDF reports you generate from assessments are kept here.')),
      ...rows.map((r) => ListRowCard(
            icon: Icons.picture_as_pdf_outlined,
            title: '${r['title']}',
            subtitle: '${r['id']} · ${fmtIso(r['created'], withTime: true)}',
            iconColor: Pal.coral,
            iconBg: context.c.warmBg,
            onTap: () => openReport(context, r['id'] as String),
          )),
    ]);
  }
}

/// Checks a report's QR text or code against this device's records.
class VerifyReportScreen extends StatefulWidget {
  const VerifyReportScreen({super.key});
  @override
  State<VerifyReportScreen> createState() => _VerifyReportScreenState();
}

class _VerifyReportScreenState extends State<VerifyReportScreen> {
  final _ctl = TextEditingController();
  String? _status;
  DbRow? _report;

  Future<void> _verify() async {
    if (_ctl.text.trim().isEmpty) return;
    final (status, report) = await ReportService.verify(_ctl.text);
    setState(() {
      _status = status;
      _report = report;
    });
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Verify a report')),
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.all(20), children: [
          NoticeBox(tr('Scan the QR code on a Triora report with any QR scanner and paste the text here, or type the Report ID and verification code printed under it.')),
          AppField(_ctl, tr('QR text or Report ID and code'), hint: 'TRIORA|TRR-XXXXXXXX|CODE', icon: Icons.qr_code_2_rounded, maxLines: 2),
          PrimaryButton(tr('Verify'), icon: Icons.verified_outlined, onPressed: _verify),
          const SizedBox(height: 16),
          if (_status == 'valid')
            TCard(
              color: c.mint,
              borderColor: Pal.seaTeal,
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(children: [
                  const Icon(Icons.verified_rounded, color: Pal.deepTeal),
                  const SizedBox(width: 8),
                  Expanded(child: Text(tr('Report is authentic'), style: TextStyle(fontWeight: FontWeight.w800, color: c.text, fontSize: 16))),
                ]),
                const SizedBox(height: 8),
                DetailRow(tr('Report ID'), '${_report!['id']}'),
                DetailRow(tr('Title'), '${_report!['title']}'),
                DetailRow(tr('Created'), fmtIso(_report!['created'], withTime: true)),
                const SizedBox(height: 8),
                SecondaryButton(tr('Open report'), icon: Icons.open_in_new_rounded, onPressed: () => openReport(context, _report!['id'] as String)),
              ]),
            )
          else if (_status == 'mismatch')
            NoticeBox(tr('A report with this ID exists, but the verification code does not match. The document may have been altered.'),
                danger: true, icon: Icons.gpp_bad_outlined)
          else if (_status == 'notfound')
            NoticeBox(tr('No report with this ID was created on this device.'), danger: true, icon: Icons.search_off_rounded),
        ]),
      ),
    );
  }
}
