import 'package:flutter/material.dart';

import '../core/app_state.dart';
import '../core/i18n.dart';
import '../core/notifications.dart';
import '../core/theme.dart';
import 'assess/assess_home.dart';
import 'health/health_home.dart';
import 'home.dart';
import 'profile/profile_home.dart';
import 'records/records_home.dart';

/// The five primary destinations. Each feature has exactly one home.
class Shell extends StatefulWidget {
  const Shell({super.key});
  @override
  State<Shell> createState() => _ShellState();
}

class _ShellState extends State<Shell> {
  late int _index = AppState.I.tab;
  final _built = <int>{};

  @override
  void initState() {
    super.initState();
    _built.add(_index);
    Notif.rescheduleAll();
  }

  Widget _page(int i) {
    if (!_built.contains(i)) return const SizedBox.shrink();
    switch (i) {
      case 0:
        return const HomeScreen();
      case 1:
        return const AssessHome();
      case 2:
        return const HealthHome();
      case 3:
        return const RecordsHome();
      default:
        return const ProfileHome();
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    NavigationDestination d(IconData off, IconData on, String label) =>
        NavigationDestination(icon: Icon(off), selectedIcon: Icon(on), label: label);
    return Scaffold(
      body: IndexedStack(index: _index, children: List.generate(5, _page)),
      bottomNavigationBar: Container(
        decoration: BoxDecoration(
          color: c.card,
          border: Border(top: BorderSide(color: c.border)),
        ),
        child: NavigationBarTheme(
          data: NavigationBarThemeData(
            labelTextStyle: WidgetStateProperty.resolveWith((states) => TextStyle(
                  fontSize: 11.5,
                  fontWeight: states.contains(WidgetState.selected) ? FontWeight.w700 : FontWeight.w500,
                  color: states.contains(WidgetState.selected) ? c.primary : c.subtext,
                )),
            iconTheme: WidgetStateProperty.resolveWith((states) =>
                IconThemeData(color: states.contains(WidgetState.selected) ? c.primary : c.subtext, size: 24)),
          ),
          child: NavigationBar(
            height: 66,
            backgroundColor: c.card,
            surfaceTintColor: Colors.transparent,
            indicatorColor: c.mint,
            selectedIndex: _index,
            labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
            onDestinationSelected: (i) => setState(() {
              _index = i;
              _built.add(i);
              AppState.I.tab = i;
            }),
            destinations: [
              d(Icons.home_outlined, Icons.home_rounded, tr('HOME')),
              d(Icons.monitor_heart_outlined, Icons.monitor_heart_rounded, tr('ASSESS')),
              d(Icons.favorite_border_rounded, Icons.favorite_rounded, tr('HEALTH')),
              d(Icons.folder_open_outlined, Icons.folder_rounded, tr('RECORDS')),
              d(Icons.person_outline_rounded, Icons.person_rounded, tr('MY PROFILE')),
            ],
          ),
        ),
      ),
    );
  }
}
