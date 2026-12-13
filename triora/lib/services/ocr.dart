import 'dart:io';
import 'dart:typed_data';

import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';
import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';
import 'package:printing/printing.dart';

import '../core/backend.dart';

/// On-device text recognition (OCR) for scanned PDFs and photos of reports.
///
/// The phone only reads the words and their positions on the page (Google ML Kit,
/// Latin model bundled inside the app, works offline). Putting the words back into
/// reading order is done by the Python engine (/documents/ocrText).
class Ocr {
  static const maxPages = 15;

  /// Returns the recognised text of a PDF or image file ('' if nothing was found).
  static Future<String> readFile(String path, {void Function(int page)? onPage}) async {
    final ext = p.extension(path).toLowerCase();
    final recognizer = TextRecognizer(script: TextRecognitionScript.latin);
    final lines = <Map<String, dynamic>>[];
    try {
      if (ext == '.pdf') {
        final Uint8List bytes = await File(path).readAsBytes();
        final tmp = await getTemporaryDirectory();
        var page = 0;
        await for (final raster in Printing.raster(bytes, dpi: 220)) {
          page++;
          onPage?.call(page);
          final png = await raster.toPng();
          final file = File(p.join(tmp.path, 'triora_ocr_page_$page.png'));
          await file.writeAsBytes(png, flush: true);
          try {
            await _read(recognizer, InputImage.fromFilePath(file.path), page, lines);
          } finally {
            if (await file.exists()) await file.delete();
          }
          if (page >= maxPages) break;
        }
      } else {
        onPage?.call(1);
        await _read(recognizer, InputImage.fromFilePath(path), 1, lines);
      }
    } finally {
      await recognizer.close();
    }
    if (lines.isEmpty) return '';
    final r = await Backend.call('/documents/ocrText', {'lines': lines});
    return r['text'] as String? ?? '';
  }

  static Future<void> _read(TextRecognizer recognizer, InputImage image, int page, List<Map<String, dynamic>> out) async {
    final result = await recognizer.processImage(image);
    for (final block in result.blocks) {
      for (final line in block.lines) {
        final b = line.boundingBox;
        out.add({'page': page, 'text': line.text, 'left': b.left, 'top': b.top, 'right': b.right, 'bottom': b.bottom});
      }
    }
  }
}
