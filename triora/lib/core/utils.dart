import 'app_state.dart';
import 'i18n.dart';

const _monthsEn = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const _monthsHi = ['जन', 'फ़र', 'मार्च', 'अप्रै', 'मई', 'जून', 'जुला', 'अग', 'सित', 'अक्टू', 'नव', 'दिस'];
const _monthsMr = ['जाने', 'फेब्रु', 'मार्च', 'एप्रि', 'मे', 'जून', 'जुलै', 'ऑग', 'सप्टें', 'ऑक्टो', 'नोव्हें', 'डिसें'];

String _month(int m, {bool english = false}) {
  if (english) return _monthsEn[m - 1];
  switch (AppState.I.lang) {
    case 'hi':
      return _monthsHi[m - 1];
    case 'mr':
      return _monthsMr[m - 1];
    default:
      return _monthsEn[m - 1];
  }
}

String two(int n) => n.toString().padLeft(2, '0');

DateTime? parseDt(Object? s) => s == null ? null : DateTime.tryParse(s.toString());

String fmtDate(DateTime d, {bool english = false}) => '${d.day} ${_month(d.month, english: english)} ${d.year}';

String fmtTime(DateTime d) {
  final h = d.hour % 12 == 0 ? 12 : d.hour % 12;
  return '$h:${two(d.minute)} ${d.hour < 12 ? 'AM' : 'PM'}';
}

String fmtHm(String hm) {
  final parts = hm.split(':');
  if (parts.length != 2) return hm;
  final d = DateTime(2000, 1, 1, int.tryParse(parts[0]) ?? 0, int.tryParse(parts[1]) ?? 0);
  return fmtTime(d);
}

String fmtDateTime(DateTime d, {bool english = false}) => '${fmtDate(d, english: english)}, ${fmtTime(d)}';

String fmtIso(Object? iso, {bool withTime = false, bool english = false}) {
  final d = parseDt(iso);
  if (d == null) return '-';
  return withTime ? fmtDateTime(d, english: english) : fmtDate(d, english: english);
}

String dayKey(DateTime d) => '${d.year}-${two(d.month)}-${two(d.day)}';

bool sameDay(DateTime a, DateTime b) => a.year == b.year && a.month == b.month && a.day == b.day;

int? ageYears(Object? dobIso) {
  final d = parseDt(dobIso);
  if (d == null) return null;
  final n = DateTime.now();
  var a = n.year - d.year;
  if (n.month < d.month || (n.month == d.month && n.day < d.day)) a--;
  return a;
}

int? ageMonths(Object? dobIso) {
  final d = parseDt(dobIso);
  if (d == null) return null;
  final n = DateTime.now();
  var m = (n.year - d.year) * 12 + n.month - d.month;
  if (n.day < d.day) m--;
  return m < 0 ? 0 : m;
}

String greetingKey() {
  final h = DateTime.now().hour;
  if (h < 12) return 'Good morning';
  if (h < 17) return 'Good afternoon';
  return 'Good evening';
}

String urgencyLabel(int level) {
  switch (level) {
    case 3:
      return tr('Emergency');
    case 2:
      return tr('Urgent medical attention');
    case 1:
      return tr('Routine doctor visit');
    default:
      return tr('Home care');
  }
}

String urgencyLabelEn(int level) =>
    const ['Home care', 'Routine doctor visit', 'Urgent medical attention', 'Emergency'][level.clamp(0, 3).toInt()];

String sexLabel(Object? s) {
  switch (s) {
    case 'male':
      return tr('Male');
    case 'female':
      return tr('Female');
    case 'other':
      return tr('Other');
    default:
      return '-';
  }
}
