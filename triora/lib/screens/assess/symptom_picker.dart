import 'package:flutter/material.dart';

import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../widgets/common.dart';
import 'adult_spec.dart';
import 'question_flow.dart';

/// Search, browse by category, select multiple symptoms, review and remove.
class SymptomPickerScreen extends StatefulWidget {
  final bool focusSearch;
  final Set<String> initial;
  const SymptomPickerScreen({super.key, this.focusSearch = false, this.initial = const {}});

  @override
  State<SymptomPickerScreen> createState() => _SymptomPickerScreenState();
}

class _SymptomPickerScreenState extends State<SymptomPickerScreen> {
  final _search = TextEditingController();
  late final Set<String> _selected = {...widget.initial};
  String _query = '';

  bool _matches(Symptom s) {
    if (_query.isEmpty) return true;
    final q = _query.toLowerCase();
    return s.name.en.toLowerCase().contains(q) ||
        s.name.hi.contains(_query) ||
        s.name.mr.contains(_query) ||
        s.keywords.any((k) => k.contains(q));
  }

  void _toggle(String id) => setState(() => _selected.contains(id) ? _selected.remove(id) : _selected.add(id));

  void _start() {
    if (_selected.isEmpty) return;
    Navigator.of(context).pushReplacement(MaterialPageRoute(
      builder: (_) => QuestionFlowScreen(spec: AdultSpec(symptomIds: _selected.toList())),
    ));
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final results = Content.I.symptoms.where(_matches).toList();
    return Scaffold(
      appBar: tAppBar(context, tr('Select symptoms')),
      body: SafeArea(
        child: Column(children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(18, 4, 18, 8),
            child: TextField(
              controller: _search,
              autofocus: widget.focusSearch,
              onChanged: (v) => setState(() => _query = v.trim()),
              style: TextStyle(color: c.text),
              decoration: fieldDeco(context, tr('Search symptoms by name'), icon: Icons.search_rounded,
                  suffix: _query.isEmpty
                      ? null
                      : IconButton(
                          icon: const Icon(Icons.close_rounded),
                          onPressed: () => setState(() {
                                _search.clear();
                                _query = '';
                              }))),
            ),
          ),
          if (_selected.isNotEmpty)
            Container(
              width: double.infinity,
              padding: const EdgeInsets.fromLTRB(18, 4, 18, 8),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('${tr('Selected')} (${_selected.length})', style: TextStyle(color: c.subtext, fontWeight: FontWeight.w600, fontSize: 13)),
                const SizedBox(height: 6),
                Wrap(spacing: 6, runSpacing: 6, children: [
                  for (final id in _selected)
                    InputChip(
                      label: Text(Content.I.symptom(id)?.name.v ?? id),
                      backgroundColor: c.mint,
                      side: BorderSide(color: c.primary.withOpacity(0.4)),
                      labelStyle: TextStyle(color: c.text, fontWeight: FontWeight.w600),
                      onDeleted: () => _toggle(id),
                      deleteIconColor: c.primary,
                    ),
                ]),
              ]),
            ),
          Expanded(
            child: ListView(
              padding: const EdgeInsets.fromLTRB(18, 4, 18, 20),
              children: [
                if (results.isEmpty)
                  EmptyState(icon: Icons.search_off_rounded, title: tr('No matching symptoms'), message: tr('Try another word or browse the categories.')),
                for (final cat in Content.I.categories) ...[
                  if (results.any((s) => s.cat == cat.id)) ...[
                    SectionTitle(cat.name.v, padding: const EdgeInsets.fromLTRB(2, 14, 2, 8)),
                    Wrap(spacing: 8, runSpacing: 8, children: [
                      for (final s in results.where((s) => s.cat == cat.id))
                        _SymptomChip(symptom: s, selected: _selected.contains(s.id), onTap: () => _toggle(s.id)),
                    ]),
                  ],
                ],
              ],
            ),
          ),
          Container(
            padding: const EdgeInsets.fromLTRB(18, 10, 18, 14),
            decoration: BoxDecoration(color: c.card, border: Border(top: BorderSide(color: c.border))),
            child: PrimaryButton(
              _selected.isEmpty ? tr('Select at least one symptom') : '${tr('Start assessment')} (${_selected.length})',
              icon: Icons.play_arrow_rounded,
              onPressed: _selected.isEmpty ? null : _start,
            ),
          ),
        ]),
      ),
    );
  }
}

class _SymptomChip extends StatelessWidget {
  final Symptom symptom;
  final bool selected;
  final VoidCallback onTap;
  const _SymptomChip({required this.symptom, required this.selected, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final danger = symptom.level >= 3;
    return Material(
      color: selected ? c.primary : c.card,
      borderRadius: BorderRadius.circular(22),
      child: InkWell(
        borderRadius: BorderRadius.circular(22),
        onTap: onTap,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(22),
            border: Border.all(color: selected ? c.primary : (danger ? Pal.pink.withOpacity(0.6) : c.border)),
          ),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            Icon(selected ? Icons.check_rounded : (danger ? Icons.warning_amber_rounded : Icons.add_rounded),
                size: 16, color: selected ? c.onPrimary : (danger ? Pal.red : c.accent)),
            const SizedBox(width: 6),
            Text(symptom.name.v,
                style: TextStyle(color: selected ? c.onPrimary : c.text, fontWeight: FontWeight.w600, fontSize: 13.5)),
          ]),
        ),
      ),
    );
  }
}
