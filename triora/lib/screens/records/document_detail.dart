import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/backend.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../widgets/common.dart';
import '../assess/document_analysis.dart';
import '../common/report_viewer.dart';
import 'report_summary.dart';

/// A stored medical document with preview, extracted values and explanations.
class DocumentDetailScreen extends StatefulWidget {
  final int id;
  const DocumentDetailScreen({super.key, required this.id});
  @override
  State<DocumentDetailScreen> createState() => _DocumentDetailScreenState();
}

class _DocumentDetailScreenState extends State<DocumentDetailScreen> {
  DbRow? _d;
  DocAnalysis? _a;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final d = await Db.byId('documents', widget.id);
    DocAnalysis? a;
    try {
      if (d?['extracted'] != null) a = DocAnalysis.fromJson(Map<String, dynamic>.from(jsonDecode(d!['extracted'] as String) as Map));
    } catch (_) {}
    // Documents saved before the simple explanation existed: explain them now.
    final text = '${d?['text'] ?? ''}';
    if ((a == null || a.summary == null) && text.trim().isNotEmpty) {
      try {
        a = DocAnalysis.fromJson(await Backend.call('/documents/analyse', {'text': text}));
      } catch (_) {}
    }
    if (mounted) {
      setState(() {
        _d = d;
        _a = a;
      });
    }
  }

  Future<void> _rename() async {
    final ctl = TextEditingController(text: '${_d!['title']}');
    var cat = _d!['category'] as String? ?? 'medical';
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(builder: (ctx, setD) {
        return AlertDialog(
          backgroundColor: ctx.c.card,
          title: Text(tr('Edit document'), style: TextStyle(color: ctx.c.text)),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              AppField(ctl, tr('Document name')),
              Wrap(spacing: 8, runSpacing: 8, children: [
                for (final k in documentCategories) SelectChip(categoryLabel(k), selected: cat == k, onTap: () => setD(() => cat = k)),
              ]),
            ]),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(tr('Cancel'))),
            FilledButton(onPressed: () => Navigator.pop(ctx, true), child: Text(tr('Save'))),
          ],
        );
      }),
    );
    if (ok != true) return;
    await Db.update('documents', {'title': ctl.text.trim().isEmpty ? _d!['title'] : ctl.text.trim(), 'category': cat}, widget.id);
    Bus.bump();
    _load();
  }

  Future<void> _delete() async {
    final ok = await confirmDialog(context, tr('Delete document?'), tr('The document and its extracted information will be removed from this device.'),
        okLabel: tr('Delete'), danger: true);
    if (!ok) return;
    await Backend.call('/documents/delete', {'id': widget.id});
    Bus.bump();
    if (mounted) Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final d = _d;
    final a = _a;
    final type = (d?['file_type'] as String? ?? '').toLowerCase();
    final path = d?['file_path'] as String?;
    return Scaffold(
      appBar: tAppBar(context, tr('Document'), actions: [
        if (d != null) IconButton(tooltip: tr('Edit'), icon: const Icon(Icons.edit_outlined), onPressed: _rename),
        if (d != null) IconButton(tooltip: tr('Delete'), icon: const Icon(Icons.delete_outline_rounded), onPressed: _delete),
      ]),
      body: d == null
          ? const Center(child: CircularProgressIndicator())
          : ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 28), children: [
              TCard(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('${d['title']}', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 17, color: c.text)),
                  const SizedBox(height: 8),
                  DetailRow(tr('Category'), categoryLabel(d['category'] as String? ?? 'medical')),
                  DetailRow(tr('Type'), type.toUpperCase()),
                  DetailRow(tr('Saved on'), fmtIso(d['created'], withTime: true)),
                ]),
              ),
              SectionTitle(tr('Preview')),
              if (path != null && ['jpg', 'jpeg', 'png'].contains(type))
                ClipRRect(
                  borderRadius: BorderRadius.circular(14),
                  child: Image.file(File(path), fit: BoxFit.contain,
                      errorBuilder: (_, __, ___) => EmptyState(icon: Icons.broken_image_outlined, title: tr('File not found'), message: '')),
                )
              else if (path != null && type == 'pdf')
                PrimaryButton(tr('Open document'), icon: Icons.open_in_new_rounded,
                    onPressed: () => Navigator.of(context).push(MaterialPageRoute(
                        builder: (_) => PdfFileViewer(path: path, title: '${d['title']}', fileName: '${d['title']}.pdf'))))
              else if ((d['text'] ?? '').toString().isNotEmpty)
                TCard(
                  child: ExpansionTile(
                    tilePadding: EdgeInsets.zero,
                    title: Text(tr('Show original text'), style: TextStyle(color: c.primary, fontWeight: FontWeight.w600)),
                    children: [SelectableText('${d['text']}', style: TextStyle(color: c.text, fontSize: 12.5, height: 1.4))],
                  ),
                )
              else
                Text(tr('No preview available.'), style: TextStyle(color: c.subtext)),
              if (a?.summary != null && !a!.summary!.isEmpty) ...[
                SectionTitle(tr('Your report explained')),
                ReportSummaryView(s: a!.summary!),
              ] else
                NoticeBox(tr('No structured information was extracted from this document.')),
            ]),
    );
  }
}
