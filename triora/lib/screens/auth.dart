import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../core/app_state.dart';
import '../core/i18n.dart';
import '../core/notifications.dart';
import '../core/theme.dart';
import '../widgets/common.dart';
import 'shell.dart';

/// Decides what to show: splash -> setup -> sign in -> app.
class Gate extends StatefulWidget {
  const Gate({super.key});
  @override
  State<Gate> createState() => _GateState();
}

class _GateState extends State<Gate> with WidgetsBindingObserver {
  DateTime? _pausedAt;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    WidgetsBinding.instance.addPostFrameCallback((_) => AppState.I.boot());
    if (!AppState.I.splashDone) {
      Future.delayed(const Duration(milliseconds: 1700), () {
        AppState.I.splashDone = true;
        if (mounted) setState(() {});
      });
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused) _pausedAt = DateTime.now();
    if (state == AppLifecycleState.resumed && _pausedAt != null) {
      final s = AppState.I;
      final away = DateTime.now().difference(_pausedAt!);
      _pausedAt = null;
      if (s.lockOnOpen && s.unlocked && away.inMinutes >= s.autoLockMinutes) {
        Navigator.of(context).popUntil((r) => r.isFirst);
        s.lock();
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: AppState.I,
      builder: (context, _) {
        final s = AppState.I;
        Widget child;
        if (s.bootError != null) {
          child = BootErrorScreen(key: const ValueKey('boot-error'), message: s.bootError!);
        } else if (!s.splashDone || !s.ready) {
          child = const SplashScreen(key: ValueKey('splash'));
        } else if (!s.hasPin) {
          child = const SetupScreen(key: ValueKey('setup'));
        } else if (s.needsAuth) {
          child = const LoginScreen(key: ValueKey('login'));
        } else {
          child = const Shell(key: ValueKey('shell'));
        }
        return AnimatedSwitcher(duration: const Duration(milliseconds: 350), child: child);
      },
    );
  }
}

// ---------------------------------------------------------------------------
class SplashScreen extends StatelessWidget {
  const SplashScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        width: double.infinity,
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [Pal.deepTeal, Pal.navy],
          ),
        ),
        child: SafeArea(
          child: Column(children: [
            const Spacer(flex: 3),
            TweenAnimationBuilder<double>(
              tween: Tween(begin: 0.85, end: 1),
              duration: const Duration(milliseconds: 900),
              curve: Curves.easeOutBack,
              builder: (context, v, child) => Transform.scale(scale: v, child: child),
              child: const TrioraLogo(size: 104),
            ),
            const SizedBox(height: 26),
            const Text('TRIORA',
                style: TextStyle(color: Colors.white, fontSize: 34, fontWeight: FontWeight.w800, letterSpacing: 8)),
            const SizedBox(height: 10),
            Text(tr('HealthCare Guidance, Within Reach!'),
                textAlign: TextAlign.center, style: const TextStyle(color: Pal.softMint, fontSize: 15, letterSpacing: 0.4)),
            const Spacer(flex: 3),
            const SizedBox(
              width: 26,
              height: 26,
              child: CircularProgressIndicator(strokeWidth: 2.4, color: Pal.seaTeal),
            ),
            const SizedBox(height: 18),
            Text(tr('Works fully offline'), style: TextStyle(color: Colors.white.withOpacity(0.7), fontSize: 12)),
            const SizedBox(height: 26),
          ]),
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------
class BootErrorScreen extends StatelessWidget {
  final String message;
  const BootErrorScreen({super.key, required this.message});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final detail = message.replaceFirst('Exception: ', '');
    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(24),
          children: [
            const SizedBox(height: 24),
            const Center(child: TrioraLogo(size: 72)),
            const SizedBox(height: 20),
            NoticeBox(tr('Triora could not start its engine.'), danger: true),
            PrimaryButton(tr('Try again'), icon: Icons.refresh_rounded, onPressed: () => AppState.I.boot()),
            const SizedBox(height: 10),
            SecondaryButton(tr('Copy'), icon: Icons.copy_rounded, onPressed: () {
              Clipboard.setData(ClipboardData(text: detail));
              showSnack(context, tr('Copied'));
            }),
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(color: c.cardAlt, borderRadius: BorderRadius.circular(12)),
              child: SelectableText(detail, style: TextStyle(fontFamily: 'monospace', fontSize: 11.5, color: c.text)),
            ),
          ],
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------
class _AuthFrame extends StatelessWidget {
  final String title;
  final String subtitle;
  final List<Widget> children;
  const _AuthFrame({required this.title, required this.subtitle, required this.children});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 28, 24, 24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 440),
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                const Center(child: TrioraLogo(size: 76)),
                const SizedBox(height: 22),
                Text(title,
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 25, fontWeight: FontWeight.w800, color: c.text)),
                const SizedBox(height: 8),
                Text(subtitle, textAlign: TextAlign.center, style: TextStyle(fontSize: 14.5, color: c.subtext, height: 1.4)),
                const SizedBox(height: 26),
                ...children,
              ]),
            ),
          ),
        ),
      ),
    );
  }
}

class _PrivacyNote extends StatelessWidget {
  const _PrivacyNote();
  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Padding(
      padding: const EdgeInsets.only(top: 22),
      child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
        Icon(Icons.lock_outline_rounded, size: 16, color: c.subtext),
        const SizedBox(width: 6),
        Flexible(
          child: Text(tr('Your health data stays on this device. No internet needed.'),
              textAlign: TextAlign.center, style: TextStyle(color: c.subtext, fontSize: 12.5)),
        ),
      ]),
    );
  }
}

Widget pinField(BuildContext context, TextEditingController c, String label, {VoidCallback? onSubmit}) {
  return Padding(
    padding: const EdgeInsets.only(bottom: 14),
    child: TextField(
      controller: c,
      keyboardType: TextInputType.number,
      obscureText: true,
      maxLength: 6,
      textAlign: TextAlign.center,
      inputFormatters: [FilteringTextInputFormatter.digitsOnly],
      onSubmitted: (_) => onSubmit?.call(),
      style: TextStyle(fontSize: 24, letterSpacing: 10, color: context.c.text, fontWeight: FontWeight.w700),
      decoration: fieldDeco(context, label, icon: Icons.pin_outlined).copyWith(counterText: ''),
    ),
  );
}

// ---------------------------------------------------------------------------
class SetupScreen extends StatefulWidget {
  /// True when another person is adding their own account from the sign-in screen.
  final bool addAccount;
  const SetupScreen({super.key, this.addAccount = false});
  @override
  State<SetupScreen> createState() => _SetupScreenState();
}

class _SetupScreenState extends State<SetupScreen> {
  final _name = TextEditingController();
  final _pin = TextEditingController();
  final _pin2 = TextEditingController();
  String _lang = AppState.I.lang;
  String? _error;
  bool _busy = false;

  Future<void> _create() async {
    final pin = _pin.text.trim();
    if (_name.text.trim().isEmpty) {
      setState(() => _error = tr('Please enter your name'));
      return;
    }
    if (pin.length < 4) {
      setState(() => _error = tr('PIN must be 4 to 6 digits'));
      return;
    }
    if (pin != _pin2.text.trim()) {
      setState(() => _error = tr('PINs do not match'));
      return;
    }
    setState(() {
      _busy = true;
      _error = null;
    });
    String code;
    try {
      code = await AppState.I.createAccount(_name.text.trim(), pin, notify: false);
    } catch (e) {
      if (mounted) {
        setState(() {
          _busy = false;
          _error = '$e';
        });
      }
      return;
    }
    if (!mounted) return;
    await showRecoveryCode(context, code, first: true);
    await Notif.requestPermission();
    await Notif.rescheduleAll();
    if (mounted && widget.addAccount) Navigator.of(context).popUntil((r) => r.isFirst);
    AppState.I.refresh();
  }

  @override
  Widget build(BuildContext context) {
    final frame = _AuthFrame(
      title: widget.addAccount ? tr('Create a new account') : tr('Welcome to Triora'),
      subtitle: widget.addAccount
          ? tr('Each person gets a separate, PIN-protected account. Records are never shared between accounts.')
          : tr('Set up a secure PIN to protect your health information on this device.'),
      children: [
        if (!widget.addAccount) FieldLabel(tr('Language')),
        if (!widget.addAccount)
        ChoiceRow(
          values: languages.keys.toList(),
          labels: languages.values.toList(),
          selected: _lang,
          onChanged: (v) {
            setState(() => _lang = v);
            AppState.I.setLang(v);
          },
        ),
        AppField(_name, tr('Your name'), icon: Icons.person_outline_rounded),
        pinField(context, _pin, tr('Create PIN (4-6 digits)')),
        pinField(context, _pin2, tr('Confirm PIN'), onSubmit: _create),
        if (_error != null) NoticeBox(_error!, danger: true, icon: Icons.error_outline_rounded),
        PrimaryButton(tr('Create PIN and continue'), icon: Icons.verified_user_outlined, onPressed: _busy ? null : _create),
        const _PrivacyNote(),
      ],
    );
    if (!widget.addAccount) return frame;
    return Scaffold(appBar: tAppBar(context, tr('New account')), body: frame);
  }
}

Future<void> showRecoveryCode(BuildContext context, String code, {bool first = false}) {
  final c = context.c;
  return showDialog<void>(
    context: context,
    barrierDismissible: false,
    builder: (ctx) => AlertDialog(
      backgroundColor: c.card,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
      title: Text(tr('Your recovery code'), style: TextStyle(color: c.text, fontWeight: FontWeight.w700)),
      content: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(tr('Write this code down and keep it safe. It is the only way to reset your PIN if you forget it. It will not be shown again.'),
            style: TextStyle(color: c.subtext)),
        const SizedBox(height: 16),
        Container(
          width: double.infinity,
          padding: const EdgeInsets.symmetric(vertical: 14),
          decoration: BoxDecoration(color: c.cardAlt, borderRadius: BorderRadius.circular(12)),
          child: SelectableText(code,
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 26, fontWeight: FontWeight.w800, letterSpacing: 4, color: c.primary)),
        ),
      ]),
      actions: [
        TextButton(
          onPressed: () {
            Clipboard.setData(ClipboardData(text: code));
            showSnack(ctx, tr('Copied'));
          },
          child: Text(tr('Copy')),
        ),
        FilledButton(onPressed: () => Navigator.pop(ctx), child: Text(tr('I have saved it'))),
      ],
    ),
  );
}

// ---------------------------------------------------------------------------
class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});
  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _pin = TextEditingController();
  String? _error;
  Timer? _timer;
  late int? _selected = _initialUser();
  bool _busy = false;

  int? _initialUser() {
    final users = AppState.I.users;
    final last = AppState.I.lastUserId;
    if (last != null && users.any((u) => u['id'] == last)) return last;
    return users.isEmpty ? null : (users.first['id'] as num).toInt();
  }

  String get _selectedName {
    for (final u in AppState.I.users) {
      if (u['id'] == _selected) return '${u['name']}';
    }
    return '';
  }

  @override
  void initState() {
    super.initState();
    _tick();
  }

  void _tick() {
    _timer?.cancel();
    if (AppState.I.lockoutRemaining > 0) {
      _timer = Timer.periodic(const Duration(seconds: 1), (t) {
        if (!mounted) return;
        setState(() {});
        if (AppState.I.lockoutRemaining <= 0) t.cancel();
      });
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _login() async {
    final id = _selected;
    if (id == null || _busy || AppState.I.lockoutRemaining > 0) return;
    setState(() => _busy = true);
    bool ok = false;
    try {
      ok = await AppState.I.login(id, _pin.text.trim());
    } catch (e) {
      _error = '$e';
    }
    if (!mounted) return;
    setState(() => _busy = false);
    if (!ok) {
      setState(() {
        _error ??= tr('Incorrect PIN. Please try again.');
        _pin.clear();
      });
      _tick();
    } else {
      await Notif.rescheduleAll();
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final users = AppState.I.users;
    final wait = AppState.I.lockoutRemaining;
    final first = _selectedName.split(' ').first;
    return _AuthFrame(
      title: first.isEmpty ? tr('Welcome back') : '${tr('Welcome back')}, $first',
      subtitle: tr('Enter your PIN to access your health records.'),
      children: [
        if (users.length > 1) ...[
          FieldLabel(tr('Choose your account')),
          Wrap(spacing: 8, runSpacing: 8, children: [
            for (final u in users)
              SelectChip('${u['name']}', selected: _selected == u['id'], onTap: () {
                setState(() {
                  _selected = (u['id'] as num).toInt();
                  _error = null;
                  _pin.clear();
                });
              }),
          ]),
          const SizedBox(height: 16),
        ],
        pinField(context, _pin, tr('PIN'), onSubmit: _login),
        if (wait > 0)
          NoticeBox('${tr('Too many attempts. Try again in')} $wait ${tr('seconds')}.', danger: true, icon: Icons.timer_outlined)
        else if (_error != null)
          NoticeBox(_error!, danger: true, icon: Icons.error_outline_rounded),
        PrimaryButton(tr('Unlock'), icon: Icons.lock_open_rounded, onPressed: wait > 0 || _busy ? null : _login),
        const SizedBox(height: 8),
        Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          TextButton(
            onPressed: _selected == null
                ? null
                : () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => RecoveryScreen(userId: _selected!))),
            child: Text(tr('Forgot PIN?')),
          ),
          Text('·', style: TextStyle(color: c.subtext)),
          TextButton(
            onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const SetupScreen(addAccount: true))),
            child: Text(tr('New account')),
          ),
        ]),
        const _PrivacyNote(),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
class RecoveryScreen extends StatefulWidget {
  final int userId;
  const RecoveryScreen({super.key, required this.userId});
  @override
  State<RecoveryScreen> createState() => _RecoveryScreenState();
}

class _RecoveryScreenState extends State<RecoveryScreen> {
  final _code = TextEditingController();
  final _pin = TextEditingController();
  final _pin2 = TextEditingController();
  String? _error;

  Future<void> _reset() async {
    if (!await AppState.I.checkRecovery(widget.userId, _code.text)) {
      if (mounted) setState(() => _error = tr('Recovery code is not correct'));
      return;
    }
    if (_pin.text.trim().length < 4) {
      setState(() => _error = tr('PIN must be 4 to 6 digits'));
      return;
    }
    if (_pin.text.trim() != _pin2.text.trim()) {
      setState(() => _error = tr('PINs do not match'));
      return;
    }
    final newCode = await AppState.I.resetPinWithRecovery(widget.userId, _code.text, _pin.text.trim());
    if (!mounted) return;
    await showRecoveryCode(context, newCode);
    if (!mounted) return;
    Navigator.of(context).popUntil((r) => r.isFirst);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: tAppBar(context, tr('Reset PIN')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            NoticeBox(tr('Enter the recovery code you saved when you set up Triora. Your data is kept.')),
            AppField(_code, tr('Recovery code'), hint: 'XXXX-XXXX', icon: Icons.key_outlined),
            pinField(context, _pin, tr('New PIN (4-6 digits)')),
            pinField(context, _pin2, tr('Confirm PIN'), onSubmit: _reset),
            if (_error != null) NoticeBox(_error!, danger: true, icon: Icons.error_outline_rounded),
            PrimaryButton(tr('Reset PIN'), icon: Icons.restart_alt_rounded, onPressed: _reset),
          ]),
        ),
      ),
    );
  }
}
