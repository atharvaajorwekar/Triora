import 'dart:io';

import 'package:flutter/material.dart';
import 'package:printing/printing.dart';

import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../widgets/common.dart';

Future<void> openReport(BuildContext context, String reportId) async {
  final r = await Db.byId('reports', reportId);
  if (r == null) {
    if (context.mounted) showSnack(context, tr('Report not found'), error: true);
    return;
  }
  if (!context.mounted) return;
  await Navigator.of(context).push(MaterialPageRoute(
    builder: (_) => PdfFileViewer(path: r['path'] as String, title: r['title'] as String, fileName: '${r['id']}.pdf'),
  ));
}

/// Offline PDF viewer with print / share actions.
class PdfFileViewer extends StatelessWidget {
  final String path;
  final String title;
  final String fileName;
  const PdfFileViewer({super.key, required this.path, required this.title, required this.fileName});

  @override
  Widget build(BuildContext context) {
    final file = File(path);
    return Scaffold(
      appBar: tAppBar(context, title),
      body: FutureBuilder<bool>(
        future: file.exists(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator());
          if (snap.data != true) {
            return EmptyState(icon: Icons.broken_image_outlined, title: tr('File not found'), message: tr('This file is no longer available on the device.'));
          }
          return PdfPreview(
            build: (_) => file.readAsBytes(),
            canChangeOrientation: false,
            canChangePageFormat: false,
            canDebug: false,
            allowPrinting: true,
            allowSharing: true,
            pdfFileName: fileName,
          );
        },
      ),
    );
  }
}
