import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/notifications.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../services/meds.dart';
import '../../widgets/common.dart';

Future<void> _changed() async {
  Bus.bump();
  await Notif.rescheduleAll();
}

// ===========================================================================
// MEDICINES
// ===========================================================================
class MedicinesScreen extends StatefulWidget {
  const MedicinesScreen({super.key});
  @override
  State<MedicinesScreen> createState() => _MedicinesScreenState();
}

class _MedicinesScreenState extends State<MedicinesScreen> {
  List<DbRow> _active = [];
  List<DbRow> _past = [];
  List<DoseItem> _today = [];
  Map<String, int> _week = {'taken': 0, 'missed': 0};

  @override
  void initState() {
    super.initState();
    Bus.rev.addListener(_load);
    _load();
  }

  @override
  void dispose() {
    Bus.rev.removeListener(_load);
    super.dispose();
  }

  Future<void> _load() async {
    final all = await Db.all('medicines', orderBy: 'name');
    final today = await MedService.dosesFor(DateTime.now());
    final week = await MedService.adherence(7);
    if (!mounted) return;
    setState(() {
      _active = all.where((m) => m['active'] == 1).toList();
      _past = all.where((m) => m['active'] != 1).toList();
      _today = today;
      _week = week;
    });
  }

  Future<void> _edit([DbRow? m]) async {
    await Navigator.of(context).push(MaterialPageRoute(builder: (_) => MedicineFormScreen(existing: m)));
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Medicines and reminders')),
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: c.primary,
        foregroundColor: c.onPrimary,
        onPressed: () => _edit(),
        icon: const Icon(Icons.add_rounded),
        label: Text(tr('Add medicine')),
      ),
      body: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 96), children: [
        Row(children: [
          Expanded(child: MetricTile(label: tr('Doses taken (7 days)'), value: '${_week['taken']}', icon: Icons.check_circle_outline_rounded)),
          const SizedBox(width: 10),
          Expanded(child: MetricTile(label: tr('Doses missed (7 days)'), value: '${_week['missed']}', icon: Icons.cancel_outlined, color: Pal.pink)),
        ]),
        SectionTitle(tr("Today's schedule")),
        if (_today.isEmpty)
          Text(tr('No doses scheduled for today.'), style: TextStyle(color: c.subtext))
        else
          TCard(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
            child: Column(children: [
              for (final d in _today)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(
                    d.status == 'taken' ? Icons.check_circle_rounded : (d.status == 'missed' ? Icons.cancel_rounded : Icons.schedule_rounded),
                    color: d.status == 'taken' ? Pal.seaTeal : (d.status == 'missed' ? Pal.pink : (d.overdue ? Pal.coral : c.subtext)),
                  ),
                  title: Text('${fmtHm(d.time)} · ${d.med['name']}', style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                  subtitle: Text(
                      d.status == 'taken' ? tr('Taken') : (d.status == 'missed' ? tr('Missed') : (d.overdue ? tr('Overdue') : tr('Due'))),
                      style: TextStyle(color: c.subtext)),
                  trailing: PopupMenuButton<String>(
                    onSelected: (v) => MedService.logDose(d.med['id'] as int, d.time, v),
                    itemBuilder: (_) => [
                      PopupMenuItem(value: 'taken', child: Text(tr('Mark as taken'))),
                      PopupMenuItem(value: 'missed', child: Text(tr('Mark as missed'))),
                      PopupMenuItem(value: 'pending', child: Text(tr('Clear'))),
                    ],
                  ),
                ),
            ]),
          ),
        SectionTitle(tr('Current medicines')),
        if (_active.isEmpty)
          EmptyState(icon: Icons.medication_outlined, title: tr('No medicines added'), message: tr('Add a medicine to get reminders at the right time.')),
        ..._active.map((m) => _medCard(context, m)),
        if (_past.isNotEmpty) ...[
          SectionTitle(tr('Previous medicines')),
          ..._past.map((m) => _medCard(context, m)),
        ],
      ]),
    );
  }

  Widget _medCard(BuildContext context, DbRow m) {
    final c = context.c;
    final times = MedService.timesOf(m);
    final active = m['active'] == 1;
    return TCard(
      onTap: () => _edit(m),
      margin: const EdgeInsets.only(bottom: 10),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        IconBadge(Icons.medication_outlined, color: active ? null : c.subtext),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text('${m['name']}', style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 15)),
            if ((m['dose'] ?? '').toString().isNotEmpty || (m['form'] ?? '').toString().isNotEmpty)
              Text('${m['dose'] ?? ''} ${m['form'] == null ? '' : formLabel(m['form'] as String)}'.trim(), style: TextStyle(color: c.subtext, fontSize: 13)),
            if (times.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Wrap(spacing: 6, runSpacing: 6, children: [
                  for (final t in times)
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                      decoration: BoxDecoration(color: c.cardAlt, borderRadius: BorderRadius.circular(8)),
                      child: Text(fmtHm(t), style: TextStyle(color: c.text, fontSize: 12, fontWeight: FontWeight.w600)),
                    ),
                ]),
              ),
            const SizedBox(height: 6),
            Text(
                [
                  if (m['start'] != null) '${tr('From')} ${fmtIso(m['start'])}',
                  if (m['end_date'] != null) '${tr('Until')} ${fmtIso(m['end_date'])}',
                  (m['reminder'] == 1 && active) ? tr('Reminder on') : tr('Reminder off'),
                ].join(' · '),
                style: TextStyle(color: c.subtext, fontSize: 12)),
          ]),
        ),
        Icon(Icons.chevron_right_rounded, color: c.subtext),
      ]),
    );
  }
}

const medicineForms = ['tablet', 'capsule', 'syrup', 'injection', 'drops', 'inhaler', 'cream', 'other'];

String formLabel(String f) {
  const m = {
    'tablet': 'Tablet',
    'capsule': 'Capsule',
    'syrup': 'Syrup',
    'injection': 'Injection',
    'drops': 'Drops',
    'inhaler': 'Inhaler',
    'cream': 'Cream / ointment',
    'other': 'Other',
  };
  return tr(m[f] ?? f);
}

class MedicineFormScreen extends StatefulWidget {
  final DbRow? existing;
  const MedicineFormScreen({super.key, this.existing});
  @override
  State<MedicineFormScreen> createState() => _MedicineFormScreenState();
}

class _MedicineFormScreenState extends State<MedicineFormScreen> {
  final _form = GlobalKey<FormState>();
  late final _name = TextEditingController(text: widget.existing?['name'] as String? ?? '');
  late final _dose = TextEditingController(text: widget.existing?['dose'] as String? ?? '');
  late final _instr = TextEditingController(text: widget.existing?['instructions'] as String? ?? '');
  late String _formType = widget.existing?['form'] as String? ?? 'tablet';
  late final List<String> _times = widget.existing == null ? ['08:00'] : MedService.timesOf(widget.existing!);
  late DateTime _start = parseDt(widget.existing?['start']) ?? DateTime.now();
  late DateTime? _end = parseDt(widget.existing?['end_date']);
  late bool _reminder = (widget.existing?['reminder'] as int? ?? 1) == 1;
  late bool _active = (widget.existing?['active'] as int? ?? 1) == 1;

  Future<void> _addTime() async {
    final t = await pickTime(context, initial: const TimeOfDay(hour: 8, minute: 0));
    if (t == null) return;
    final s = '${two(t.hour)}:${two(t.minute)}';
    if (!_times.contains(s)) setState(() => _times..add(s)..sort());
  }

  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    final row = <String, Object?>{
      'name': _name.text.trim(),
      'dose': _dose.text.trim(),
      'form': _formType,
      'instructions': _instr.text.trim(),
      'times': _times.join(','),
      'start': DateTime(_start.year, _start.month, _start.day).toIso8601String(),
      'end_date': _end?.toIso8601String(),
      'reminder': _reminder ? 1 : 0,
      'active': _active ? 1 : 0,
    };
    if (widget.existing == null) {
      await Db.insert('medicines', {...row, 'created': Db.now()});
      if (_reminder) await Notif.requestPermission();
    } else {
      await Db.update('medicines', row, widget.existing!['id'] as int);
    }
    await _changed();
    if (mounted) Navigator.of(context).pop();
  }

  Future<void> _delete() async {
    final ok = await confirmDialog(context, tr('Remove medicine?'), tr('The medicine and its reminders will be removed.'), okLabel: tr('Remove'), danger: true);
    if (!ok) return;
    await Db.delete('medicines', widget.existing!['id'] as int);
    await _changed();
    if (mounted) Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, widget.existing == null ? tr('Add medicine') : tr('Edit medicine'), actions: [
        if (widget.existing != null) IconButton(tooltip: tr('Remove'), icon: const Icon(Icons.delete_outline_rounded), onPressed: _delete),
      ]),
      body: SafeArea(
        child: Form(
          key: _form,
          child: ListView(padding: const EdgeInsets.all(20), children: [
            AppField(_name, tr('Medicine name'), icon: Icons.medication_outlined, validator: requiredField),
            AppField(_dose, tr('Dose (as prescribed)'), hint: tr('e.g. 500 mg, 1 tablet, 5 ml'), icon: Icons.scale_outlined),
            FieldLabel(tr('Form')),
            Wrap(spacing: 8, runSpacing: 8, children: [
              for (final f in medicineForms) SelectChip(formLabel(f), selected: _formType == f, onTap: () => setState(() => _formType = f)),
            ]),
            const SizedBox(height: 14),
            AppField(_instr, tr('Instructions'), hint: tr('e.g. after food'), icon: Icons.notes_rounded),
            FieldLabel(tr('Reminder times')),
            Wrap(spacing: 8, runSpacing: 8, children: [
              for (final t in _times)
                InputChip(
                  label: Text(fmtHm(t)),
                  backgroundColor: c.mint,
                  labelStyle: TextStyle(color: c.text, fontWeight: FontWeight.w600),
                  onDeleted: () => setState(() => _times.remove(t)),
                ),
              ActionChip(
                avatar: Icon(Icons.add_rounded, color: c.primary, size: 18),
                label: Text(tr('Add time')),
                onPressed: _addTime,
              ),
            ]),
            const SizedBox(height: 14),
            PickerField(
              label: tr('Start date'),
              value: fmtDate(_start),
              icon: Icons.event_outlined,
              onTap: () async {
                final d = await pickDate(context, initial: _start, first: DateTime(2000));
                if (d != null) setState(() => _start = d);
              },
            ),
            PickerField(
              label: tr('End date (optional)'),
              value: _end == null ? tr('No end date') : fmtDate(_end!),
              icon: Icons.event_busy_outlined,
              onTap: () async {
                final d = await pickDate(context, initial: _end ?? _start.add(const Duration(days: 7)), first: _start);
                setState(() => _end = d);
              },
            ),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              value: _reminder,
              onChanged: (v) => setState(() => _reminder = v),
              title: Text(tr('Remind me at these times'), style: TextStyle(color: c.text)),
            ),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              value: _active,
              onChanged: (v) => setState(() => _active = v),
              title: Text(tr('Currently taking this medicine'), style: TextStyle(color: c.text)),
              subtitle: Text(tr('Turn off to move it to previous medicines'), style: TextStyle(color: c.subtext, fontSize: 12.5)),
            ),
            const SizedBox(height: 10),
            NoticeBox(tr('Only enter the dose your doctor or pharmacist prescribed. Triora does not change your prescription.')),
            PrimaryButton(tr('Save'), icon: Icons.save_outlined, onPressed: _save),
          ]),
        ),
      ),
    );
  }
}

// ===========================================================================
// ALLERGIES
// ===========================================================================
class AllergiesScreen extends StatefulWidget {
  const AllergiesScreen({super.key});
  @override
  State<AllergiesScreen> createState() => _AllergiesScreenState();
}

class _AllergiesScreenState extends State<AllergiesScreen> {
  List<DbRow> _rows = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final r = await Db.all('allergies', orderBy: 'allergen');
    if (mounted) setState(() => _rows = r);
  }

  String _kind(String? k) {
    const m = {'medicine': 'Medicine', 'food': 'Food', 'environment': 'Dust, pollen or animals', 'other': 'Other'};
    return tr(m[k] ?? 'Other');
  }

  String _sev(String? s) {
    const m = {'mild': 'Mild', 'moderate': 'Moderate', 'severe': 'Severe'};
    return tr(m[s] ?? 'Mild');
  }

  Future<void> _edit([DbRow? a]) async {
    final allergen = TextEditingController(text: a?['allergen'] as String? ?? '');
    final reaction = TextEditingController(text: a?['reaction'] as String? ?? '');
    final notes = TextEditingController(text: a?['notes'] as String? ?? '');
    var kind = a?['kind'] as String? ?? 'medicine';
    var sev = a?['severity'] as String? ?? 'mild';
    final saved = await showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      backgroundColor: context.c.card,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(22))),
      builder: (ctx) => StatefulBuilder(builder: (ctx, setS) {
        return Padding(
          padding: EdgeInsets.fromLTRB(20, 20, 20, MediaQuery.of(ctx).viewInsets.bottom + 20),
          child: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(a == null ? tr('Add allergy') : tr('Edit allergy'), style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: ctx.c.text)),
              const SizedBox(height: 14),
              AppField(allergen, tr('Allergic to'), hint: tr('e.g. Penicillin, peanuts'), icon: Icons.warning_amber_rounded),
              FieldLabel(tr('Type')),
              Wrap(spacing: 8, runSpacing: 8, children: [
                for (final k in const ['medicine', 'food', 'environment', 'other']) SelectChip(_kind(k), selected: kind == k, onTap: () => setS(() => kind = k)),
              ]),
              const SizedBox(height: 12),
              AppField(reaction, tr('Reaction'), hint: tr('e.g. rash, swelling, breathing difficulty'), icon: Icons.healing_outlined),
              FieldLabel(tr('Severity')),
              Wrap(spacing: 8, children: [
                for (final s in const ['mild', 'moderate', 'severe']) SelectChip(_sev(s), selected: sev == s, onTap: () => setS(() => sev = s)),
              ]),
              const SizedBox(height: 12),
              AppField(notes, tr('Notes'), maxLines: 2),
              PrimaryButton(tr('Save'), icon: Icons.save_outlined, onPressed: () {
                if (allergen.text.trim().isEmpty) return;
                Navigator.pop(ctx, true);
              }),
            ]),
          ),
        );
      }),
    );
    if (saved != true) return;
    final row = <String, Object?>{
      'allergen': allergen.text.trim(),
      'kind': kind,
      'reaction': reaction.text.trim(),
      'severity': sev,
      'notes': notes.text.trim(),
    };
    if (a == null) {
      await Db.insert('allergies', {...row, 'created': Db.now()});
    } else {
      await Db.update('allergies', row, a['id'] as int);
    }
    Bus.bump();
    _load();
  }

  Future<void> _delete(DbRow a) async {
    final ok = await confirmDialog(context, tr('Remove allergy?'), '${a['allergen']}', okLabel: tr('Remove'), danger: true);
    if (!ok) return;
    await Db.delete('allergies', a['id'] as int);
    Bus.bump();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Allergies')),
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: c.primary,
        foregroundColor: c.onPrimary,
        onPressed: () => _edit(),
        icon: const Icon(Icons.add_rounded),
        label: Text(tr('Add allergy')),
      ),
      body: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 96), children: [
        if (_rows.isEmpty)
          EmptyState(icon: Icons.verified_user_outlined, title: tr('No allergies recorded'), message: tr('Record any medicine, food or other allergies so they are always at hand.')),
        ..._rows.map((a) => TCard(
              onTap: () => _edit(a),
              borderColor: a['severity'] == 'severe' ? Pal.red.withOpacity(0.5) : null,
              child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                IconBadge(Icons.warning_amber_rounded, color: a['severity'] == 'severe' ? Pal.red : Pal.coral, bg: c.warmBg),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('${a['allergen']}', style: TextStyle(fontWeight: FontWeight.w800, color: c.text, fontSize: 15.5)),
                    Text('${_kind(a['kind'] as String?)} · ${_sev(a['severity'] as String?)}', style: TextStyle(color: c.subtext, fontSize: 13)),
                    if ((a['reaction'] ?? '').toString().isNotEmpty)
                      Text('${tr('Reaction')}: ${a['reaction']}', style: TextStyle(color: c.text, fontSize: 13.5)),
                    if ((a['notes'] ?? '').toString().isNotEmpty) Text('${a['notes']}', style: TextStyle(color: c.subtext, fontSize: 13)),
                  ]),
                ),
                IconButton(onPressed: () => _delete(a), icon: Icon(Icons.delete_outline_rounded, color: c.subtext)),
              ]),
            )),
      ]),
    );
  }
}

// ===========================================================================
// APPOINTMENTS
// ===========================================================================
class AppointmentsScreen extends StatefulWidget {
  const AppointmentsScreen({super.key});
  @override
  State<AppointmentsScreen> createState() => _AppointmentsScreenState();
}

class _AppointmentsScreenState extends State<AppointmentsScreen> {
  List<DbRow> _rows = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final r = await Db.all('appointments', orderBy: 'at DESC');
    if (mounted) setState(() => _rows = r);
  }

  Future<void> _edit([DbRow? a]) async {
    await Navigator.of(context).push(MaterialPageRoute(builder: (_) => AppointmentFormScreen(existing: a)));
    _load();
  }

  Future<void> _setStatus(DbRow a, String status) async {
    await Db.update('appointments', {'status': status}, a['id'] as int);
    await _changed();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final now = DateTime.now();
    final upcoming = _rows.where((a) => a['status'] == 'upcoming' && (parseDt(a['at'])?.isAfter(now.subtract(const Duration(hours: 2))) ?? false)).toList()
      ..sort((a, b) => '${a['at']}'.compareTo('${b['at']}'));
    final past = _rows.where((a) => !upcoming.contains(a)).toList();
    Widget card(DbRow a, bool isUpcoming) {
      final at = parseDt(a['at']) ?? now;
      final status = a['status'] as String? ?? 'upcoming';
      final statusText = status == 'completed'
          ? tr('Completed')
          : (status == 'cancelled' ? tr('Cancelled') : (isUpcoming ? tr('Upcoming') : tr('Not marked')));
      return TCard(
        onTap: () => _edit(a),
        margin: const EdgeInsets.only(bottom: 10),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            IconBadge(Icons.event_outlined, color: isUpcoming ? null : c.subtext),
            const SizedBox(width: 12),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('${a['doctor']}', style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 15)),
                if ((a['facility'] ?? '').toString().isNotEmpty) Text('${a['facility']}', style: TextStyle(color: c.subtext, fontSize: 13)),
                Text('${fmtDateTime(at)} · $statusText', style: TextStyle(color: c.primary, fontSize: 13, fontWeight: FontWeight.w600)),
                if ((a['purpose'] ?? '').toString().isNotEmpty) Text('${a['purpose']}', style: TextStyle(color: c.text, fontSize: 13)),
              ]),
            ),
          ]),
          if (status == 'upcoming')
            Row(mainAxisAlignment: MainAxisAlignment.end, children: [
              TextButton(onPressed: () => _setStatus(a, 'cancelled'), child: Text(tr('Cancel appointment'))),
              TextButton(onPressed: () => _setStatus(a, 'completed'), child: Text(tr('Mark completed'))),
            ]),
        ]),
      );
    }

    return Scaffold(
      appBar: tAppBar(context, tr('Doctor appointments')),
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: c.primary,
        foregroundColor: c.onPrimary,
        onPressed: () => _edit(),
        icon: const Icon(Icons.add_rounded),
        label: Text(tr('Add appointment')),
      ),
      body: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 96), children: [
        SectionTitle(tr('Upcoming'), padding: const EdgeInsets.fromLTRB(2, 4, 2, 10)),
        if (upcoming.isEmpty)
          EmptyState(icon: Icons.event_available_outlined, title: tr('No upcoming appointments'), message: tr('Add an appointment to get a reminder before it.')),
        ...upcoming.map((a) => card(a, true)),
        if (past.isNotEmpty) ...[
          SectionTitle(tr('Previous appointments')),
          ...past.map((a) => card(a, false)),
        ],
      ]),
    );
  }
}

class AppointmentFormScreen extends StatefulWidget {
  final DbRow? existing;
  const AppointmentFormScreen({super.key, this.existing});
  @override
  State<AppointmentFormScreen> createState() => _AppointmentFormScreenState();
}

class _AppointmentFormScreenState extends State<AppointmentFormScreen> {
  final _form = GlobalKey<FormState>();
  late final _doctor = TextEditingController(text: widget.existing?['doctor'] as String? ?? '');
  late final _facility = TextEditingController(text: widget.existing?['facility'] as String? ?? '');
  late final _purpose = TextEditingController(text: widget.existing?['purpose'] as String? ?? '');
  late final _notes = TextEditingController(text: widget.existing?['notes'] as String? ?? '');
  late DateTime _at = parseDt(widget.existing?['at']) ?? DateTime.now().add(const Duration(days: 1)).copyWith(hour: 10, minute: 0);
  late bool _reminder = (widget.existing?['reminder'] as int? ?? 1) == 1;

  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    final row = <String, Object?>{
      'doctor': _doctor.text.trim(),
      'facility': _facility.text.trim(),
      'purpose': _purpose.text.trim(),
      'notes': _notes.text.trim(),
      'at': _at.toIso8601String(),
      'reminder': _reminder ? 1 : 0,
    };
    if (widget.existing == null) {
      await Db.insert('appointments', {...row, 'status': 'upcoming', 'created': Db.now()});
      if (_reminder) await Notif.requestPermission();
    } else {
      await Db.update('appointments', row, widget.existing!['id'] as int);
    }
    await _changed();
    if (mounted) Navigator.of(context).pop();
  }

  Future<void> _delete() async {
    final ok = await confirmDialog(context, tr('Delete appointment?'), '${widget.existing!['doctor']}', okLabel: tr('Delete'), danger: true);
    if (!ok) return;
    await Db.delete('appointments', widget.existing!['id'] as int);
    await _changed();
    if (mounted) Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, widget.existing == null ? tr('Add appointment') : tr('Edit appointment'), actions: [
        if (widget.existing != null) IconButton(tooltip: tr('Delete'), icon: const Icon(Icons.delete_outline_rounded), onPressed: _delete),
      ]),
      body: SafeArea(
        child: Form(
          key: _form,
          child: ListView(padding: const EdgeInsets.all(20), children: [
            AppField(_doctor, tr('Doctor name'), icon: Icons.person_outline_rounded, validator: requiredField),
            AppField(_facility, tr('Hospital or clinic'), icon: Icons.local_hospital_outlined),
            AppField(_purpose, tr('Purpose'), hint: tr('e.g. follow-up, blood test review'), icon: Icons.notes_rounded),
            PickerField(
              label: tr('Date'),
              value: fmtDate(_at),
              icon: Icons.event_outlined,
              onTap: () async {
                final d = await pickDate(context, initial: _at, first: DateTime(2000));
                if (d != null) setState(() => _at = DateTime(d.year, d.month, d.day, _at.hour, _at.minute));
              },
            ),
            PickerField(
              label: tr('Time'),
              value: fmtTime(_at),
              icon: Icons.schedule_rounded,
              onTap: () async {
                final t = await pickTime(context, initial: TimeOfDay(hour: _at.hour, minute: _at.minute));
                if (t != null) setState(() => _at = DateTime(_at.year, _at.month, _at.day, t.hour, t.minute));
              },
            ),
            SwitchListTile(
              contentPadding: EdgeInsets.zero,
              value: _reminder,
              onChanged: (v) => setState(() => _reminder = v),
              title: Text(tr('Remind me before the appointment'), style: TextStyle(color: c.text)),
              subtitle: Text('${AppState.I.apptLeadMinutes} ${tr('minutes before')}', style: TextStyle(color: c.subtext, fontSize: 12.5)),
            ),
            AppField(_notes, tr('Notes'), maxLines: 3),
            PrimaryButton(tr('Save'), icon: Icons.save_outlined, onPressed: _save),
          ]),
        ),
      ),
    );
  }
}

// ===========================================================================
// HEALTH READINGS (vitals)
// ===========================================================================
class _VitalKind {
  final String key;
  final String unit;
  final IconData icon;
  final String hint;
  const _VitalKind(this.key, this.unit, this.icon, this.hint);
}

const _vitalKinds = [
  _VitalKind('Blood pressure', 'mmHg', Icons.favorite_border_rounded, '120/80'),
  _VitalKind('Blood sugar', 'mg/dL', Icons.water_drop_outlined, '110'),
  _VitalKind('Weight', 'kg', Icons.monitor_weight_outlined, '65'),
  _VitalKind('Pulse', 'bpm', Icons.monitor_heart_outlined, '72'),
  _VitalKind('Temperature', '°C', Icons.thermostat_outlined, '37.0'),
  _VitalKind('SpO2', '%', Icons.air_outlined, '98'),
];

class VitalsScreen extends StatefulWidget {
  const VitalsScreen({super.key});
  @override
  State<VitalsScreen> createState() => _VitalsScreenState();
}

class _VitalsScreenState extends State<VitalsScreen> {
  List<DbRow> _rows = [];
  String _filter = 'all';

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final r = await Db.all('vitals', orderBy: 'recorded DESC');
    if (mounted) setState(() => _rows = r);
  }

  Future<void> _add() async {
    var kind = _vitalKinds.first;
    final value = TextEditingController();
    final note = TextEditingController();
    String? error;
    final ok = await showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      backgroundColor: context.c.card,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(22))),
      builder: (ctx) => StatefulBuilder(builder: (ctx, setS) {
        return Padding(
          padding: EdgeInsets.fromLTRB(20, 20, 20, MediaQuery.of(ctx).viewInsets.bottom + 20),
          child: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr('Add reading'), style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: ctx.c.text)),
              const SizedBox(height: 14),
              Wrap(spacing: 8, runSpacing: 8, children: [
                for (final k in _vitalKinds) SelectChip(tr(k.key), selected: kind.key == k.key, onTap: () => setS(() => kind = k)),
              ]),
              const SizedBox(height: 14),
              AppField(value, '${tr(kind.key)} (${kind.unit})',
                  hint: kind.hint, icon: kind.icon, keyboard: kind.key == 'Blood pressure' ? TextInputType.text : const TextInputType.numberWithOptions(decimal: true)),
              AppField(note, tr('Note (optional)'), hint: tr('e.g. fasting, after exercise')),
              if (error != null) NoticeBox(error!, danger: true),
              PrimaryButton(tr('Save'), icon: Icons.save_outlined, onPressed: () {
                final v = value.text.trim();
                final valid = kind.key == 'Blood pressure'
                    ? RegExp(r'^\d{2,3}\s*/\s*\d{2,3}$').hasMatch(v)
                    : double.tryParse(v.replaceAll(',', '.')) != null;
                if (!valid) {
                  setS(() => error = kind.key == 'Blood pressure' ? tr('Enter as systolic/diastolic, e.g. 120/80') : tr('Enter a valid number'));
                  return;
                }
                Navigator.pop(ctx, true);
              }),
            ]),
          ),
        );
      }),
    );
    if (ok != true) return;
    await Db.insert('vitals', {
      'kind': kind.key,
      'value': value.text.trim().replaceAll(' ', ''),
      'unit': kind.unit,
      'note': note.text.trim(),
      'recorded': Db.now(),
    });
    Bus.bump();
    _load();
  }

  String? _hint(DbRow r) {
    final v = '${r['value']}';
    if (r['kind'] == 'Blood pressure') {
      final p = v.split('/');
      final s = int.tryParse(p.first) ?? 0;
      final d = p.length > 1 ? (int.tryParse(p[1]) ?? 0) : 0;
      if (s >= 180 || d >= 120) return tr('Very high - seek medical care promptly, urgently if you have symptoms.');
      if (s >= 140 || d >= 90) return tr('Higher than the usual target - discuss with your doctor.');
    }
    if (r['kind'] == 'SpO2' && (double.tryParse(v) ?? 100) < 92) return tr('Low oxygen level - seek medical advice.');
    if (r['kind'] == 'Temperature' && (double.tryParse(v) ?? 0) >= 38) return tr('Fever range.');
    return null;
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final rows = _filter == 'all' ? _rows : _rows.where((r) => r['kind'] == _filter).toList();
    return Scaffold(
      appBar: tAppBar(context, tr('Health readings')),
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: c.primary,
        foregroundColor: c.onPrimary,
        onPressed: _add,
        icon: const Icon(Icons.add_rounded),
        label: Text(tr('Add reading')),
      ),
      body: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 96), children: [
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(children: [
            SelectChip(tr('All'), selected: _filter == 'all', onTap: () => setState(() => _filter = 'all')),
            for (final k in _vitalKinds) ...[
              const SizedBox(width: 8),
              SelectChip(tr(k.key), selected: _filter == k.key, onTap: () => setState(() => _filter = k.key)),
            ],
          ]),
        ),
        const SizedBox(height: 12),
        if (rows.isEmpty) EmptyState(icon: Icons.show_chart_rounded, title: tr('No readings yet'), message: tr('Record blood pressure, sugar, weight and more to track them over time.')),
        ...rows.map((r) {
          final kind = _vitalKinds.firstWhere((k) => k.key == r['kind'], orElse: () => _vitalKinds.first);
          final hint = _hint(r);
          return TCard(
            margin: const EdgeInsets.only(bottom: 10),
            child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
              IconBadge(kind.icon, size: 40),
              const SizedBox(width: 12),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(tr('${r['kind']}'), style: TextStyle(color: c.subtext, fontSize: 12.5)),
                  Text('${r['value']} ${r['unit'] ?? ''}', style: TextStyle(color: c.text, fontSize: 18, fontWeight: FontWeight.w800)),
                  Text(fmtIso(r['recorded'], withTime: true) + ((r['note'] ?? '').toString().isEmpty ? '' : ' · ${r['note']}'),
                      style: TextStyle(color: c.subtext, fontSize: 12.5)),
                  if (hint != null) Text(hint, style: const TextStyle(color: Pal.coral, fontSize: 12.5, fontWeight: FontWeight.w600)),
                ]),
              ),
              IconButton(
                onPressed: () async {
                  final ok = await confirmDialog(context, tr('Delete reading?'), '${r['value']} ${r['unit'] ?? ''}', okLabel: tr('Delete'), danger: true);
                  if (!ok) return;
                  await Db.delete('vitals', r['id'] as int);
                  Bus.bump();
                  _load();
                },
                icon: Icon(Icons.delete_outline_rounded, color: c.subtext),
              ),
            ]),
          );
        }),
      ]),
    );
  }
}

// ===========================================================================
// EMERGENCY CONTACTS
// ===========================================================================
class ContactsScreen extends StatefulWidget {
  const ContactsScreen({super.key});
  @override
  State<ContactsScreen> createState() => _ContactsScreenState();
}

class _ContactsScreenState extends State<ContactsScreen> {
  List<DbRow> _rows = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final r = await Db.all('contacts', orderBy: 'id');
    if (mounted) setState(() => _rows = r);
  }

  Future<void> _edit([DbRow? x]) async {
    final name = TextEditingController(text: x?['name'] as String? ?? '');
    final rel = TextEditingController(text: x?['relation'] as String? ?? '');
    final phone = TextEditingController(text: x?['phone'] as String? ?? '');
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: ctx.c.card,
        title: Text(x == null ? tr('Add emergency contact') : tr('Edit contact'), style: TextStyle(color: ctx.c.text)),
        content: SingleChildScrollView(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            AppField(name, tr('Name'), icon: Icons.person_outline_rounded),
            AppField(rel, tr('Relationship'), hint: tr('e.g. Father, Friend'), icon: Icons.family_restroom_outlined),
            AppField(phone, tr('Phone'), icon: Icons.phone_outlined, keyboard: TextInputType.phone),
          ]),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(tr('Cancel'))),
          FilledButton(
            onPressed: () {
              if (name.text.trim().isEmpty || phone.text.trim().isEmpty) return;
              Navigator.pop(ctx, true);
            },
            child: Text(tr('Save')),
          ),
        ],
      ),
    );
    if (ok != true) return;
    final row = <String, Object?>{'name': name.text.trim(), 'relation': rel.text.trim(), 'phone': phone.text.trim()};
    if (x == null) {
      await Db.insert('contacts', {...row, 'created': Db.now()});
    } else {
      await Db.update('contacts', row, x['id'] as int);
    }
    Bus.bump();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Emergency contacts')),
      floatingActionButton: FloatingActionButton.extended(
        backgroundColor: c.primary,
        foregroundColor: c.onPrimary,
        onPressed: () => _edit(),
        icon: const Icon(Icons.add_rounded),
        label: Text(tr('Add contact')),
      ),
      body: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 96), children: [
        NoticeBox(tr('National emergency number: 112. Ambulance: 108.'), danger: true, icon: Icons.emergency_outlined),
        if (_rows.isEmpty)
          EmptyState(icon: Icons.contact_phone_outlined, title: tr('No emergency contacts'), message: tr('Add someone who should be contacted in an emergency.')),
        ..._rows.asMap().entries.map((e) => ListRowCard(
              icon: Icons.contact_phone_outlined,
              title: '${e.value['name']}${e.key == 0 ? ' · ${tr('Primary')}' : ''}',
              subtitle: '${e.value['relation'] ?? ''}  ${e.value['phone']}'.trim(),
              iconColor: Pal.red,
              iconBg: c.dangerBg,
              onTap: () => _edit(e.value),
              trailing: IconButton(
                icon: Icon(Icons.delete_outline_rounded, color: c.subtext),
                onPressed: () async {
                  final ok = await confirmDialog(context, tr('Remove contact?'), '${e.value['name']}', okLabel: tr('Remove'), danger: true);
                  if (!ok) return;
                  await Db.delete('contacts', e.value['id'] as int);
                  Bus.bump();
                  _load();
                },
              ),
            )),
      ]),
    );
  }
}
