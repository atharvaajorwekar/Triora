import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:http/http.dart' as http;
import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';
import 'package:serious_python/serious_python.dart';

/// Starts the embedded Python backend (app/src/main.py) and talks to it.
/// All application logic, storage and clinical rules live in Python;
/// Flutter only draws the interface.
class Backend {
  static const int port = 52817;
  static String _token = '';
  static bool _started = false;
  static final http.Client _client = http.Client();

  static Uri _uri(String path) => Uri.parse('http://127.0.0.1:$port$path');

  static Future<String> _loadToken(Directory dir) async {
    final f = File(p.join(dir.path, '.triora_token'));
    if (await f.exists()) {
      final t = (await f.readAsString()).trim();
      if (t.isNotEmpty) return t;
    }
    final r = Random.secure();
    final t = List.generate(32, (_) => r.nextInt(16).toRadixString(16)).join();
    await f.writeAsString(t, flush: true);
    return t;
  }

  static String _dataPath = '';
  static Object? _runError;

  /// Starts Python (once per app process) and waits until it answers.
  static Future<void> start() async {
    final support = await getApplicationSupportDirectory();
    _token = await _loadToken(support);
    final dataDir = Directory(p.join(support.path, 'triora_data'));
    if (!await dataDir.exists()) await dataDir.create(recursive: true);
    _dataPath = dataDir.path;
    if (!_started) {
      _started = true;
      _runError = null;
      // Unpacks the bundled Python app on first launch and starts main.py in a
      // background thread. Errors are captured and shown on the error screen.
      SeriousPython.run(
        environmentVariables: {
          'TRIORA_PORT': '$port',
          'TRIORA_TOKEN': _token,
          'TRIORA_DATA_DIR': dataDir.path,
        },
        sync: false,
      ).then<void>((_) {}, onError: (Object e) {
        _runError = e;
        _started = false;
      });
    }
    final deadline = DateTime.now().add(const Duration(seconds: 90));
    while (_runError == null && DateTime.now().isBefore(deadline)) {
      try {
        final r = await _client.get(_uri('/ping')).timeout(const Duration(seconds: 2));
        if (r.statusCode == 200) return;
      } catch (_) {}
      await Future.delayed(const Duration(milliseconds: 300));
    }
    throw Exception(await diagnostics());
  }

  /// Explains why the engine did not answer (shown on the error screen).
  static Future<String> diagnostics() async {
    final b = StringBuffer('The Triora engine did not start.');
    if (_runError != null) b.write('\nPython launcher error: $_runError');
    try {
      final f = File(p.join(_dataPath, 'engine.log'));
      if (await f.exists()) {
        final lines = (await f.readAsString()).trim().split('\n');
        b.write('\n\nEngine log:\n${lines.skip(lines.length > 25 ? lines.length - 25 : 0).join('\n')}');
      } else {
        b.write('\n\nEngine log: not created - Python did not run main.py.');
      }
    } catch (e) {
      b.write('\n\nEngine log unavailable: $e');
    }
    return b.toString();
  }

  /// Calls a Python action and returns its JSON result.
  static Future<Map<String, dynamic>> call(String path, [Map<String, dynamic>? body]) async {
    final r = await _client
        .post(
          _uri(path),
          headers: {'Content-Type': 'application/json', 'X-Triora-Token': _token},
          body: jsonEncode(body ?? const {}),
        )
        .timeout(const Duration(seconds: 60));
    final decoded = jsonDecode(utf8.decode(r.bodyBytes));
    final map = decoded is Map ? Map<String, dynamic>.from(decoded) : <String, dynamic>{};
    if (r.statusCode != 200) throw BackendError(map['error']?.toString() ?? 'Error ${r.statusCode}');
    return map;
  }
}

class BackendError implements Exception {
  final String message;
  BackendError(this.message);
  @override
  String toString() => message;
}
