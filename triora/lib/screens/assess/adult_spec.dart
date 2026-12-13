import 'dart:convert';

import '../../core/app_state.dart';
import '../../core/backend.dart';
import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/utils.dart';

/// Describes one adult assessment: either a focused module or a general
/// symptom check built from selected symptoms. Python evaluates the answers.
class AdultSpec {
  final String? moduleId;
  final List<String> symptomIds;
  late final List<Q> questions;
  AdultSpec({this.moduleId, this.symptomIds = const []}) {
    questions = module?.questions ?? Content.I.checkerQuestions;
  }

  Module? get module => moduleId == null ? null : Content.I.module(moduleId);
  List<Symptom> get selectedSymptoms => symptomIds.map(Content.I.symptom).whereType<Symptom>().toList();

  String get title => module?.name.v ?? tr('Symptom check');

  Map<String, dynamic> _body(Map<String, Set<int>> answers) => {
        'module': moduleId,
        'symptoms': symptomIds,
        'answers': answers.map((k, v) => MapEntry(k, v.toList())),
      };

  Future<AdultResult> evaluate(Map<String, Set<int>> answers) async =>
      AdultResult.fromJson(await Backend.call('/adult/evaluate', _body(answers)));

  /// Saves the assessment (Python evaluates it again and stores it). Returns its id.
  Future<int> save(Map<String, Set<int>> answers) async {
    final r = await Backend.call('/adult/save', _body(answers));
    return (r['id'] as num).toInt();
  }

  /// Focused modules suggested by the selected symptoms.
  List<Module> relatedFrom(AdultResult r) => r.related.map(Content.I.module).whereType<Module>().toList();

  Map<String, dynamic> toJson(Map<String, Set<int>> answers) => _body(answers);

  static (AdultSpec, Map<String, Set<int>>) fromJson(Map<String, dynamic> j) {
    final spec = AdultSpec(
      moduleId: j['module'] as String?,
      symptomIds: ((j['symptoms'] as List?) ?? const []).map((e) => e.toString()).toList(),
    );
    final answers = <String, Set<int>>{};
    final raw = (j['answers'] as Map?) ?? const {};
    raw.forEach((k, v) => answers[k.toString()] = ((v as List?) ?? const []).map((e) => (e as num).toInt()).toSet());
    return (spec, answers);
  }

  // ---------------- Save & resume (kept by the Python backend) ----------------
  static const _resumeKey = 'resume_assessment';

  static void saveProgress(AdultSpec spec, Map<String, Set<int>> answers, int step) {
    final j = spec.toJson(answers)..['step'] = step;
    j['saved'] = DateTime.now().toIso8601String();
    AppState.I.prefs.setString(_resumeKey, jsonEncode(j));
  }

  static void clearProgress() {
    AppState.I.prefs.remove(_resumeKey);
  }

  static (AdultSpec, Map<String, Set<int>>, int, DateTime?)? loadProgress() {
    final s = AppState.I.prefs.getString(_resumeKey);
    if (s == null) return null;
    try {
      final j = Map<String, dynamic>.from(jsonDecode(s) as Map);
      final (spec, answers) = fromJson(j);
      if (spec.moduleId != null && spec.module == null) return null;
      return (spec, answers, (j['step'] as num?)?.toInt() ?? 0, parseDt(j['saved']));
    } catch (_) {
      return null;
    }
  }
}
