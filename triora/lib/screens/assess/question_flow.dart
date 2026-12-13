import 'package:flutter/material.dart';

import '../../core/models.dart';
import '../../core/i18n.dart';
import '../../core/theme.dart';
import '../../widgets/common.dart';
import 'adult_spec.dart';
import 'result_screen.dart';

/// Guided, one-question-at-a-time questionnaire.
class QuestionFlowScreen extends StatefulWidget {
  final AdultSpec spec;
  final Map<String, Set<int>>? initialAnswers;
  final int initialStep;
  const QuestionFlowScreen({super.key, required this.spec, this.initialAnswers, this.initialStep = 0});

  @override
  State<QuestionFlowScreen> createState() => _QuestionFlowScreenState();
}

class _QuestionFlowScreenState extends State<QuestionFlowScreen> {
  late final Map<String, Set<int>> _answers = {
    for (final e in (widget.initialAnswers ?? const <String, Set<int>>{}).entries) e.key: {...e.value}
  };
  late int _step = widget.initialStep.clamp(0, widget.spec.questions.length - 1).toInt();

  List<Q> get _qs => widget.spec.questions;
  Q get _q => _qs[_step];
  Set<int> get _sel => _answers[_q.id] ?? <int>{};

  void _toggle(int i) {
    setState(() {
      final q = _q;
      final current = {..._sel};
      if (!q.multi) {
        _answers[q.id] = {i};
        return;
      }
      final isNone = q.opts[i].isNone;
      if (isNone) {
        _answers[q.id] = current.contains(i) ? <int>{} : {i};
        return;
      }
      current.removeWhere((x) => q.opts[x].isNone);
      if (current.contains(i)) {
        current.remove(i);
      } else {
        current.add(i);
      }
      _answers[q.id] = current;
    });
  }

  bool _busy = false;

  void _finish(AdultResult result, {bool early = false}) {
    AdultSpec.clearProgress();
    Navigator.of(context).pushReplacement(MaterialPageRoute(
      builder: (_) => AdultResultScreen(spec: widget.spec, answers: _answers, result: result, stoppedEarly: early),
    ));
  }

  Future<void> _next() async {
    if (_sel.isEmpty || _busy) return;
    setState(() => _busy = true);
    try {
      // Python evaluates the answers so far: emergency findings stop the questionnaire.
      final partial = await widget.spec.evaluate(_answers);
      if (!mounted) return;
      if (partial.level >= lvEmergency || _step >= _qs.length - 1) {
        _finish(partial, early: partial.level >= lvEmergency && _step < _qs.length - 1);
        return;
      }
      setState(() => _step++);
      AdultSpec.saveProgress(widget.spec, _answers, _step);
    } catch (e) {
      if (mounted) showSnack(context, '$e', error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  void _back() {
    if (_step == 0) {
      Navigator.of(context).pop();
    } else {
      setState(() => _step--);
    }
  }

  void _saveAndExit() {
    AdultSpec.saveProgress(widget.spec, _answers, _step);
    showSnack(context, tr('Progress saved. You can resume from the Assess tab.'));
    Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final q = _q;
    return Scaffold(
      appBar: tAppBar(context, widget.spec.title, actions: [
        TextButton.icon(
          onPressed: _saveAndExit,
          icon: const Icon(Icons.bookmark_border_rounded, size: 20),
          label: Text(tr('Save & exit')),
        ),
      ]),
      body: SafeArea(
        child: Column(children: [
          Padding(padding: const EdgeInsets.fromLTRB(20, 4, 20, 12), child: ProgressHeader(step: _step, total: _qs.length)),
          Expanded(
            child: AnimatedSwitcher(
              duration: const Duration(milliseconds: 220),
              transitionBuilder: (child, anim) => FadeTransition(
                opacity: anim,
                child: SlideTransition(
                  position: Tween<Offset>(begin: const Offset(0.04, 0), end: Offset.zero).animate(anim),
                  child: child,
                ),
              ),
              child: ListView(
                key: ValueKey(_step),
                padding: const EdgeInsets.fromLTRB(20, 4, 20, 20),
                children: [
                  if (q.id == 'danger' || q.id == 'alarm')
                    Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: Row(children: [
                        const Icon(Icons.priority_high_rounded, color: Pal.red, size: 20),
                        const SizedBox(width: 6),
                        Text(tr('Safety check'), style: const TextStyle(color: Pal.red, fontWeight: FontWeight.w700)),
                      ]),
                    ),
                  Text(q.text.v, style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: c.text, height: 1.3)),
                  if (q.help != null) ...[
                    const SizedBox(height: 6),
                    Text(q.help!.v, style: TextStyle(color: c.subtext, fontSize: 13.5)),
                  ],
                  if (q.multi) ...[
                    const SizedBox(height: 6),
                    Text(tr('Select all that apply'), style: TextStyle(color: c.accent, fontSize: 12.5, fontWeight: FontWeight.w600)),
                  ],
                  const SizedBox(height: 16),
                  for (var i = 0; i < q.opts.length; i++)
                    OptionTile(
                      label: q.opts[i].label.v,
                      selected: _sel.contains(i),
                      multi: q.multi,
                      level: q.opts[i].level,
                      onTap: () => _toggle(i),
                    ),
                ],
              ),
            ),
          ),
          Container(
            padding: const EdgeInsets.fromLTRB(20, 10, 20, 14),
            decoration: BoxDecoration(color: c.card, border: Border(top: BorderSide(color: c.border))),
            child: Row(children: [
              Expanded(child: SecondaryButton(tr('Back'), icon: Icons.arrow_back_rounded, onPressed: _back)),
              const SizedBox(width: 12),
              Expanded(
                child: PrimaryButton(
                  _step == _qs.length - 1 ? tr('See result') : tr('Continue'),
                  icon: _step == _qs.length - 1 ? Icons.task_alt_rounded : Icons.arrow_forward_rounded,
                  onPressed: _sel.isEmpty || _busy ? null : _next,
                ),
              ),
            ]),
          ),
        ]),
      ),
    );
  }
}
