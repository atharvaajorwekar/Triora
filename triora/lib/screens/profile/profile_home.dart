import 'dart:io';

import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../services/meds.dart';
import '../../widgets/common.dart';
import 'profile_screens.dart';

/// MY PROFILE tab - personal dashboard plus all settings.
class ProfileHome extends StatefulWidget {
  const ProfileHome({super.key});
  @override
  State<ProfileHome> createState() => _ProfileHomeState();
}

class _ProfileHomeState extends State<ProfileHome> {
  Map<String, int> _stats = {};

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
    final adh = await MedService.adherence(30);
    final now = DateTime.now().toIso8601String();
    final s = <String, int>{
      'taken': adh['taken'] ?? 0,
      'missed': adh['missed'] ?? 0,
      'apptUpcoming': await Db.count('appointments', where: "status = 'upcoming' AND at >= ?", args: [now]),
      'apptDone': await Db.count('appointments', where: "status = 'completed'"),
      'assessments': await Db.count('assessments'),
      'documents': await Db.count('documents'),
      'reports': await Db.count('reports'),
      'readings': await Db.count('vitals'),
    };
    if (mounted) setState(() => _stats = s);
  }

  void _go(Widget w) => Navigator.of(context).push(MaterialPageRoute(builder: (_) => w));

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final p = AppState.I.profile;
    final photo = p['photo'] as String?;
    final age = ageYears(p['dob']);
    final taken = _stats['taken'] ?? 0;
    final missed = _stats['missed'] ?? 0;
    final adherence = taken + missed == 0 ? null : taken / (taken + missed);
    return Scaffold(
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.fromLTRB(18, 16, 18, 28), children: [
          Text(tr('My Profile'), style: TextStyle(fontSize: 26, fontWeight: FontWeight.w800, color: c.text)),
          const SizedBox(height: 14),
          // Personal card
          TCard(
            onTap: () => _go(const PersonalDetailsScreen()),
            child: Row(children: [
              CircleAvatar(
                radius: 34,
                backgroundColor: c.mint,
                backgroundImage: (photo != null && File(photo).existsSync()) ? FileImage(File(photo)) : null,
                child: (photo != null && File(photo).existsSync())
                    ? null
                    : Text(initialsOf('${p['name'] ?? 'T'}'), style: TextStyle(color: c.primary, fontWeight: FontWeight.w800, fontSize: 22)),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text('${p['name'] ?? ''}', style: TextStyle(fontSize: 19, fontWeight: FontWeight.w800, color: c.text)),
                  const SizedBox(height: 2),
                  Text(
                      [
                        if (age != null) '$age ${tr('years')}',
                        if (p['sex'] != null) sexLabel(p['sex']),
                        if ((p['phone'] ?? '').toString().isNotEmpty) '${p['phone']}',
                      ].join(' · '),
                      style: TextStyle(color: c.subtext, fontSize: 13)),
                  const SizedBox(height: 6),
                  Text(tr('View and edit personal details'), style: TextStyle(color: c.primary, fontWeight: FontWeight.w600, fontSize: 13)),
                ]),
              ),
              Icon(Icons.chevron_right_rounded, color: c.subtext),
            ]),
          ),
          // Activity
          SectionTitle(tr('My Activity & Reports'), trailing: TextButton(onPressed: () => _go(const ActivityScreen()), child: Text(tr('Details')))),
          TCard(
            child: Column(children: [
              Row(children: [
                Expanded(child: MetricTile(label: tr('Doses taken (30 days)'), value: '$taken', icon: Icons.check_circle_outline_rounded)),
                const SizedBox(width: 8),
                Expanded(child: MetricTile(label: tr('Doses missed (30 days)'), value: '$missed', icon: Icons.cancel_outlined, color: Pal.pink)),
              ]),
              if (adherence != null) ...[
                const SizedBox(height: 12),
                Row(children: [
                  Text(tr('Medicine adherence'), style: TextStyle(color: c.subtext, fontSize: 13)),
                  const Spacer(),
                  Text('${(adherence * 100).round()}%', style: TextStyle(color: c.text, fontWeight: FontWeight.w800)),
                ]),
                const SizedBox(height: 6),
                ClipRRect(
                  borderRadius: BorderRadius.circular(6),
                  child: LinearProgressIndicator(value: adherence, minHeight: 8, backgroundColor: c.cardAlt, color: c.primary),
                ),
              ],
              const SizedBox(height: 12),
              Row(children: [
                Expanded(child: MetricTile(label: tr('Upcoming appointments'), value: '${_stats['apptUpcoming'] ?? 0}', icon: Icons.event_outlined)),
                const SizedBox(width: 8),
                Expanded(child: MetricTile(label: tr('Completed appointments'), value: '${_stats['apptDone'] ?? 0}', icon: Icons.event_available_outlined)),
              ]),
              const SizedBox(height: 8),
              Row(children: [
                Expanded(child: MetricTile(label: tr('Assessments'), value: '${_stats['assessments'] ?? 0}', icon: Icons.monitor_heart_outlined)),
                const SizedBox(width: 8),
                Expanded(child: MetricTile(label: tr('Reports'), value: '${_stats['reports'] ?? 0}', icon: Icons.picture_as_pdf_outlined, color: Pal.coral)),
              ]),
            ]),
          ),
          SectionTitle(tr('Medical history')),
          ListRowCard(
            icon: Icons.history_edu_outlined,
            title: tr('Medical history'),
            subtitle: tr('Conditions, illnesses, surgeries, family history, hospital stays'),
            onTap: () => _go(const MedicalHistoryScreen()),
          ),
          SectionTitle(tr('Settings')),
          ListRowCard(icon: Icons.palette_outlined, title: tr('Appearance'), subtitle: tr('Theme and text size'), onTap: () => _go(const AppearanceScreen())),
          ListRowCard(icon: Icons.translate_rounded, title: tr('Language'), subtitle: languages[AppState.I.lang], onTap: () => _go(const LanguageScreen())),
          ListRowCard(icon: Icons.notifications_none_rounded, title: tr('Notifications'), subtitle: tr('Medicine and appointment reminders'), onTap: () => _go(const NotificationSettingsScreen())),
          ListRowCard(icon: Icons.shield_outlined, title: tr('Security'), subtitle: tr('PIN, app lock and logout'), onTap: () => _go(const SecurityScreen())),
          ListRowCard(icon: Icons.privacy_tip_outlined, title: tr('Privacy & Data'), subtitle: tr('Activity log, data management and privacy'), onTap: () => _go(const PrivacyScreen())),
          ListRowCard(icon: Icons.info_outline_rounded, title: tr('About Triora'), subtitle: tr('Version, disclaimer, privacy policy and terms'), onTap: () => _go(const AboutScreen())),
        ]),
      ),
    );
  }
}
