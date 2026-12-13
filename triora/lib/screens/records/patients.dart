import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/backend.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../widgets/common.dart';
import 'assessment_detail.dart';

/// Register or edit a patient. Returns the patient id.
class PatientFormScreen extends StatefulWidget {
  final DbRow? existing;
  const PatientFormScreen({super.key, this.existing});
  @override
  State<PatientFormScreen> createState() => _PatientFormScreenState();
}

class _PatientFormScreenState extends State<PatientFormScreen> {
  final _form = GlobalKey<FormState>();
  late final _name = TextEditingController(text: widget.existing?['name'] as String? ?? '');
  late final _guardian = TextEditingController(text: widget.existing?['guardian'] as String? ?? '');
  late final _phone = TextEditingController(text: widget.existing?['phone'] as String? ?? '');
  late final _address = TextEditingController(text: widget.existing?['address'] as String? ?? '');
  late final _history = TextEditingController(text: widget.existing?['history'] as String? ?? '');
  late DateTime? _dob = parseDt(widget.existing?['dob']);
  late String _sex = widget.existing?['sex'] as String? ?? 'male';

  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    if (_dob == null) {
      showSnack(context, tr('Please select the date of birth'), error: true);
      return;
    }
    final row = <String, Object?>{
      'name': _name.text.trim(),
      'dob': _dob!.toIso8601String(),
      'sex': _sex,
      'guardian': _guardian.text.trim(),
      'phone': _phone.text.trim(),
      'address': _address.text.trim(),
      'history': _history.text.trim(),
    };
    final res = await Backend.call('/patients/save', {'row': row, 'id': widget.existing?['id']});
    final id = res['id'] as String;
    Bus.bump();
    if (mounted) Navigator.of(context).pop(id);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: tAppBar(context, widget.existing == null ? tr('Register patient') : tr('Edit patient')),
      body: SafeArea(
        child: Form(
          key: _form,
          child: ListView(padding: const EdgeInsets.all(20), children: [
            AppField(_name, tr('Full name'), icon: Icons.person_outline_rounded, validator: requiredField),
            PickerField(
              label: tr('Date of birth'),
              value: _dob == null ? '' : fmtDate(_dob!),
              icon: Icons.cake_outlined,
              onTap: () async {
                final d = await pickDate(context, initial: _dob ?? DateTime.now().subtract(const Duration(days: 365)), last: DateTime.now());
                if (d != null) setState(() => _dob = d);
              },
            ),
            FieldLabel(tr('Sex')),
            ChoiceRow(
              values: const ['male', 'female', 'other'],
              labels: [tr('Male'), tr('Female'), tr('Other')],
              selected: _sex,
              onChanged: (v) => setState(() => _sex = v),
            ),
            AppField(_guardian, tr('Parent / guardian name'), icon: Icons.family_restroom_outlined),
            AppField(_phone, tr('Phone'), icon: Icons.phone_outlined, keyboard: TextInputType.phone),
            AppField(_address, tr('Address'), icon: Icons.home_outlined, maxLines: 2),
            AppField(_history, tr('Medical history and notes'), icon: Icons.notes_rounded, maxLines: 4),
            const SizedBox(height: 6),
            PrimaryButton(tr('Save'), icon: Icons.save_outlined, onPressed: _save),
          ]),
        ),
      ),
    );
  }
}

/// Patient profile, history, previous assessments and follow-ups.
class PatientDetailScreen extends StatefulWidget {
  final String id;
  const PatientDetailScreen({super.key, required this.id});
  @override
  State<PatientDetailScreen> createState() => _PatientDetailScreenState();
}

class _PatientDetailScreenState extends State<PatientDetailScreen> {
  DbRow? _p;
  List<DbRow> _assess = [];
  List<DbRow> _follow = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final p = await Db.byId('patients', widget.id);
    final a = await Db.all('assessments', where: 'patient_id = ?', args: [widget.id], orderBy: 'created DESC');
    final f = await Db.all('followups', where: 'patient_id = ?', args: [widget.id], orderBy: 'due DESC');
    if (mounted) {
      setState(() {
        _p = p;
        _assess = a;
        _follow = f;
      });
    }
  }

  Future<void> _delete() async {
    final ok = await confirmDialog(context, tr('Delete patient?'),
        tr('This removes the patient and all their assessments and follow-ups from this device.'), okLabel: tr('Delete'), danger: true);
    if (!ok) return;
    await Db.delete('patients', widget.id);
    Bus.bump();
    if (mounted) Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final p = _p;
    return Scaffold(
      appBar: tAppBar(context, tr('Patient profile'), actions: [
        if (p != null)
          IconButton(
            tooltip: tr('Edit'),
            icon: const Icon(Icons.edit_outlined),
            onPressed: () async {
              await Navigator.of(context).push(MaterialPageRoute(builder: (_) => PatientFormScreen(existing: p)));
              _load();
            },
          ),
        if (p != null) IconButton(tooltip: tr('Delete'), icon: const Icon(Icons.delete_outline_rounded), onPressed: _delete),
      ]),
      body: p == null
          ? const Center(child: CircularProgressIndicator())
          : ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 28), children: [
              TCard(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Row(children: [
                    CircleAvatar(
                      radius: 26,
                      backgroundColor: c.mint,
                      child: Text(initialsOf('${p['name']}'), style: TextStyle(color: c.primary, fontWeight: FontWeight.w800)),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Text('${p['name']}', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: c.text)),
                        SelectableText('${p['id']}', style: TextStyle(color: c.primary, fontWeight: FontWeight.w600)),
                      ]),
                    ),
                  ]),
                  const SizedBox(height: 12),
                  DetailRow(tr('Date of birth'), fmtIso(p['dob'])),
                  DetailRow(tr('Age'), _ageText(p['dob'])),
                  DetailRow(tr('Sex'), sexLabel(p['sex'])),
                  DetailRow(tr('Parent / guardian name'), '${p['guardian'] ?? ''}'),
                  DetailRow(tr('Phone'), '${p['phone'] ?? ''}'),
                  DetailRow(tr('Address'), '${p['address'] ?? ''}'),
                  DetailRow(tr('Registered'), fmtIso(p['created'])),
                ]),
              ),
              SectionTitle(tr('Medical history')),
              TCard(
                child: Text((p['history'] ?? '').toString().isEmpty ? tr('No history recorded.') : '${p['history']}',
                    style: TextStyle(color: c.text, height: 1.4)),
              ),
              SectionTitle(tr('Previous assessments')),
              if (_assess.isEmpty)
                TCard(child: EmptyState(icon: Icons.assignment_outlined, title: tr('No assessments yet'), message: tr('Assessments for this patient will appear here.')))
              else
                ..._assess.map((a) => ListRowCard(
                      icon: Icons.assignment_outlined,
                      title: '${a['outcome'] ?? a['title']}',
                      subtitle: fmtIso(a['created'], withTime: true),
                      trailing: UrgencyChip(a['urgency'] as int? ?? 0),
                      onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => AssessmentDetailScreen(id: a['id'] as int))),
                    )),
              SectionTitle(tr('Follow-up visits')),
              if (_follow.isEmpty)
                TCard(child: EmptyState(icon: Icons.event_repeat_outlined, title: tr('No follow-ups'), message: tr('Follow-ups scheduled after an assessment appear here.')))
              else
                ..._follow.map((f) => ListRowCard(
                      icon: Icons.event_repeat_outlined,
                      title: '${f['reason'] ?? tr('Follow-up')}',
                      subtitle: '${fmtIso(f['due'])} · ${followStatus(f['status'] as String?)}',
                      iconColor: f['status'] == 'done' ? Pal.seaTeal : Pal.coral,
                    )),
            ]),
    );
  }

  String _ageText(Object? dob) {
    final m = ageMonths(dob);
    if (m == null) return '-';
    if (m < 60) return '$m ${tr('months')}';
    return '${ageYears(dob)} ${tr('years')}';
  }
}

String followStatus(String? s) {
  switch (s) {
    case 'done':
      return tr('Completed');
    case 'missed':
      return tr('Missed');
    default:
      return tr('Pending');
  }
}
