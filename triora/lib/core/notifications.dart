import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:timezone/data/latest.dart' as tzdata;
import 'package:timezone/timezone.dart' as tz;

import 'backend.dart';

/// Shows the local (offline) reminders that the Python backend plans.
class Notif {
  static final FlutterLocalNotificationsPlugin _p = FlutterLocalNotificationsPlugin();
  static bool _ready = false;

  static const _medDetails = NotificationDetails(
    android: AndroidNotificationDetails(
      'triora_medicines',
      'Medicine reminders',
      channelDescription: 'Reminders to take your medicines',
      importance: Importance.high,
      priority: Priority.high,
    ),
  );

  static const _apptDetails = NotificationDetails(
    android: AndroidNotificationDetails(
      'triora_appointments',
      'Appointment reminders',
      channelDescription: 'Reminders for doctor appointments',
      importance: Importance.high,
      priority: Priority.high,
    ),
  );

  static Future<void> init() async {
    try {
      tzdata.initializeTimeZones();
      await _p.initialize(
        const InitializationSettings(android: AndroidInitializationSettings('@drawable/ic_stat_triora')),
      );
      _ready = true;
    } catch (_) {
      _ready = false;
    }
  }

  static Future<void> requestPermission() async {
    if (!_ready) return;
    try {
      await _p
          .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()
          ?.requestNotificationsPermission();
    } catch (_) {}
  }

  static Future<void> _schedule(int id, String title, String body, DateTime when, NotificationDetails details,
      {bool daily = false}) async {
    final at = tz.TZDateTime.from(when, tz.UTC);
    Future<void> go(AndroidScheduleMode mode) => _p.zonedSchedule(
          id,
          title,
          body,
          at,
          details,
          androidScheduleMode: mode,
          uiLocalNotificationDateInterpretation: UILocalNotificationDateInterpretation.absoluteTime,
          matchDateTimeComponents: daily ? DateTimeComponents.time : null,
        );
    try {
      await go(AndroidScheduleMode.exactAllowWhileIdle);
    } catch (_) {
      try {
        await go(AndroidScheduleMode.inexactAllowWhileIdle);
      } catch (_) {}
    }
  }

  /// Asks Python which reminders are due and schedules them on the phone.
  static Future<void> rescheduleAll() async {
    if (!_ready) return;
    try {
      final plan = await Backend.call('/reminders/plan');
      await _p.cancelAll();
      for (final raw in (plan['items'] as List? ?? const [])) {
        final r = Map<String, dynamic>.from(raw as Map);
        final when = DateTime.tryParse('${r['at']}');
        if (when == null) continue;
        await _schedule(
          (r['id'] as num).toInt(),
          '${r['title']}',
          '${r['body']}',
          when,
          r['channel'] == 'appt' ? _apptDetails : _medDetails,
          daily: r['daily'] == true,
        );
      }
    } catch (_) {}
  }

  static Future<void> cancelAll() async {
    if (!_ready) return;
    try {
      await _p.cancelAll();
    } catch (_) {}
  }
}
