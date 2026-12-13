import 'package:flutter/material.dart';

import 'backend.dart';
import 'db.dart';
import 'i18n.dart';
import 'models.dart';

/// Settings kept by the Python backend; cached here so the UI can read them instantly.
class Store {
  final Map<String, dynamic> _m = {};

  void load(Map<String, dynamic> values) {
    _m
      ..clear()
      ..addAll(values);
  }

  String? getString(String k) => _m[k] is String ? _m[k] as String : null;
  bool? getBool(String k) => _m[k] is bool ? _m[k] as bool : null;
  int? getInt(String k) => _m[k] is num ? (_m[k] as num).toInt() : null;
  double? getDouble(String k) => _m[k] is num ? (_m[k] as num).toDouble() : null;

  Future<void> _set(String k, Object? v) async {
    if (v == null) {
      _m.remove(k);
    } else {
      _m[k] = v;
    }
    try {
      await Backend.call('/settings/set', {'k': k, 'v': v});
    } catch (_) {}
  }

  Future<void> setString(String k, String v) => _set(k, v);
  Future<void> setBool(String k, bool v) => _set(k, v);
  Future<void> setInt(String k, int v) => _set(k, v);
  Future<void> setDouble(String k, double v) => _set(k, v);
  Future<void> remove(String k) => _set(k, null);
}

/// Global UI state: settings, session and the user's profile.
class AppState extends ChangeNotifier {
  AppState._();
  static final AppState I = AppState._();

  final Store prefs = Store();

  bool ready = false;
  String? bootError;
  bool _booting = false;

  String lang = 'en';
  ThemeMode themeMode = ThemeMode.light;
  double textScale = 1.0;
  bool lockOnOpen = false;
  int autoLockMinutes = 2;
  bool medReminders = true;
  bool apptReminders = true;
  int apptLeadMinutes = 60;

  bool splashDone = false;
  bool unlocked = false;
  int tab = 0;

  Map<String, dynamic> profile = {};
  Map<String, dynamic> _auth = {};

  /// Starts the Python engine and loads everything the UI needs.
  Future<void> boot() async {
    if (ready || _booting) return;
    _booting = true;
    bootError = null;
    notifyListeners();
    try {
      await Backend.start();
      final b = await Backend.call('/bootstrap');
      prefs.load(Map<String, dynamic>.from((b['settings'] as Map?) ?? {}));
      profile = Map<String, dynamic>.from((b['profile'] as Map?) ?? {});
      _auth = Map<String, dynamic>.from((b['auth'] as Map?) ?? {});
      loadStrings(Map<String, dynamic>.from((b['strings'] as Map?) ?? {}));
      Content.I.load(Map<String, dynamic>.from((b['content'] as Map?) ?? {}));
      _readSettings();
      ready = true;
    } catch (e) {
      bootError = e.toString();
    } finally {
      _booting = false;
      notifyListeners();
    }
  }

  void _readSettings() {
    lang = prefs.getString('lang') ?? 'en';
    final tm = prefs.getString('theme') ?? 'light';
    themeMode = tm == 'dark' ? ThemeMode.dark : (tm == 'system' ? ThemeMode.system : ThemeMode.light);
    textScale = prefs.getDouble('textScale') ?? 1.0;
    lockOnOpen = prefs.getBool('lockOnOpen') ?? false;
    autoLockMinutes = prefs.getInt('autoLockMinutes') ?? 2;
    medReminders = prefs.getBool('medReminders') ?? true;
    apptReminders = prefs.getBool('apptReminders') ?? true;
    apptLeadMinutes = prefs.getInt('apptLead') ?? 60;
  }

  // ---------- Profile ----------
  String get firstName {
    final n = (profile['name'] ?? '').toString().trim();
    if (n.isEmpty) return '';
    return n.split(RegExp(r'\s+')).first;
  }

  Future<void> saveProfile(Map<String, dynamic> p) async {
    profile = p;
    await Db.saveProfile(p);
    notifyListeners();
  }

  // ---------- Settings ----------
  Future<void> setLang(String v) async {
    lang = v;
    notifyListeners();
    await prefs.setString('lang', v);
  }

  Future<void> setTheme(ThemeMode m) async {
    themeMode = m;
    notifyListeners();
    await prefs.setString('theme', m == ThemeMode.dark ? 'dark' : (m == ThemeMode.system ? 'system' : 'light'));
  }

  Future<void> setTextScale(double v) async {
    textScale = v;
    notifyListeners();
    await prefs.setDouble('textScale', v);
  }

  Future<void> setLockOnOpen(bool v) async {
    lockOnOpen = v;
    notifyListeners();
    await prefs.setBool('lockOnOpen', v);
  }

  Future<void> setAutoLock(int m) async {
    autoLockMinutes = m;
    notifyListeners();
    await prefs.setInt('autoLockMinutes', m);
  }

  Future<void> setReminderPrefs({bool? med, bool? appt, int? lead}) async {
    if (med != null) {
      medReminders = med;
      await prefs.setBool('medReminders', med);
    }
    if (appt != null) {
      apptReminders = appt;
      await prefs.setBool('apptReminders', appt);
    }
    if (lead != null) {
      apptLeadMinutes = lead;
      await prefs.setInt('apptLead', lead);
    }
    notifyListeners();
  }

  // ---------- Accounts & authentication (PIN hashing and checks happen in Python) ----------
  // Several people can each have their own account on one device. The Python
  // backend only ever returns the signed-in user's records.
  bool get hasUsers => _auth['hasUsers'] == true;
  bool get hasPin => hasUsers;
  bool get sessionActive => _auth['session'] == true;
  bool get needsAuth => !sessionActive || (lockOnOpen && !unlocked);
  int get failedAttempts => (_auth['failed'] as num?)?.toInt() ?? 0;
  int? get userId => (_auth['userId'] as num?)?.toInt();
  int? get lastUserId => (_auth['lastUserId'] as num?)?.toInt();

  /// Accounts on this device: [{id, name}].
  List<Map<String, dynamic>> get users =>
      ((_auth['users'] as List?) ?? const []).map((e) => Map<String, dynamic>.from(e as Map)).toList();

  int get lockoutRemaining {
    final until = (_auth['lockoutUntil'] as num?)?.toInt() ?? 0;
    final diff = until - DateTime.now().millisecondsSinceEpoch;
    return diff > 0 ? (diff / 1000).ceil() : 0;
  }

  void _setAuth(Map<String, dynamic> r) {
    for (final k in ['hasUsers', 'users', 'session', 'userId', 'lastUserId', 'failed', 'lockoutUntil']) {
      if (r.containsKey(k)) _auth[k] = r[k];
    }
  }

  /// Reloads the signed-in user's profile and settings from Python.
  Future<void> _reloadSession() async {
    final r = await Backend.call('/session');
    prefs.load(Map<String, dynamic>.from((r['settings'] as Map?) ?? {}));
    profile = Map<String, dynamic>.from((r['profile'] as Map?) ?? {});
    _auth = Map<String, dynamic>.from((r['auth'] as Map?) ?? {});
    _readSettings();
    Bus.bump();
  }

  /// Creates a new account (name + PIN), signs it in and returns a one-time recovery code.
  Future<String> createAccount(String name, String pin, {bool notify = true}) async {
    final r = await Backend.call('/auth/create', {'name': name, 'pin': pin});
    _setAuth(r);
    await _reloadSession();
    unlocked = true;
    if (notify) notifyListeners();
    return r['recovery'] as String;
  }

  Future<String> regenerateRecoveryCode() async {
    final r = await Backend.call('/auth/recovery/new');
    return r['recovery'] as String;
  }

  /// Checks the signed-in user's PIN.
  Future<bool> checkPin(String pin) async {
    final r = await Backend.call('/auth/check', {'pin': pin});
    return r['ok'] == true;
  }

  Future<bool> checkRecovery(int userId, String code) async {
    final r = await Backend.call('/auth/checkRecovery', {'userId': userId, 'code': code});
    return r['ok'] == true;
  }

  /// Returns true when the PIN is correct for that account.
  Future<bool> login(int userId, String pin) async {
    final r = await Backend.call('/auth/login', {'userId': userId, 'pin': pin});
    _setAuth(r);
    if (r['ok'] == true) {
      await _reloadSession();
      unlocked = true;
      notifyListeners();
      return true;
    }
    return false;
  }

  Future<void> changePin(String newPin) async {
    _setAuth(await Backend.call('/auth/change', {'pin': newPin}));
  }

  /// Reset PIN after a valid recovery code. Returns a NEW recovery code.
  Future<String> resetPinWithRecovery(int userId, String code, String newPin) async {
    final r = await Backend.call('/auth/reset', {'userId': userId, 'code': code, 'pin': newPin});
    if (r['ok'] != true) throw BackendError('Recovery code is not correct');
    _setAuth(r);
    await _reloadSession();
    unlocked = true;
    notifyListeners();
    return r['recovery'] as String;
  }

  Future<void> logout() async {
    _setAuth(await Backend.call('/auth/logout'));
    profile = {};
    unlocked = false;
    tab = 0;
    notifyListeners();
  }

  void refresh() => notifyListeners();

  void lock() {
    unlocked = false;
    notifyListeners();
  }

  /// Deletes the signed-in user's account and all their records. Other accounts are kept.
  Future<void> wipeEverything() async {
    _setAuth(await Backend.call('/account/delete'));
    await _reloadSession();
    profile = {};
    unlocked = false;
    tab = 0;
    notifyListeners();
  }
}

/// Lets tab screens refresh when data changes elsewhere.
class Bus {
  static final ValueNotifier<int> rev = ValueNotifier<int>(0);
  static void bump() => rev.value++;
}
