import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'core/app_state.dart';
import 'core/notifications.dart';
import 'core/theme.dart';
import 'screens/auth.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp, DeviceOrientation.portraitDown]);
  await Notif.init();
  runApp(const TrioraApp());
}

class TrioraApp extends StatelessWidget {
  const TrioraApp({super.key});

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: AppState.I,
      builder: (context, _) {
        final s = AppState.I;
        return MaterialApp(
          // Re-creating the app when the language changes guarantees every
          // screen is rebuilt in the newly selected language.
          key: ValueKey('triora-${s.lang}'),
          title: 'Triora',
          debugShowCheckedModeBanner: false,
          theme: buildTheme(false),
          darkTheme: buildTheme(true),
          themeMode: s.themeMode,
          builder: (context, child) {
            final mq = MediaQuery.of(context);
            return MediaQuery(
              data: mq.copyWith(textScaler: TextScaler.linear(s.textScale)),
              child: child ?? const SizedBox.shrink(),
            );
          },
          home: const Gate(),
        );
      },
    );
  }
}
