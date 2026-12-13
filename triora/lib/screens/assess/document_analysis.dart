import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:path/path.dart' as p;

import '../../core/app_state.dart';
import '../../core/backend.dart';
import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../services/ocr.dart';
import '../records/report_summary.dart';
import '../../widgets/common.dart';

const documentCategories = ['medical', 'lab', 'prescription', 'other'];

String categoryLabel(String c) {
  switch (c) {
    case 'lab':
      return tr('Laboratory report');
    case 'prescription':
      return tr('Prescription');
    case 'other':
      return tr('Other document');
    default:
      return tr('Medical report');
  }
}

/// Lets the user choose a report (PDF, Word, text or photo), extracts its text with
/// the Python engine and opens the review screen. Used by Home and this screen.
/// Scanned PDFs, PDFs whose text cannot be decoded and photos are read with
/// on-device OCR.
Future<void> pickAndAnalyseDocument(BuildContext context) async {
  try {
    final res = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: const ['pdf', 'docx', 'txt', 'jpg', 'jpeg', 'png'],
    );
    final path = res?.files.single.path;
    if (path == null) return;
    final ext = p.extension(path).toLowerCase().replaceAll('.', '');
    String text = '';
    bool ocr = ['jpg', 'jpeg', 'png'].contains(ext);
    bool locked = false;
    if (['pdf', 'docx', 'txt'].contains(ext)) {
      final r = await Backend.call('/documents/extract', {'path': path});
      text = r['text'] as String? ?? '';
      ocr = r['needsOcr'] == true;
      locked = r['locked'] == true;
    }
    if (ocr && context.mounted) {
      text = await _readWithOcr(context, path);
    }
    if (!context.mounted) return;
    await Navigator.of(context).push(MaterialPageRoute(
      builder: (_) => ExtractionReviewScreen(
          text: text, sourcePath: path, fileName: p.basename(path), fileType: ext, ocr: ocr, locked: locked),
    ));
  } catch (e) {
    if (context.mounted) showSnack(context, '${tr('Could not read this file')}: $e', error: true);
  }
}

/// Runs OCR while showing a small progress dialog.
Future<String> _readWithOcr(BuildContext context, String path) async {
  final page = ValueNotifier<int>(0);
  showDialog<void>(
    context: context,
    barrierDismissible: false,
    builder: (ctx) => PopScope(
      canPop: false,
      child: AlertDialog(
        content: Row(children: [
          const CircularProgressIndicator(),
          const SizedBox(width: 18),
          Expanded(
            child: ValueListenableBuilder<int>(
              valueListenable: page,
              builder: (_, n, __) => Text(n <= 1 ? tr('Reading the document...') : '${tr('Reading page')} $n...'),
            ),
          ),
        ]),
      ),
    ),
  );
  try {
    return await Ocr.readFile(path, onPage: (n) => page.value = n);
  } catch (_) {
    return '';
  } finally {
    if (context.mounted) Navigator.of(context, rootNavigator: true).pop();
  }
}

/// Upload a PDF / Word file or paste notes, then review what was extracted.
class DocumentAnalysisScreen extends StatefulWidget {
  const DocumentAnalysisScreen({super.key});
  @override
  State<DocumentAnalysisScreen> createState() => _DocumentAnalysisScreenState();
}

class _DocumentAnalysisScreenState extends State<DocumentAnalysisScreen> {
  final _notes = TextEditingController();
  bool _busy = false;

  Future<void> _pick() async {
    setState(() => _busy = true);
    await pickAndAnalyseDocument(context);
    if (mounted) setState(() => _busy = false);
  }

  void _analyseNotes() {
    final txt = _notes.text.trim();
    if (txt.isEmpty) {
      showSnack(context, tr('Please type or paste some clinical notes first'), error: true);
      return;
    }
    Navigator.of(context).push(MaterialPageRoute(
      builder: (_) => ExtractionReviewScreen(text: txt, fileName: tr('Clinical notes'), fileType: 'txt'),
    ));
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Analyse a medical document')),
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 28), children: [
          NoticeBox(tr('Everything is processed on this device. Extracted information is shown for your review and is never treated as verified medical fact.'),
              icon: Icons.lock_outline_rounded),
          TCard(
            onTap: _busy ? null : _pick,
            child: Column(children: [
              const SizedBox(height: 6),
              IconBadge(Icons.upload_file_rounded, size: 60, bg: c.cardAlt),
              const SizedBox(height: 12),
              Text(tr('Upload a document'), style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16, color: c.text)),
              const SizedBox(height: 4),
              Text(tr('PDF, Word (.docx), text files or photos. Scanned reports and photos are read on this phone.'),
                  textAlign: TextAlign.center, style: TextStyle(color: c.subtext, fontSize: 13)),
              const SizedBox(height: 12),
              if (_busy) const CircularProgressIndicator() else PrimaryButton(tr('Choose file'), icon: Icons.folder_open_outlined, onPressed: _pick),
            ]),
          ),
          SectionTitle(tr('Or paste clinical notes')),
          AppField(_notes, tr('Clinical notes or report text'),
              hint: tr('e.g. Fever for 3 days, cough present, no vomiting. Temp 38.6 C. Hb 10.2 g/dL 12-15'), maxLines: 8),
          PrimaryButton(tr('Extract information'), icon: Icons.auto_awesome_outlined, onPressed: _analyseNotes),
        ]),
      ),
    );
  }
}

/// Shows the uploaded report explained in simple words. The only action is saving it.
class ExtractionReviewScreen extends StatefulWidget {
  final String text;
  final String? sourcePath;
  final String fileName;
  final String fileType;
  final bool ocr;
  final bool locked;
  const ExtractionReviewScreen(
      {super.key, required this.text, this.sourcePath, required this.fileName, required this.fileType, this.ocr = false, this.locked = false});
  @override
  State<ExtractionReviewScreen> createState() => _ExtractionReviewScreenState();
}

class _ExtractionReviewScreenState extends State<ExtractionReviewScreen> {
  DocAnalysis? _a;
  String? _error;
  bool _saved = false;

  @override
  void initState() {
    super.initState();
    _analyse();
  }

  Future<void> _analyse() async {
    try {
      final r = await Backend.call('/documents/analyse', {'text': widget.text});
      final a = DocAnalysis.fromJson(r);
      if (mounted) setState(() => _a = a);
    } catch (e) {
      if (mounted) setState(() => _error = '$e');
    }
  }

  bool get _isImage => ['jpg', 'jpeg', 'png'].contains(widget.fileType);

  Future<void> _saveToRecords() async {
    final title = TextEditingController(text: p.basenameWithoutExtension(widget.fileName));
    final a = _a!;
    var cat = a.labs.isNotEmpty ? 'lab' : 'medical';
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(builder: (ctx, setD) {
        final c = ctx.c;
        return AlertDialog(
          backgroundColor: c.card,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
          title: Text(tr('Save this report'), style: TextStyle(color: c.text, fontWeight: FontWeight.w700)),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
              AppField(title, tr('Document name'), icon: Icons.description_outlined),
              FieldLabel(tr('Category')),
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
    try {
      await Backend.call('/documents/save', {
        'title': title.text.trim().isEmpty ? widget.fileName : title.text.trim(),
        'category': cat,
        'path': widget.sourcePath,
        'fileType': widget.fileType,
        'text': widget.text,
      });
    } catch (e) {
      if (mounted) showSnack(context, '$e', error: true);
      return;
    }
    Bus.bump();
    if (!mounted) return;
    setState(() => _saved = true);
    showSnack(context, tr('Saved to Records'));
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final a = _a;
    if (a == null) {
      return Scaffold(
        appBar: tAppBar(context, tr('Your report explained')),
        body: Center(
          child: _error == null
              ? const CircularProgressIndicator()
              : Padding(padding: const EdgeInsets.all(20), child: NoticeBox(_error!, danger: true)),
        ),
      );
    }
    final summary = a.summary;
    return Scaffold(
      appBar: tAppBar(context, tr('Your report explained')),
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 28), children: [
          TCard(
            child: Row(children: [
              IconBadge(_isImage ? Icons.image_outlined : Icons.description_outlined),
              const SizedBox(width: 12),
              Expanded(child: Text(widget.fileName, style: TextStyle(fontWeight: FontWeight.w700, color: c.text))),
            ]),
          ),
          if (widget.text.trim().isEmpty)
            NoticeBox(
                widget.locked
                    ? tr('This PDF is protected with a password, so it cannot be read. Save an unlocked copy and upload that instead.')
                    : tr('No readable text was found in this file. Try a clearer scan or photo, taken straight on in good light.'),
                icon: Icons.info_outline_rounded)
          else ...[
            if (widget.ocr)
              NoticeBox(tr('This report was read from a picture of the page. Please check the numbers against your paper report.'),
                  icon: Icons.document_scanner_outlined),
            if (summary != null) ReportSummaryView(s: summary),
          ],
          const SizedBox(height: 14),
          if (_saved)
            NoticeBox(tr('Saved to Records'), icon: Icons.check_circle_outline_rounded)
          else
            PrimaryButton(tr('Save this report'), icon: Icons.save_alt_rounded, onPressed: _saveToRecords),
        ]),
      ),
    );
  }
}
