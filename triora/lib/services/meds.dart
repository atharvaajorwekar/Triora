import '../core/app_state.dart';
import '../core/backend.dart';
import '../core/db.dart';

class DoseItem {
  final DbRow med;
  final String time; // HH:mm
  final String status; // pending | taken | missed
  final DateTime at;
  final bool overdue;
  DoseItem(this.med, this.time, this.status, this.at, this.overdue);
}

/// Medicine schedule helpers - the schedule itself is computed in Python.
class MedService {
  static List<String> timesOf(DbRow m) =>
      (m['times'] as String? ?? '').split(',').map((e) => e.trim()).where((e) => e.contains(':')).toList()..sort();

  static Future<List<DoseItem>> dosesFor(DateTime day) async {
    final r = await Backend.call('/meds/doses', {'day': day.toIso8601String()});
    return ((r['doses'] as List?) ?? const []).map((raw) {
      final d = Map<String, dynamic>.from(raw as Map);
      return DoseItem(Map<String, Object?>.from(d['med'] as Map), '${d['time']}', '${d['status']}',
          DateTime.tryParse('${d['at']}') ?? day, d['overdue'] == true);
    }).toList();
  }

  static Future<void> logDose(int medId, String time, String status, {DateTime? day}) async {
    await Backend.call('/meds/log', {'medId': medId, 'time': time, 'status': status, 'day': day?.toIso8601String()});
    Bus.bump();
  }

  static Future<Map<String, int>> adherence(int days) async {
    final r = await Backend.call('/meds/adherence', {'days': days});
    return {'taken': (r['taken'] as num).toInt(), 'missed': (r['missed'] as num).toInt()};
  }
}
