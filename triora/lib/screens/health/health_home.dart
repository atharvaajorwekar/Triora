import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../services/report_service.dart';
import '../../widgets/common.dart';
import '../common/report_viewer.dart';
import 'health_screens.dart';

/// HEALTH tab - the personal health management area.
class HealthHome extends StatefulWidget {
  const HealthHome({super.key});
  @override
  State<HealthHome> createState() => _HealthHomeState();
}

class _HealthHomeState extends State<HealthHome> {
  int _meds = 0, _allergies = 0, _appts = 0, _vitals = 0, _contacts = 0, _conditions = 0;
  List<DbRow> _allergyRows = [];
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    Bus.rev.addListener(_load);
    AppState.I.addListener(_onState);
    _load();
  }

  @override
  void dispose() {
    Bus.rev.removeListener(_load);
    AppState.I.removeListener(_onState);
    super.dispose();
  }

  void _onState() {
    if (mounted) setState(() {});
  }

  Future<void> _load() async {
    final meds = await Db.count('medicines', where: 'active = 1');
    final allergies = await Db.all('allergies', orderBy: 'allergen');
    final appts = await Db.count('appointments', where: "status = 'upcoming'");
    final vitals = await Db.count('vitals');
    final contacts = await Db.count('contacts');
    final cond = await Db.count('history', where: "section = 'conditions'");
    if (!mounted) return;
    setState(() {
      _meds = meds;
      _allergies = allergies.length;
      _allergyRows = allergies;
      _appts = appts;
      _vitals = vitals;
      _contacts = contacts;
      _conditions = cond;
    });
  }

  Future<void> _summary() async {
    setState(() => _busy = true);
    try {
      final id = await ReportService.healthSummary();
      Bus.bump();
      if (mounted) await openReport(context, id);
    } catch (e) {
      if (mounted) showSnack(context, '${tr('Could not create the report')}: $e', error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  void _go(Widget w) => Navigator.of(context).push(MaterialPageRoute(builder: (_) => w));

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final p = AppState.I.profile;
    final age = ageYears(p['dob']);
    return Scaffold(
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.fromLTRB(18, 16, 18, 28), children: [
          Text(tr('My Health'), style: TextStyle(fontSize: 26, fontWeight: FontWeight.w800, color: c.text)),
          const SizedBox(height: 4),
          Text(tr('Manage your medicines, allergies, appointments and readings'), style: TextStyle(color: c.subtext)),
          const SizedBox(height: 16),
          TCard(
            color: c.cardAlt,
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                CircleAvatar(
                  radius: 26,
                  backgroundColor: c.card,
                  child: Text(initialsOf('${p['name'] ?? 'T'}'), style: TextStyle(color: c.primary, fontWeight: FontWeight.w800, fontSize: 18)),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('${p['name'] ?? ''}', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: c.text)),
                    Text(
                        [
                          if (age != null) '$age ${tr('years')}',
                          if (p['sex'] != null) sexLabel(p['sex']),
                          if ((p['blood'] ?? '').toString().isNotEmpty) '${tr('Blood group')} ${p['blood']}',
                        ].join(' · '),
                        style: TextStyle(color: c.subtext)),
                  ]),
                ),
              ]),
              const SizedBox(height: 14),
              Row(children: [
                Expanded(child: MetricTile(label: tr('Active medicines'), value: '$_meds', icon: Icons.medication_outlined)),
                const SizedBox(width: 8),
                Expanded(child: MetricTile(label: tr('Known conditions'), value: '$_conditions', icon: Icons.assignment_ind_outlined)),
                const SizedBox(width: 8),
                Expanded(child: MetricTile(label: tr('Allergies'), value: '$_allergies', icon: Icons.warning_amber_rounded, color: Pal.coral)),
              ]),
              if (_allergyRows.isNotEmpty) ...[
                const SizedBox(height: 12),
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(color: c.dangerBg, borderRadius: BorderRadius.circular(10)),
                  child: Text('${tr('Important - allergic to')}: ${_allergyRows.map((a) => a['allergen']).join(', ')}',
                      style: TextStyle(color: c.dark ? Colors.white : Pal.red, fontWeight: FontWeight.w700, fontSize: 13)),
                ),
              ],
            ]),
          ),
          SectionTitle(tr('Manage')),
          ListRowCard(
            icon: Icons.medication_outlined,
            title: tr('Medicines and reminders'),
            subtitle: '$_meds ${tr('active')}',
            onTap: () => _go(const MedicinesScreen()),
          ),
          ListRowCard(
            icon: Icons.warning_amber_rounded,
            title: tr('Allergies'),
            subtitle: '$_allergies ${tr('recorded')}',
            iconColor: Pal.coral,
            iconBg: c.warmBg,
            onTap: () => _go(const AllergiesScreen()),
          ),
          ListRowCard(
            icon: Icons.event_outlined,
            title: tr('Doctor appointments'),
            subtitle: '$_appts ${tr('upcoming')}',
            onTap: () => _go(const AppointmentsScreen()),
          ),
          ListRowCard(
            icon: Icons.show_chart_rounded,
            title: tr('Health readings'),
            subtitle: '$_vitals ${tr('readings')} · ${tr('BP, sugar, weight, pulse')}',
            onTap: () => _go(const VitalsScreen()),
          ),
          ListRowCard(
            icon: Icons.contact_phone_outlined,
            title: tr('Emergency contacts'),
            subtitle: '$_contacts ${tr('saved')}',
            iconColor: Pal.red,
            iconBg: c.dangerBg,
            onTap: () => _go(const ContactsScreen()),
          ),
          SectionTitle(tr('Personal health summary')),
          TCard(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(tr('Create an organised PDF of your profile, medical history, medicines, allergies, readings and recent assessments to show any doctor.'),
                  style: TextStyle(color: c.text, height: 1.4)),
              const SizedBox(height: 12),
              PrimaryButton(_busy ? tr('Creating report...') : tr('Generate health summary'),
                  icon: Icons.summarize_outlined, onPressed: _busy ? null : _summary),
            ]),
          ),
        ]),
      ),
    );
  }
}
