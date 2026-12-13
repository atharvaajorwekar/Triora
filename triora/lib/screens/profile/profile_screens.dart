import 'dart:io';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/notifications.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../services/meds.dart';
import '../../widgets/common.dart';
import '../auth.dart';

// ===========================================================================
// PERSONAL DETAILS
// ===========================================================================
class PersonalDetailsScreen extends StatefulWidget {
  const PersonalDetailsScreen({super.key});
  @override
  State<PersonalDetailsScreen> createState() => _PersonalDetailsScreenState();
}

class _PersonalDetailsScreenState extends State<PersonalDetailsScreen> {
  final _form = GlobalKey<FormState>();
  final Map<String, dynamic> _p = Map<String, dynamic>.from(AppState.I.profile);
  late final _name = TextEditingController(text: '${_p['name'] ?? ''}');
  late final _phone = TextEditingController(text: '${_p['phone'] ?? ''}');
  late final _email = TextEditingController(text: '${_p['email'] ?? ''}');
  late final _address = TextEditingController(text: '${_p['address'] ?? ''}');
  late final _height = TextEditingController(text: '${_p['height'] ?? ''}');
  late final _weight = TextEditingController(text: '${_p['weight'] ?? ''}');
  late final _other = TextEditingController(text: '${_p['other'] ?? ''}');
  late DateTime? _dob = parseDt(_p['dob']);
  late String? _sex = _p['sex'] as String?;
  late String? _blood = _p['blood'] as String?;
  late String? _photo = _p['photo'] as String?;

  Future<void> _pickPhoto() async {
    try {
      final res = await FilePicker.platform.pickFiles(type: FileType.image);
      final path = res?.files.single.path;
      if (path == null) return;
      final dest = await Db.importFile(path, 'photos');
      setState(() => _photo = dest);
    } catch (e) {
      if (mounted) showSnack(context, '$e', error: true);
    }
  }

  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    final np = Map<String, dynamic>.from(_p)
      ..['name'] = _name.text.trim()
      ..['phone'] = _phone.text.trim()
      ..['email'] = _email.text.trim()
      ..['address'] = _address.text.trim()
      ..['height'] = _height.text.trim()
      ..['weight'] = _weight.text.trim()
      ..['other'] = _other.text.trim()
      ..['dob'] = _dob?.toIso8601String()
      ..['sex'] = _sex
      ..['blood'] = _blood
      ..['photo'] = _photo;
    await AppState.I.saveProfile(np);
    Bus.bump();
    if (mounted) {
      showSnack(context, tr('Saved'));
      Navigator.of(context).pop();
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final hasPhoto = _photo != null && File(_photo!).existsSync();
    return Scaffold(
      appBar: tAppBar(context, tr('Personal details')),
      body: SafeArea(
        child: Form(
          key: _form,
          child: ListView(padding: const EdgeInsets.all(20), children: [
            Center(
              child: Stack(children: [
                CircleAvatar(
                  radius: 46,
                  backgroundColor: c.mint,
                  backgroundImage: hasPhoto ? FileImage(File(_photo!)) : null,
                  child: hasPhoto ? null : Text(initialsOf(_name.text.isEmpty ? 'T' : _name.text), style: TextStyle(fontSize: 28, color: c.primary, fontWeight: FontWeight.w800)),
                ),
                Positioned(
                  right: 0,
                  bottom: 0,
                  child: Material(
                    color: c.primary,
                    shape: const CircleBorder(),
                    child: IconButton(
                      tooltip: tr('Change photo'),
                      icon: Icon(Icons.photo_camera_outlined, color: c.onPrimary, size: 20),
                      onPressed: _pickPhoto,
                    ),
                  ),
                ),
              ]),
            ),
            if (hasPhoto)
              Center(child: TextButton(onPressed: () => setState(() => _photo = null), child: Text(tr('Remove photo')))),
            const SizedBox(height: 16),
            SectionTitle(tr('Basic information'), padding: const EdgeInsets.fromLTRB(2, 0, 2, 10)),
            AppField(_name, tr('Full name'), icon: Icons.person_outline_rounded, validator: requiredField),
            PickerField(
              label: tr('Date of birth'),
              value: _dob == null ? '' : '${fmtDate(_dob!)}  (${ageYears(_dob!.toIso8601String())} ${tr('years')})',
              icon: Icons.cake_outlined,
              onTap: () async {
                final d = await pickDate(context, initial: _dob ?? DateTime(1995), last: DateTime.now());
                if (d != null) setState(() => _dob = d);
              },
            ),
            FieldLabel(tr('Sex (used only where clinically relevant)')),
            ChoiceRow(
              values: const ['male', 'female', 'other'],
              labels: [tr('Male'), tr('Female'), tr('Other')],
              selected: _sex,
              onChanged: (v) => setState(() => _sex = v),
            ),
            SectionTitle(tr('Contact')),
            AppField(_phone, tr('Phone'), icon: Icons.phone_outlined, keyboard: TextInputType.phone),
            AppField(_email, tr('Email'), icon: Icons.mail_outline_rounded, keyboard: TextInputType.emailAddress),
            AppField(_address, tr('Address'), icon: Icons.home_outlined, maxLines: 2),
            SectionTitle(tr('Health information')),
            FieldLabel(tr('Blood group')),
            ChoiceRow(
              values: const ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
              labels: const ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
              selected: _blood,
              onChanged: (v) => setState(() => _blood = _blood == v ? null : v),
            ),
            Row(children: [
              Expanded(child: AppField(_height, tr('Height (cm)'), keyboard: const TextInputType.numberWithOptions(decimal: true), validator: optionalNumber)),
              const SizedBox(width: 10),
              Expanded(child: AppField(_weight, tr('Weight (kg)'), keyboard: const TextInputType.numberWithOptions(decimal: true), validator: optionalNumber)),
            ]),
            AppField(_other, tr('Other relevant health information'), hint: tr('e.g. vegetarian, smoker, pregnant'), maxLines: 3),
            const SizedBox(height: 6),
            PrimaryButton(tr('Save'), icon: Icons.save_outlined, onPressed: _save),
          ]),
        ),
      ),
    );
  }
}

// ===========================================================================
// MEDICAL HISTORY
// ===========================================================================
const historySections = ['conditions', 'illnesses', 'surgeries', 'family', 'hospital', 'other'];

String historyLabel(String s) {
  const m = {
    'conditions': 'Existing medical conditions',
    'illnesses': 'Previous illnesses',
    'surgeries': 'Previous surgeries',
    'family': 'Family medical history',
    'hospital': 'Hospitalisation history',
    'other': 'Other relevant health information',
  };
  return tr(m[s] ?? s);
}

IconData historyIcon(String s) {
  switch (s) {
    case 'conditions':
      return Icons.assignment_ind_outlined;
    case 'illnesses':
      return Icons.sick_outlined;
    case 'surgeries':
      return Icons.healing_outlined;
    case 'family':
      return Icons.family_restroom_outlined;
    case 'hospital':
      return Icons.local_hospital_outlined;
    default:
      return Icons.notes_rounded;
  }
}

class MedicalHistoryScreen extends StatefulWidget {
  const MedicalHistoryScreen({super.key});
  @override
  State<MedicalHistoryScreen> createState() => _MedicalHistoryScreenState();
}

class _MedicalHistoryScreenState extends State<MedicalHistoryScreen> {
  List<DbRow> _rows = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final r = await Db.all('history', orderBy: 'created DESC');
    if (mounted) setState(() => _rows = r);
  }

  Future<void> _edit(String section, [DbRow? x]) async {
    final title = TextEditingController(text: x?['title'] as String? ?? '');
    final year = TextEditingController(text: x?['year'] as String? ?? '');
    final details = TextEditingController(text: x?['details'] as String? ?? '');
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: ctx.c.card,
        title: Text(historyLabel(section), style: TextStyle(color: ctx.c.text, fontSize: 17)),
        content: SingleChildScrollView(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            AppField(title, section == 'family' ? tr('Condition and family member') : tr('Name'),
                hint: section == 'family' ? tr('e.g. Diabetes - mother') : tr('e.g. Asthma')),
            AppField(year, tr('Year or since when (optional)'), keyboard: TextInputType.text),
            AppField(details, tr('Details (optional)'), maxLines: 3),
          ]),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(tr('Cancel'))),
          FilledButton(
            onPressed: () {
              if (title.text.trim().isEmpty) return;
              Navigator.pop(ctx, true);
            },
            child: Text(tr('Save')),
          ),
        ],
      ),
    );
    if (ok != true) return;
    final row = <String, Object?>{'section': section, 'title': title.text.trim(), 'year': year.text.trim(), 'details': details.text.trim()};
    if (x == null) {
      await Db.insert('history', {...row, 'created': Db.now()});
    } else {
      await Db.update('history', row, x['id'] as int);
    }
    Bus.bump();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Medical history')),
      body: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 28), children: [
        for (final s in historySections) ...[
          TCard(
            padding: const EdgeInsets.fromLTRB(14, 6, 6, 6),
            child: ExpansionTile(
              tilePadding: EdgeInsets.zero,
              shape: const Border(),
              collapsedShape: const Border(),
              initiallyExpanded: _rows.any((r) => r['section'] == s),
              leading: IconBadge(historyIcon(s), size: 38),
              title: Text(historyLabel(s), style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 15)),
              subtitle: Text('${_rows.where((r) => r['section'] == s).length} ${tr('entries')}', style: TextStyle(color: c.subtext, fontSize: 12.5)),
              children: [
                for (final r in _rows.where((r) => r['section'] == s))
                  ListTile(
                    contentPadding: const EdgeInsets.only(left: 4),
                    title: Text('${r['title']}', style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                    subtitle: Text(
                        [if ((r['year'] ?? '').toString().isNotEmpty) '${r['year']}', if ((r['details'] ?? '').toString().isNotEmpty) '${r['details']}'].join(' · '),
                        style: TextStyle(color: c.subtext)),
                    onTap: () => _edit(s, r),
                    trailing: IconButton(
                      icon: Icon(Icons.delete_outline_rounded, color: c.subtext),
                      onPressed: () async {
                        final ok = await confirmDialog(context, tr('Remove entry?'), '${r['title']}', okLabel: tr('Remove'), danger: true);
                        if (!ok) return;
                        await Db.delete('history', r['id'] as int);
                        Bus.bump();
                        _load();
                      },
                    ),
                  ),
                Align(
                  alignment: Alignment.centerLeft,
                  child: TextButton.icon(onPressed: () => _edit(s), icon: const Icon(Icons.add_rounded), label: Text(tr('Add entry'))),
                ),
              ],
            ),
          ),
        ],
      ]),
    );
  }
}

// ===========================================================================
// ACTIVITY
// ===========================================================================
class ActivityScreen extends StatefulWidget {
  const ActivityScreen({super.key});
  @override
  State<ActivityScreen> createState() => _ActivityScreenState();
}

class _ActivityScreenState extends State<ActivityScreen> {
  Map<String, int> _w = {}, _m = {};
  int _assess = 0, _docs = 0, _reports = 0, _readings = 0, _apptUp = 0, _apptDone = 0, _follow = 0;
  List<DbRow> _recent = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final w = await MedService.adherence(7);
    final m = await MedService.adherence(30);
    final now = DateTime.now().toIso8601String();
    final a = await Db.count('assessments');
    final d = await Db.count('documents');
    final r = await Db.count('reports');
    final v = await Db.count('vitals');
    final au = await Db.count('appointments', where: "status = 'upcoming' AND at >= ?", args: [now]);
    final ad = await Db.count('appointments', where: "status = 'completed'");
    final f = await Db.count('followups', where: "status = 'done'");
    final recent = await Db.all('audit', orderBy: 'id DESC', limit: 15);
    if (!mounted) return;
    setState(() {
      _w = w;
      _m = m;
      _assess = a;
      _docs = d;
      _reports = r;
      _readings = v;
      _apptUp = au;
      _apptDone = ad;
      _follow = f;
      _recent = recent;
    });
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    Widget grid(List<Widget> items) {
      final rows = <Widget>[];
      for (var i = 0; i < items.length; i += 2) {
        rows.add(Padding(
          padding: const EdgeInsets.only(bottom: 8),
          child: IntrinsicHeight(
            child: Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Expanded(child: items[i]),
              const SizedBox(width: 8),
              Expanded(child: i + 1 < items.length ? items[i + 1] : const SizedBox.shrink()),
            ]),
          ),
        ));
      }
      return Column(children: rows);
    }

    return Scaffold(
      appBar: tAppBar(context, tr('My Activity & Reports')),
      body: ListView(padding: const EdgeInsets.fromLTRB(18, 6, 18, 28), children: [
        SectionTitle(tr('Medicines'), padding: const EdgeInsets.fromLTRB(2, 4, 2, 10)),
        grid([
          MetricTile(label: tr('Doses taken (7 days)'), value: '${_w['taken'] ?? 0}', icon: Icons.check_circle_outline_rounded),
          MetricTile(label: tr('Doses missed (7 days)'), value: '${_w['missed'] ?? 0}', icon: Icons.cancel_outlined, color: Pal.pink),
          MetricTile(label: tr('Doses taken (30 days)'), value: '${_m['taken'] ?? 0}', icon: Icons.check_circle_outline_rounded),
          MetricTile(label: tr('Doses missed (30 days)'), value: '${_m['missed'] ?? 0}', icon: Icons.cancel_outlined, color: Pal.pink),
        ]),
        SectionTitle(tr('Appointments and follow-ups')),
        grid([
          MetricTile(label: tr('Upcoming appointments'), value: '$_apptUp', icon: Icons.event_outlined),
          MetricTile(label: tr('Completed appointments'), value: '$_apptDone', icon: Icons.event_available_outlined),
          MetricTile(label: tr('Completed follow-ups'), value: '$_follow', icon: Icons.event_repeat_outlined),
          MetricTile(label: tr('Health readings'), value: '$_readings', icon: Icons.show_chart_rounded),
        ]),
        SectionTitle(tr('Records')),
        grid([
          MetricTile(label: tr('Assessments'), value: '$_assess', icon: Icons.monitor_heart_outlined),
          MetricTile(label: tr('Documents'), value: '$_docs', icon: Icons.description_outlined),
          MetricTile(label: tr('Reports'), value: '$_reports', icon: Icons.picture_as_pdf_outlined, color: Pal.coral),
        ]),
        SectionTitle(tr('Recent app activity')),
        if (_recent.isEmpty) Text(tr('No activity yet'), style: TextStyle(color: c.subtext)),
        if (_recent.isNotEmpty)
          TCard(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
            child: Column(children: [
              for (final a in _recent)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  dense: true,
                  leading: Icon(Icons.bolt_outlined, color: c.accent),
                  title: Text(tr('${a['action']}'), style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                  subtitle: Text(fmtIso(a['created'], withTime: true), style: TextStyle(color: c.subtext, fontSize: 12)),
                ),
            ]),
          ),
      ]),
    );
  }
}

// ===========================================================================
// APPEARANCE
// ===========================================================================
class AppearanceScreen extends StatelessWidget {
  const AppearanceScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: AppState.I,
      builder: (context, _) {
        final c = context.c;
        final s = AppState.I;
        return Scaffold(
          appBar: tAppBar(context, tr('Appearance')),
          body: ListView(padding: const EdgeInsets.all(18), children: [
            SectionTitle(tr('Theme'), padding: const EdgeInsets.fromLTRB(2, 0, 2, 10)),
            for (final m in const [ThemeMode.light, ThemeMode.dark, ThemeMode.system])
              OptionTile(
                label: m == ThemeMode.light ? tr('Light') : (m == ThemeMode.dark ? tr('Dark') : tr('Follow phone setting')),
                selected: s.themeMode == m,
                onTap: () => s.setTheme(m),
              ),
            SectionTitle(tr('Text size')),
            TCard(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(children: [
                  Text('A', style: TextStyle(fontSize: 14, color: c.text)),
                  Expanded(
                    child: Slider(
                      value: s.textScale,
                      min: 0.85,
                      max: 1.4,
                      divisions: 11,
                      label: '${(s.textScale * 100).round()}%',
                      onChanged: (v) => s.setTextScale(double.parse(v.toStringAsFixed(2))),
                    ),
                  ),
                  Text('A', style: TextStyle(fontSize: 24, color: c.text, fontWeight: FontWeight.w700)),
                ]),
                Text('${tr('Current size')}: ${(s.textScale * 100).round()}%', style: TextStyle(color: c.subtext)),
                const SizedBox(height: 10),
                Text(tr('This is how text will look across Triora.'), style: TextStyle(color: c.text, fontSize: 15)),
                Align(
                  alignment: Alignment.centerRight,
                  child: TextButton(onPressed: () => s.setTextScale(1.0), child: Text(tr('Reset to default'))),
                ),
              ]),
            ),
          ]),
        );
      },
    );
  }
}

// ===========================================================================
// LANGUAGE
// ===========================================================================
class LanguageScreen extends StatelessWidget {
  const LanguageScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final s = AppState.I;
    return Scaffold(
      appBar: tAppBar(context, tr('Language')),
      body: ListView(padding: const EdgeInsets.all(18), children: [
        Text(tr('Choose the language for the whole app.'), style: TextStyle(color: context.c.subtext)),
        const SizedBox(height: 14),
        for (final e in languages.entries)
          OptionTile(
            label: e.value,
            selected: s.lang == e.key,
            onTap: () {
              if (s.lang == e.key) return;
              s.tab = 4;
              s.setLang(e.key);
              Notif.rescheduleAll();
            },
          ),
      ]),
    );
  }
}

// ===========================================================================
// NOTIFICATIONS
// ===========================================================================
class NotificationSettingsScreen extends StatelessWidget {
  const NotificationSettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: AppState.I,
      builder: (context, _) {
        final c = context.c;
        final s = AppState.I;
        Future<void> apply({bool? med, bool? appt, int? lead}) async {
          await s.setReminderPrefs(med: med, appt: appt, lead: lead);
          if (med == true || appt == true) await Notif.requestPermission();
          await Notif.rescheduleAll();
        }

        return Scaffold(
          appBar: tAppBar(context, tr('Notifications')),
          body: ListView(padding: const EdgeInsets.all(18), children: [
            TCard(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
              child: Column(children: [
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  value: s.medReminders,
                  onChanged: (v) => apply(med: v),
                  title: Text(tr('Medicine reminders'), style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                  subtitle: Text(tr('Notify me at each scheduled dose time'), style: TextStyle(color: c.subtext)),
                ),
                Divider(color: c.border),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  value: s.apptReminders,
                  onChanged: (v) => apply(appt: v),
                  title: Text(tr('Appointment reminders'), style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                  subtitle: Text(tr('Notify me before doctor appointments'), style: TextStyle(color: c.subtext)),
                ),
              ]),
            ),
            SectionTitle(tr('Remind me before appointments')),
            Wrap(spacing: 8, runSpacing: 8, children: [
              for (final m in const [30, 60, 120, 1440])
                SelectChip(
                  m == 1440 ? tr('1 day') : (m >= 60 ? '${m ~/ 60} ${tr('hour(s)')}' : '$m ${tr('minutes')}'),
                  selected: s.apptLeadMinutes == m,
                  onTap: () => apply(lead: m),
                ),
            ]),
            const SizedBox(height: 16),
            NoticeBox(tr('Reminders work offline. If they do not appear, allow notifications for Triora in your phone settings and turn off battery optimisation for the app.')),
          ]),
        );
      },
    );
  }
}

// ===========================================================================
// SECURITY
// ===========================================================================
class SecurityScreen extends StatelessWidget {
  const SecurityScreen({super.key});

  Future<void> _changePin(BuildContext context) async {
    final cur = TextEditingController();
    final n1 = TextEditingController();
    final n2 = TextEditingController();
    String? err;
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(builder: (ctx, setD) {
        return AlertDialog(
          backgroundColor: ctx.c.card,
          title: Text(tr('Change PIN'), style: TextStyle(color: ctx.c.text)),
          content: SingleChildScrollView(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              pinField(ctx, cur, tr('Current PIN')),
              pinField(ctx, n1, tr('New PIN (4-6 digits)')),
              pinField(ctx, n2, tr('Confirm PIN')),
              if (err != null) NoticeBox(err!, danger: true),
            ]),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(tr('Cancel'))),
            FilledButton(
              onPressed: () async {
                if (!await AppState.I.checkPin(cur.text.trim())) {
                  setD(() => err = tr('Current PIN is not correct'));
                } else if (n1.text.trim().length < 4) {
                  setD(() => err = tr('PIN must be 4 to 6 digits'));
                } else if (n1.text.trim() != n2.text.trim()) {
                  setD(() => err = tr('PINs do not match'));
                } else {
                  Navigator.pop(ctx, true);
                }
              },
              child: Text(tr('Save')),
            ),
          ],
        );
      }),
    );
    if (ok != true) return;
    await AppState.I.changePin(n1.text.trim());
    if (context.mounted) showSnack(context, tr('PIN changed'));
  }

  Future<void> _newRecovery(BuildContext context) async {
    final ok = await confirmDialog(context, tr('Create a new recovery code?'), tr('Your old recovery code will stop working.'));
    if (!ok) return;
    final code = await AppState.I.regenerateRecoveryCode();
    if (context.mounted) await showRecoveryCode(context, code);
  }

  Future<void> _logout(BuildContext context) async {
    final ok = await confirmDialog(context, tr('Log out?'), tr('You will need your PIN to open Triora again. Your data stays on this device.'),
        okLabel: tr('Log out'));
    if (!ok || !context.mounted) return;
    Navigator.of(context).popUntil((r) => r.isFirst);
    // Reminders belong to the signed-in account; clear them before switching user.
    await Notif.cancelAll();
    await AppState.I.logout();
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: AppState.I,
      builder: (context, _) {
        final c = context.c;
        final s = AppState.I;
        return Scaffold(
          appBar: tAppBar(context, tr('Security')),
          body: ListView(padding: const EdgeInsets.all(18), children: [
            ListRowCard(icon: Icons.pin_outlined, title: tr('Change PIN'), subtitle: tr('Update the PIN used to open Triora'), onTap: () => _changePin(context)),
            ListRowCard(icon: Icons.key_outlined, title: tr('New recovery code'), subtitle: tr('Create a new code for resetting a forgotten PIN'), onTap: () => _newRecovery(context)),
            SectionTitle(tr('Authentication settings')),
            TCard(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
              child: Column(children: [
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  value: s.lockOnOpen,
                  onChanged: (v) => s.setLockOnOpen(v),
                  title: Text(tr('Ask for PIN every time the app opens'), style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                  subtitle: Text(tr('When off, you stay signed in until you log out.'), style: TextStyle(color: c.subtext)),
                ),
                if (s.lockOnOpen) ...[
                  Divider(color: c.border),
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 8),
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(tr('Lock after the app is in the background for'), style: TextStyle(color: c.text)),
                      const SizedBox(height: 8),
                      Wrap(spacing: 8, children: [
                        for (final m in const [0, 2, 5, 15])
                          SelectChip(m == 0 ? tr('Immediately') : '$m ${tr('minutes')}', selected: s.autoLockMinutes == m, onTap: () => s.setAutoLock(m)),
                      ]),
                    ]),
                  ),
                ],
              ]),
            ),
            const SizedBox(height: 18),
            PrimaryButton(tr('Log out'), icon: Icons.logout_rounded, color: Pal.red, onPressed: () => _logout(context)),
          ]),
        );
      },
    );
  }
}

// ===========================================================================
// PRIVACY & DATA
// ===========================================================================
class PrivacyScreen extends StatelessWidget {
  const PrivacyScreen({super.key});

  Future<void> _wipe(BuildContext context) async {
    final ok = await confirmDialog(
      context,
      tr('Delete my account and data?'),
      tr('This permanently deletes your account, profile, records, documents, reports and reminders from this device. Other accounts on this device are not affected. This cannot be undone.'),
      okLabel: tr('Delete my account'),
      danger: true,
    );
    if (!ok || !context.mounted) return;
    final pin = TextEditingController();
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: ctx.c.card,
        title: Text(tr('Enter your PIN to confirm'), style: TextStyle(color: ctx.c.text)),
        content: pinField(ctx, pin, tr('PIN')),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: Text(tr('Cancel'))),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: Pal.red),
            onPressed: () async {
              final ok = await AppState.I.checkPin(pin.text.trim());
              if (ctx.mounted) Navigator.pop(ctx, ok);
            },
            child: Text(tr('Delete my account')),
          ),
        ],
      ),
    );
    if (confirmed != true) {
      if (context.mounted && confirmed == false) showSnack(context, tr('Not deleted'), error: true);
      return;
    }
    if (!context.mounted) return;
    Navigator.of(context).popUntil((r) => r.isFirst);
    await Notif.cancelAll();
    await AppState.I.wipeEverything();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Privacy & Data')),
      body: ListView(padding: const EdgeInsets.all(18), children: [
        TCard(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(children: [
              const Icon(Icons.lock_outline_rounded, color: Pal.deepTeal),
              const SizedBox(width: 8),
              Expanded(child: Text(tr('Local data protection'), style: TextStyle(fontWeight: FontWeight.w800, color: c.text, fontSize: 16))),
            ]),
            const SizedBox(height: 8),
            Bullets([
              tr('All data is stored only in Triora’s private storage on this phone. Nothing is uploaded or sent anywhere.'),
              tr('Opening the app requires your PIN after logout, or every time if you turn that on in Security.'),
              tr('Your PIN is never stored - only a salted, hashed version is kept.'),
              tr('Each account on this phone sees only its own records.'),
              tr('Automatic Android cloud backup is turned off for Triora so health data does not leave the device.'),
              tr('Important actions are recorded in a local activity log.'),
            ], icon: Icons.verified_user_outlined),
          ]),
        ),
        ListRowCard(
          icon: Icons.receipt_long_outlined,
          title: tr('Activity and audit log'),
          subtitle: tr('See sign-ins, saved assessments, reports and changes'),
          onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const AuditLogScreen())),
        ),
        SectionTitle(tr('Data management')),
        NoticeBox(tr('Uninstalling Triora also deletes all its data. Keep important reports by sharing the PDF to a safe place.')),
        PrimaryButton(tr('Delete my account and data'), icon: Icons.delete_forever_outlined, color: Pal.red, onPressed: () => _wipe(context)),
      ]),
    );
  }
}

class AuditLogScreen extends StatefulWidget {
  const AuditLogScreen({super.key});
  @override
  State<AuditLogScreen> createState() => _AuditLogScreenState();
}

class _AuditLogScreenState extends State<AuditLogScreen> {
  List<DbRow> _rows = [];

  @override
  void initState() {
    super.initState();
    Db.all('audit', orderBy: 'id DESC', limit: 300).then((r) {
      if (mounted) setState(() => _rows = r);
    });
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Activity and audit log')),
      body: _rows.isEmpty
          ? EmptyState(icon: Icons.receipt_long_outlined, title: tr('No activity yet'), message: '')
          : ListView.separated(
              padding: const EdgeInsets.all(18),
              itemCount: _rows.length,
              separatorBuilder: (_, __) => Divider(color: c.border, height: 1),
              itemBuilder: (_, i) {
                final a = _rows[i];
                final failed = '${a['action']}'.startsWith('Failed');
                return ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(failed ? Icons.gpp_maybe_outlined : Icons.check_circle_outline_rounded, color: failed ? Pal.pink : c.accent),
                  title: Text(tr('${a['action']}'), style: TextStyle(color: c.text, fontWeight: FontWeight.w600)),
                  subtitle: Text('${a['details'] ?? ''}\n${fmtIso(a['created'], withTime: true)}', style: TextStyle(color: c.subtext, fontSize: 12.5)),
                  isThreeLine: true,
                );
              },
            ),
    );
  }
}

// ===========================================================================
// ABOUT
// ===========================================================================
class AboutScreen extends StatelessWidget {
  const AboutScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    Widget section(String title, String body, IconData icon) => TCard(
          padding: const EdgeInsets.fromLTRB(14, 4, 14, 4),
          child: ExpansionTile(
            tilePadding: EdgeInsets.zero,
            shape: const Border(),
            collapsedShape: const Border(),
            leading: Icon(icon, color: c.accent),
            title: Text(title, style: TextStyle(fontWeight: FontWeight.w700, color: c.text)),
            childrenPadding: const EdgeInsets.only(bottom: 12),
            children: [Text(body, style: TextStyle(color: c.text, height: 1.45))],
          ),
        );
    return Scaffold(
      appBar: tAppBar(context, tr('About Triora')),
      body: ListView(padding: const EdgeInsets.all(18), children: [
        const Center(child: TrioraLogo(size: 84)),
        const SizedBox(height: 12),
        Center(child: Text('TRIORA', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800, letterSpacing: 6, color: c.text))),
        Center(child: Text(tr('HealthCare Guidance, Within Reach!'), style: TextStyle(color: c.subtext))),
        Center(child: Text('${tr('Version')} 1.0.0', style: TextStyle(color: c.subtext, fontSize: 12.5))),
        const SizedBox(height: 18),
        section(
            tr('About Triora'),
            tr('Triora is an offline clinical support and personal health management app. It helps you check common symptoms, understand when to seek care, keep your medicines, allergies, appointments and reports organised, and supports health workers with WHO IMCI-based child assessments. Everything works without internet.'),
            Icons.info_outline_rounded),
        section(
            tr('Medical guidance disclaimer'),
            tr('Triora provides general health information and decision support. It does not provide a diagnosis and is not a replacement for a qualified doctor. Possible conditions shown are possibilities, not confirmed diagnoses. In an emergency call 112 or go to the nearest hospital. Adult guidance draws on WHO and widely used clinical guidance and must be reviewed by qualified clinicians before clinical deployment; paediatric rules follow the WHO IMCI chart booklet.'),
            Icons.medical_information_outlined),
        section(
            tr('Privacy policy'),
            tr('Triora stores all information only on this device. It does not collect, upload, sell or share your data, and it does not need an internet connection. You can delete all data at any time from Privacy & Data. Reports leave the device only when you choose to share them.'),
            Icons.privacy_tip_outlined),
        section(
            tr('Terms and conditions'),
            tr('By using Triora you agree to use it for information and self-management only, to seek professional care for medical decisions, and to keep your PIN and recovery code safe. Triora is provided as is, without warranty. Medicine doses shown are reference information and must be checked by a qualified professional.'),
            Icons.gavel_outlined),
      ]),
    );
  }
}
