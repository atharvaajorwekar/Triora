import 'package:flutter/material.dart';

import 'i18n.dart';

// Light-weight view models built from the Python backend's JSON.
// No clinical rules live here - only the data the screens display.

const int lvHome = 0;
const int lvRoutine = 1;
const int lvUrgent = 2;
const int lvEmergency = 3;

const Map<String, IconData> moduleIcons = {
  'thermostat_outlined': Icons.thermostat_outlined,
  'psychology_outlined': Icons.psychology_outlined,
  'air_outlined': Icons.air_outlined,
  'record_voice_over_outlined': Icons.record_voice_over_outlined,
  'water_drop_outlined': Icons.water_drop_outlined,
  'sick_outlined': Icons.sick_outlined,
  'accessibility_new_outlined': Icons.accessibility_new_outlined,
  'hourglass_bottom_outlined': Icons.hourglass_bottom_outlined,
  'local_fire_department_outlined': Icons.local_fire_department_outlined,
  'back_hand_outlined': Icons.back_hand_outlined,
  'airline_seat_recline_normal_outlined': Icons.airline_seat_recline_normal_outlined,
  'directions_walk_outlined': Icons.directions_walk_outlined,
  'blur_on_outlined': Icons.blur_on_outlined,
  'battery_2_bar_outlined': Icons.battery_2_bar_outlined,
  'local_drink_outlined': Icons.local_drink_outlined,
};

Map<String, dynamic> _m(Object? j) => j is Map ? Map<String, dynamic>.from(j) : <String, dynamic>{};
List<Map<String, dynamic>> _ml(Object? j) => ((j as List?) ?? const []).map(_m).toList();

class Opt {
  final Tx label;
  final int level;
  final bool isNone;
  Opt(this.label, this.level, this.isNone);
  factory Opt.fromJson(Map<String, dynamic> j) =>
      Opt(Tx.fromJson(j['label']), (j['level'] as num?)?.toInt() ?? 0, j['isNone'] == true);
}

class Q {
  final String id;
  final Tx text;
  final Tx? help;
  final bool multi;
  final List<Opt> opts;
  Q(this.id, this.text, this.help, this.multi, this.opts);
  factory Q.fromJson(Map<String, dynamic> j) => Q(
        j['id'] as String,
        Tx.fromJson(j['text']),
        j['help'] == null ? null : Tx.fromJson(j['help']),
        j['multi'] == true,
        _ml(j['opts']).map(Opt.fromJson).toList(),
      );
}

class Module {
  final String id;
  final IconData icon;
  final Tx name;
  final Tx desc;
  final List<Q> questions;
  Module(this.id, this.icon, this.name, this.desc, this.questions);
  factory Module.fromJson(Map<String, dynamic> j) => Module(
        j['id'] as String,
        moduleIcons[j['icon']] ?? Icons.healing_outlined,
        Tx.fromJson(j['name']),
        Tx.fromJson(j['desc']),
        _ml(j['questions']).map(Q.fromJson).toList(),
      );
}

class SymptomCategory {
  final String id;
  final Tx name;
  SymptomCategory(this.id, this.name);
}

class Symptom {
  final String id;
  final String cat;
  final Tx name;
  final int level;
  final String? module;
  final List<String> keywords;
  Symptom(this.id, this.cat, this.name, this.level, this.module, this.keywords);
}

class Expl {
  final String id;
  final Tx name;
  final Tx desc;
  Expl(this.id, this.name, this.desc);
  factory Expl.fromJson(Map<String, dynamic> j) => Expl('${j['id']}', Tx.fromJson(j['name']), Tx.fromJson(j['desc']));
}

/// Static content (questions, symptoms, tips) loaded from Python at start-up.
class Content {
  Content._();
  static final Content I = Content._();

  List<Module> modules = [];
  List<SymptomCategory> categories = [];
  List<Symptom> symptoms = [];
  List<Q> checkerQuestions = [];
  List<Tx> healthTips = [];

  void load(Map<String, dynamic> j) {
    modules = _ml(j['modules']).map(Module.fromJson).toList();
    categories = _ml(j['symptomCategories']).map((c) => SymptomCategory('${c['id']}', Tx.fromJson(c['name']))).toList();
    symptoms = _ml(j['symptoms'])
        .map((s) => Symptom('${s['id']}', '${s['cat']}', Tx.fromJson(s['name']), (s['level'] as num?)?.toInt() ?? 0,
            s['module'] as String?, ((s['keywords'] as List?) ?? const []).map((e) => '$e').toList()))
        .toList();
    checkerQuestions = _ml(j['checkerQuestions']).map(Q.fromJson).toList();
    healthTips = txList(j['healthTips']);
  }

  Module? module(String? id) {
    for (final m in modules) {
      if (m.id == id) return m;
    }
    return null;
  }

  Symptom? symptom(String id) {
    for (final s in symptoms) {
      if (s.id == id) return s;
    }
    return null;
  }
}

/// Result of an adult assessment, computed by Python.
class AdultResult {
  final int level;
  final Tx outcome;
  final List<Tx> nextSteps;
  final List<Tx> reasons;
  final List<Expl> possible;
  final List<Tx> selfCare;
  final List<Tx> avoid;
  final List<Tx> warning;
  final List<String> related;
  AdultResult.fromJson(Map<String, dynamic> j)
      : level = (j['level'] as num?)?.toInt() ?? 0,
        outcome = Tx.fromJson(j['outcome']),
        nextSteps = txList(j['nextSteps']),
        reasons = txList(j['reasons']),
        possible = _ml(j['possible']).map(Expl.fromJson).toList(),
        selfCare = txList(j['selfCare']),
        avoid = txList(j['avoid']),
        warning = txList(j['warning']),
        related = ((j['related'] as List?) ?? const []).map((e) => '$e').toList();
}

/// Paediatric form data (filled in by the UI, assessed by Python).
class PedInput {
  int ageMonths = 12;
  String sex = 'male';
  double? weightKg;
  double? heightCm;
  double? tempC;
  int? heartRate;
  int? respRate;
  int? spo2;
  double? muacMm;
  bool unableToDrink = false;
  bool vomitsEverything = false;
  bool convulsions = false;
  bool lethargic = false;
  bool cough = false;
  int coughDays = 0;
  bool chestIndrawing = false;
  bool stridor = false;
  bool wheeze = false;
  bool diarrhoea = false;
  int diarrhoeaDays = 0;
  bool bloodInStool = false;
  bool sunkenEyes = false;
  bool restless = false;
  bool drinksEagerly = false;
  bool drinksPoorly = false;
  String skinPinch = 'normal';
  bool fever = false;
  int feverDays = 0;
  bool stiffNeck = false;
  String malariaRisk = 'no';
  String rdt = 'not_done';
  bool measlesRash = false;
  bool oedema = false;

  Map<String, dynamic> toJson() => {
        'ageMonths': ageMonths, 'sex': sex, 'weightKg': weightKg, 'heightCm': heightCm, 'tempC': tempC,
        'heartRate': heartRate, 'respRate': respRate, 'spo2': spo2, 'muacMm': muacMm,
        'unableToDrink': unableToDrink, 'vomitsEverything': vomitsEverything, 'convulsions': convulsions,
        'lethargic': lethargic, 'cough': cough, 'coughDays': coughDays, 'chestIndrawing': chestIndrawing,
        'stridor': stridor, 'wheeze': wheeze, 'diarrhoea': diarrhoea, 'diarrhoeaDays': diarrhoeaDays,
        'bloodInStool': bloodInStool, 'sunkenEyes': sunkenEyes, 'restless': restless,
        'drinksEagerly': drinksEagerly, 'drinksPoorly': drinksPoorly, 'skinPinch': skinPinch, 'fever': fever,
        'feverDays': feverDays, 'stiffNeck': stiffNeck, 'malariaRisk': malariaRisk, 'rdt': rdt,
        'measlesRash': measlesRash, 'oedema': oedema,
      };
}

class PedClass {
  final Tx name;
  final int sev;
  final List<Tx> treatment;
  final List<Tx> tests;
  final List<Tx> home;
  final int? followUpDays;
  PedClass.fromJson(Map<String, dynamic> j)
      : name = Tx.fromJson(j['name']),
        sev = (j['sev'] as num?)?.toInt() ?? 0,
        treatment = txList(j['treatment']),
        tests = txList(j['tests']),
        home = txList(j['home']),
        followUpDays = (j['followUpDays'] as num?)?.toInt();
}

class PedResult {
  final List<PedClass> items;
  final int urgency;
  final int confidence;
  final List<Tx> reasoning;
  final List<Tx> differentials;
  final List<Tx> vitalsNotes;
  final Tx? growth;
  final int? followUpDays;
  PedResult.fromJson(Map<String, dynamic> j)
      : items = _ml(j['items']).map(PedClass.fromJson).toList(),
        urgency = (j['urgency'] as num?)?.toInt() ?? 0,
        confidence = (j['confidence'] as num?)?.toInt() ?? 0,
        reasoning = txList(j['reasoning']),
        differentials = txList(j['differentials']),
        vitalsNotes = txList(j['vitalsNotes']),
        growth = j['growth'] == null ? null : Tx.fromJson(j['growth']),
        followUpDays = (j['followUpDays'] as num?)?.toInt();
}

/// A laboratory value exactly as printed, with Python's flag and explanation.
class LabValue {
  final String name;
  final String value;
  final String unit;
  final String range;
  final String flag; // H, L, N or ?
  final Tx? meaning;
  LabValue.fromJson(Map<String, dynamic> j)
      : name = '${j['name'] ?? ''}',
        value = '${j['value'] ?? ''}',
        unit = '${j['unit'] ?? ''}',
        range = '${j['range'] ?? ''}',
        flag = '${j['flag'] ?? '?'}',
        meaning = j['meaning'] == null ? null : Tx.fromJson(j['meaning']);
}

class Finding {
  final Symptom symptom;
  final String evidence;
  Finding(this.symptom, this.evidence);
}

class DocAnalysis {
  final List<Finding> positives;
  final List<Finding> negatives;
  final Map<String, String> vitals;
  final List<LabValue> labs;
  final ReportSummary? summary;
  DocAnalysis(this.positives, this.negatives, this.vitals, this.labs, this.summary);

  factory DocAnalysis.fromJson(Map<String, dynamic> j) {
    List<Finding> fl(Object? list) {
      final out = <Finding>[];
      for (final f in _ml(list)) {
        final s = Content.I.symptom('${f['id']}');
        if (s != null) out.add(Finding(s, '${f['evidence'] ?? ''}'));
      }
      return out;
    }

    final vitals = <String, String>{};
    _m(j['vitals']).forEach((k, v) => vitals[k] = '$v');
    return DocAnalysis(fl(j['positives']), fl(j['negatives']), vitals, _ml(j['labs']).map(LabValue.fromJson).toList(),
        j['summary'] is Map ? ReportSummary.fromJson(_m(j['summary'])) : null);
  }
}

/// An uploaded report explained in simple words (built by Python: simplify.py).
class ReportSummary {
  final Tx title;
  final List<(Tx, String)> details;
  final Tx overview;
  final List<SimpleTest> tests;
  final List<SimpleReading> readings;
  final List<SimpleMedicine> medicines;
  final List<String> notes;
  final List<(String, Tx)> words;
  final String level; // ok, attention, urgent, info
  final Tx action;

  ReportSummary.fromJson(Map<String, dynamic> j)
      : title = Tx.fromJson(j['title']),
        details = ((j['details'] as List?) ?? const []).whereType<List>().map((d) => (Tx.fromJson(d[0]), '${d[1]}')).toList(),
        overview = Tx.fromJson(j['overview']),
        tests = _ml(j['tests']).map(SimpleTest.fromJson).toList(),
        readings = _ml(j['readings']).map(SimpleReading.fromJson).toList(),
        medicines = _ml(j['medicines']).map(SimpleMedicine.fromJson).toList(),
        notes = _ml(j['notes']).map((n) => '${n['simple'] ?? n['original'] ?? ''}').toList(),
        words = _ml(j['words']).map((w) => ('${w['term']}', Tx.fromJson(w['meaning']))).toList(),
        level = '${j['level'] ?? 'info'}',
        action = Tx.fromJson(j['action']);

  bool get isEmpty => tests.isEmpty && readings.isEmpty && medicines.isEmpty && notes.isEmpty;
}

class SimpleTest {
  final String name, value, unit, range, rangeSource, flag;
  final Tx status;
  final Tx? about, meaning;
  SimpleTest.fromJson(Map<String, dynamic> j)
      : name = '${j['name'] ?? ''}',
        value = '${j['value'] ?? ''}',
        unit = '${j['unit'] ?? ''}',
        range = '${j['range'] ?? ''}',
        rangeSource = '${j['rangeSource'] ?? ''}',
        flag = '${j['flag'] ?? '?'}',
        status = Tx.fromJson(j['status']),
        about = j['about'] == null ? null : Tx.fromJson(j['about']),
        meaning = j['meaning'] == null ? null : Tx.fromJson(j['meaning']);
}

class SimpleReading {
  final Tx name, status;
  final String value, level; // ok, warn, alert
  SimpleReading.fromJson(Map<String, dynamic> j)
      : name = Tx.fromJson(j['name']),
        status = Tx.fromJson(j['status']),
        value = '${j['value'] ?? ''}',
        level = '${j['level'] ?? 'ok'}';
}

class SimpleMedicine {
  final Tx form, how;
  final String name;
  SimpleMedicine.fromJson(Map<String, dynamic> j)
      : form = Tx.fromJson(j['form']),
        how = Tx.fromJson(j['how']),
        name = '${j['name'] ?? ''}';
}
