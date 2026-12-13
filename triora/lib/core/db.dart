import 'backend.dart';

typedef DbRow = Map<String, Object?>;

/// Data access for the UI. Every call is answered by the Python backend,
/// which owns the SQLite database and the app's private files.
class Db {
  static String now() => DateTime.now().toIso8601String();

  static DbRow _row(Object? r) => r == null ? <String, Object?>{} : Map<String, Object?>.from(r as Map);

  static Future<int> insert(String table, DbRow row) async {
    final r = await Backend.call('/db/insert', {'table': table, 'row': row});
    return (r['id'] as num).toInt();
  }

  static Future<int> update(String table, DbRow row, Object id) async {
    final r = await Backend.call('/db/update', {'table': table, 'row': row, 'id': id});
    return (r['n'] as num).toInt();
  }

  static Future<int> delete(String table, Object id) async {
    final r = await Backend.call('/db/delete', {'table': table, 'id': id});
    return (r['n'] as num).toInt();
  }

  static Future<List<DbRow>> all(String table, {String? where, List<Object?>? args, String? orderBy, int? limit}) async {
    final r = await Backend.call('/db/query', {'table': table, 'where': where, 'args': args, 'orderBy': orderBy, 'limit': limit});
    return ((r['rows'] as List?) ?? const []).map(_row).toList();
  }

  static Future<DbRow?> byId(String table, Object id) async {
    final r = await Backend.call('/db/byId', {'table': table, 'id': id});
    return r['row'] == null ? null : _row(r['row']);
  }

  static Future<int> count(String table, {String? where, List<Object?>? args}) async {
    final r = await Backend.call('/db/count', {'table': table, 'where': where, 'args': args});
    return (r['n'] as num).toInt();
  }

  static Future<void> saveProfile(Map<String, dynamic> p) => Backend.call('/profile/save', {'profile': p});

  static Future<void> audit(String action, String details) async {
    try {
      await Backend.call('/audit', {'action': action, 'details': details});
    } catch (_) {}
  }

  /// Copies a file chosen in the UI into Triora's private storage.
  static Future<String> importFile(String path, String kind) async {
    final r = await Backend.call('/files/import', {'path': path, 'kind': kind});
    return r['path'] as String;
  }

  static Future<void> wipe() => Backend.call('/db/wipe');
}
