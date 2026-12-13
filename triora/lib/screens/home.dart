import 'package:flutter/material.dart';

import '../core/app_state.dart';
import '../core/db.dart';
import '../core/i18n.dart';
import '../core/theme.dart';
import '../core/utils.dart';
import '../widgets/common.dart';
import 'assess/document_analysis.dart';
import 'common/report_viewer.dart';
import 'records/assessment_detail.dart';
import 'records/document_detail.dart';

/// Home: welcome, upload & analyse reports, and recent activity - nothing else.
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  List<_Activity> _activity = [];
  bool _loading = true;
  bool _uploading = false;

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

  /// Latest genuine activity of the signed-in user (filtered by the Python backend).
  Future<void> _load() async {
    final act = <_Activity>[];
    try {
      for (final a in await Db.all('assessments', orderBy: 'created DESC', limit: 4)) {
        act.add(_Activity(Icons.monitor_heart_outlined, '${a['title']}', tr('Assessment'), parseDt(a['created']) ?? DateTime.now(),
            urgency: a['urgency'] as int?, assessmentId: a['id'] as int?));
      }
      for (final d in await Db.all('documents', orderBy: 'created DESC', limit: 4)) {
        act.add(_Activity(Icons.description_outlined, '${d['title']}', tr('Document saved'), parseDt(d['created']) ?? DateTime.now(),
            documentId: d['id'] as int?));
      }
      for (final r in await Db.all('reports', orderBy: 'created DESC', limit: 4)) {
        act.add(_Activity(Icons.picture_as_pdf_outlined, '${r['title']}', tr('Report generated'), parseDt(r['created']) ?? DateTime.now(),
            reportId: r['id'] as String?));
      }
    } catch (_) {}
    act.sort((a, b) => b.at.compareTo(a.at));
    if (!mounted) return;
    setState(() {
      _activity = act.take(4).toList();
      _loading = false;
    });
  }

  Future<void> _upload() async {
    setState(() => _uploading = true);
    await pickAndAnalyseDocument(context);
    if (mounted) setState(() => _uploading = false);
  }

  void _open(_Activity a) {
    if (a.assessmentId != null) {
      Navigator.of(context).push(MaterialPageRoute(builder: (_) => AssessmentDetailScreen(id: a.assessmentId!)));
    } else if (a.documentId != null) {
      Navigator.of(context).push(MaterialPageRoute(builder: (_) => DocumentDetailScreen(id: a.documentId!)));
    } else if (a.reportId != null) {
      openReport(context, a.reportId!);
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final name = AppState.I.firstName;
    return Scaffold(
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: _load,
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 24, 20, 32),
            children: [
              // A. Welcome message
              Row(children: [
                const TrioraLogo(size: 48),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(name.isEmpty ? tr('Welcome') : '${tr('Welcome')}, $name',
                        style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: c.text)),
                    const SizedBox(height: 2),
                    Text(tr('Your Personal Health Companion.'), style: TextStyle(fontSize: 14.5, color: c.subtext)),
                  ]),
                ),
              ]),
              const SizedBox(height: 28),

              // B. Upload & analyse reports
              Container(
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(22),
                  gradient: const LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [Pal.deepTeal, Color(0xFF035A63)],
                  ),
                ),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Container(
                    width: 52,
                    height: 52,
                    decoration: BoxDecoration(color: Colors.white.withOpacity(0.16), borderRadius: BorderRadius.circular(16)),
                    child: const Icon(Icons.upload_file_rounded, color: Colors.white, size: 28),
                  ),
                  const SizedBox(height: 16),
                  Text(tr('Upload & Analyse Your Medical Reports'),
                      style: const TextStyle(color: Colors.white, fontSize: 19, fontWeight: FontWeight.w800, height: 1.25)),
                  const SizedBox(height: 8),
                  Text(tr('Upload your medical reports and documents to get simplified, easy-to-understand health insights.'),
                      style: TextStyle(color: Colors.white.withOpacity(0.88), fontSize: 14, height: 1.4)),
                  const SizedBox(height: 6),
                  Text(tr('PDF, Word (.docx), text or photo'),
                      style: TextStyle(color: Pal.softMint.withOpacity(0.95), fontSize: 12.5)),
                  const SizedBox(height: 18),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton.icon(
                      style: FilledButton.styleFrom(
                        backgroundColor: Colors.white,
                        foregroundColor: Pal.deepTeal,
                        minimumSize: const Size(0, 52),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                        textStyle: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15),
                      ),
                      onPressed: _uploading ? null : _upload,
                      icon: _uploading
                          ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                          : const Icon(Icons.file_upload_outlined),
                      label: Text(_uploading ? tr('Reading document...') : tr('Upload report')),
                    ),
                  ),
                  const SizedBox(height: 4),
                  Center(
                    child: TextButton(
                      style: TextButton.styleFrom(foregroundColor: Colors.white),
                      onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const DocumentAnalysisScreen())),
                      child: Text(tr('Paste clinical notes instead')),
                    ),
                  ),
                ]),
              ),
              const SizedBox(height: 28),

              // C. Recent activity
              Text(tr('Recent Activity'), style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: c.text)),
              const SizedBox(height: 12),
              if (_loading)
                const Padding(padding: EdgeInsets.all(24), child: Center(child: CircularProgressIndicator()))
              else if (_activity.isEmpty)
                TCard(
                  child: EmptyState(
                    icon: Icons.history_rounded,
                    title: tr('No recent activity'),
                    message: tr('Reports you analyse and assessments you complete will appear here.'),
                  ),
                )
              else
                TCard(
                  padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
                  child: Column(children: [
                    for (var i = 0; i < _activity.length; i++) ...[
                      if (i > 0) Divider(height: 1, color: c.border),
                      _activityRow(context, _activity[i]),
                    ],
                  ]),
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _activityRow(BuildContext context, _Activity a) {
    final c = context.c;
    return InkWell(
      onTap: () => _open(a),
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 12),
        child: Row(children: [
          IconBadge(a.icon, size: 38),
          const SizedBox(width: 12),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(a.title, maxLines: 1, overflow: TextOverflow.ellipsis, style: TextStyle(fontWeight: FontWeight.w600, color: c.text)),
              const SizedBox(height: 2),
              Text('${a.kind} · ${fmtDate(a.at)}', style: TextStyle(color: c.subtext, fontSize: 12.5)),
            ]),
          ),
          if (a.urgency != null) UrgencyChip(a.urgency!) else Icon(Icons.chevron_right_rounded, color: c.subtext),
        ]),
      ),
    );
  }
}

class _Activity {
  final IconData icon;
  final String title;
  final String kind;
  final DateTime at;
  final int? urgency;
  final int? assessmentId;
  final int? documentId;
  final String? reportId;
  _Activity(this.icon, this.title, this.kind, this.at, {this.urgency, this.assessmentId, this.documentId, this.reportId});
}
