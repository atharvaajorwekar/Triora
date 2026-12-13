import 'app_state.dart';

/// A piece of text in English, Hindi and Marathi (all text comes from Python).
class Tx {
  final String en;
  final String hi;
  final String mr;
  const Tx(this.en, this.hi, this.mr);

  static const empty = Tx('', '', '');

  factory Tx.fromJson(Object? j) {
    if (j is List && j.isNotEmpty) {
      final en = '${j[0]}';
      return Tx(en, j.length > 1 ? '${j[1]}' : en, j.length > 2 ? '${j[2]}' : en);
    }
    if (j is String) return Tx(j, j, j);
    return empty;
  }

  String get v {
    switch (AppState.I.lang) {
      case 'hi':
        return hi;
      case 'mr':
        return mr;
      default:
        return en;
    }
  }

  @override
  String toString() => v;
}

List<Tx> txList(Object? j) => ((j as List?) ?? const []).map(Tx.fromJson).toList();

/// Interface translations, served by the Python backend: English -> [Hindi, Marathi].
final Map<String, List<String>> _strings = {};

void loadStrings(Map<String, dynamic> m) {
  _strings.clear();
  m.forEach((k, v) {
    if (v is List && v.length >= 2) _strings[k] = ['${v[0]}', '${v[1]}'];
  });
}

/// Translates an interface string. The English text is the key.
String tr(String en) {
  final lang = AppState.I.lang;
  if (lang == 'en') return en;
  final row = _strings[en];
  if (row == null) return en;
  return lang == 'hi' ? row[0] : row[1];
}

const languages = <String, String>{'en': 'English', 'hi': 'हिंदी', 'mr': 'मराठी'};
