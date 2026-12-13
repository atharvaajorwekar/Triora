import 'package:flutter/material.dart';

import '../../core/app_state.dart';
import '../../core/backend.dart';
import '../../core/db.dart';
import '../../core/i18n.dart';
import '../../core/models.dart';
import '../../core/theme.dart';
import '../../core/utils.dart';
import '../../services/report_service.dart';
import '../../widgets/common.dart';
import '../common/report_viewer.dart';
import '../records/patients.dart';

/// Step-by-step paediatric assessment (WHO IMCI, 2-59 months).
class PediatricAssessmentScreen extends StatefulWidget {
  final Map<String, dynamic>? prefill;
  const PediatricAssessmentScreen({super.key, this.prefill});
  @override
  State<PediatricAssessmentScreen> createState() => _PediatricAssessmentScreenState();
}

class _PediatricAssessmentScreenState extends State<PediatricAssessmentScreen> {
  final x = PedInput();
  DbRow? _patient;
  List<DbRow> _patients = [];
  String _query = '';
  int _step = 0;

  final _age = TextEditingController();
  final _weight = TextEditingController();
  final _height = TextEditingController();
  final _temp = TextEditingController();
  final _hr = TextEditingController();
  final _rr = TextEditingController();
  final _spo2 = TextEditingController();
  final _muac = TextEditingController();

  @override
  void initState() {
    super.initState();
    _loadPatients();
    final p = widget.prefill;
    if (p != null) {
      x.fever = p['fever'] == true;
      x.cough = p['cough'] == true;
      x.diarrhoea = p['diarrhoea'] == true;
      x.convulsions = p['convulsions'] == true;
      x.vomitsEverything = p['vomiting'] == true;
      if (p['temp'] != null) _temp.text = '${p['temp']}';
      if (p['hr'] != null) _hr.text = '${p['hr']}';
      if (p['rr'] != null) _rr.text = '${p['rr']}';
      if (p['spo2'] != null) _spo2.text = '${p['spo2']}';
      if (p['weight'] != null) _weight.text = '${p['weight']}';
    }
  }

  Future<void> _loadPatients() async {
    final rows = await Db.all('patients', orderBy: 'created DESC');
    if (mounted) setState(() => _patients = rows);
  }

  void _selectPatient(DbRow p) {
    setState(() {
      _patient = p;
      final m = ageMonths(p['dob']);
      if (m != null) _age.text = '$m';
      x.sex = (p['sex'] as String?) == 'female' ? 'female' : 'male';
    });
  }

  double? _d(TextEditingController c) => double.tryParse(c.text.trim().replaceAll(',', '.'));
  int? _i(TextEditingController c) => int.tryParse(c.text.trim());

  void _collect() {
    x.ageMonths = _i(_age) ?? x.ageMonths;
    x.weightKg = _d(_weight);
    x.heightCm = _d(_height);
    x.tempC = _d(_temp);
    x.heartRate = _i(_hr);
    x.respRate = _i(_rr);
    x.spo2 = _i(_spo2);
    x.muacMm = _d(_muac);
  }

  List<String> get _titles => [
        tr('Patient'),
        tr('Measurements'),
        tr('General danger signs'),
        tr('Cough or difficult breathing'),
        tr('Diarrhoea'),
        tr('Fever'),
        tr('Nutrition'),
      ];

  bool get _canContinue {
    if (_step == 0) return _patient != null;
    if (_step == 1) {
      final a = _i(_age);
      return a != null && a >= 0 && a <= 60;
    }
    return true;
  }

  void _next() {
    _collect();
    if (_step < _titles.length - 1) {
      setState(() => _step++);
    } else {
      Navigator.of(context).pushReplacement(MaterialPageRoute(
        builder: (_) => PediatricResultScreen(input: x, patient: _patient!),
      ));
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    return Scaffold(
      appBar: tAppBar(context, tr('Child assessment (WHO IMCI)')),
      body: SafeArea(
        child: Column(children: [
          Padding(padding: const EdgeInsets.fromLTRB(20, 4, 20, 4), child: ProgressHeader(step: _step, total: _titles.length)),
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 4),
            child: Align(
              alignment: Alignment.centerLeft,
              child: Text(_titles[_step], style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800, color: c.text)),
            ),
          ),
          Expanded(
            child: ListView(
              key: ValueKey(_step),
              padding: const EdgeInsets.fromLTRB(20, 8, 20, 20),
              children: _stepBody(context),
            ),
          ),
          Container(
            padding: const EdgeInsets.fromLTRB(20, 10, 20, 14),
            decoration: BoxDecoration(color: c.card, border: Border(top: BorderSide(color: c.border))),
            child: Row(children: [
              Expanded(
                child: SecondaryButton(tr('Back'), icon: Icons.arrow_back_rounded, onPressed: () {
                  if (_step == 0) {
                    Navigator.of(context).pop();
                  } else {
                    _collect();
                    setState(() => _step--);
                  }
                }),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: PrimaryButton(
                  _step == _titles.length - 1 ? tr('See result') : tr('Continue'),
                  icon: _step == _titles.length - 1 ? Icons.task_alt_rounded : Icons.arrow_forward_rounded,
                  onPressed: _canContinue ? _next : null,
                ),
              ),
            ]),
          ),
        ]),
      ),
    );
  }

  Widget _switch(String label, bool value, ValueChanged<bool> onChanged, {String? help}) {
    final c = context.c;
    return TCard(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
      child: SwitchListTile(
        contentPadding: EdgeInsets.zero,
        value: value,
        onChanged: (v) => setState(() => onChanged(v)),
        title: Text(label, style: TextStyle(color: c.text, fontSize: 15, fontWeight: FontWeight.w500)),
        subtitle: help == null ? null : Text(help, style: TextStyle(color: c.subtext, fontSize: 12.5)),
      ),
    );
  }

  Widget _num(TextEditingController ctl, String label, {String? hint, IconData icon = Icons.straighten_rounded, bool decimal = true}) => AppField(
        ctl,
        label,
        hint: hint,
        icon: icon,
        keyboard: TextInputType.numberWithOptions(decimal: decimal),
        validator: optionalNumber,
      );

  Widget _days(String label, int value, ValueChanged<int> onChanged) {
    final c = context.c;
    return TCard(
      margin: const EdgeInsets.only(bottom: 10),
      child: Row(children: [
        Expanded(child: Text(label, style: TextStyle(color: c.text, fontSize: 15))),
        IconButton(onPressed: value > 0 ? () => setState(() => onChanged(value - 1)) : null, icon: const Icon(Icons.remove_circle_outline_rounded)),
        Text('$value', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: c.text)),
        IconButton(onPressed: () => setState(() => onChanged(value + 1)), icon: const Icon(Icons.add_circle_outline_rounded)),
      ]),
    );
  }

  List<Widget> _stepBody(BuildContext context) {
    final c = context.c;
    switch (_step) {
      case 0:
        final list = _patients
            .where((p) => _query.isEmpty || '${p['name']} ${p['id']}'.toLowerCase().contains(_query.toLowerCase()))
            .toList();
        return [
          NoticeBox(tr('For trained health workers and caregivers. Follow your local protocol and refer when in doubt.')),
          if (_patient != null)
            TCard(
              color: c.mint,
              borderColor: c.primary,
              child: Row(children: [
                const Icon(Icons.check_circle_rounded, color: Pal.deepTeal),
                const SizedBox(width: 10),
                Expanded(
                  child: Text('${_patient!['name']} · ${_patient!['id']}', style: TextStyle(fontWeight: FontWeight.w700, color: c.text)),
                ),
              ]),
            ),
          PrimaryButton(tr('Register new patient'), icon: Icons.person_add_alt_1_outlined, onPressed: () async {
            final id = await Navigator.of(context).push<String>(MaterialPageRoute(builder: (_) => const PatientFormScreen()));
            if (id == null) return;
            await _loadPatients();
            final p = await Db.byId('patients', id);
            if (p != null) _selectPatient(p);
          }),
          const SizedBox(height: 14),
          TextField(
            onChanged: (v) => setState(() => _query = v.trim()),
            style: TextStyle(color: c.text),
            decoration: fieldDeco(context, tr('Search registered patients'), icon: Icons.search_rounded),
          ),
          const SizedBox(height: 10),
          if (list.isEmpty)
            EmptyState(icon: Icons.people_outline_rounded, title: tr('No patients found'), message: tr('Register a new patient to begin.')),
          ...list.map((p) => ListRowCard(
                icon: Icons.child_care_outlined,
                title: '${p['name']}',
                subtitle: '${p['id']} · ${ageMonths(p['dob']) == null ? '-' : '${ageMonths(p['dob'])} ${tr('months')}'}',
                trailing: _patient?['id'] == p['id'] ? const Icon(Icons.check_circle_rounded, color: Pal.deepTeal) : null,
                onTap: () => _selectPatient(p),
              )),
        ];
      case 1:
        return [
          _num(_age, tr('Age in months (0-59)'), icon: Icons.cake_outlined, decimal: false),
          FieldLabel(tr('Sex')),
          ChoiceRow(
            values: const ['male', 'female'],
            labels: [tr('Male'), tr('Female')],
            selected: x.sex,
            onChanged: (v) => setState(() => x.sex = v),
          ),
          _num(_weight, tr('Weight (kg)'), icon: Icons.monitor_weight_outlined),
          _num(_height, tr('Height / length (cm)')),
          _num(_temp, tr('Temperature (°C)'), icon: Icons.thermostat_outlined),
          _num(_hr, tr('Heart rate (per minute)'), icon: Icons.favorite_border_rounded, decimal: false),
          _num(_rr, tr('Respiratory rate (breaths per minute)'), icon: Icons.air_outlined, decimal: false),
          _num(_spo2, tr('SpO2 (%)'), icon: Icons.bloodtype_outlined, decimal: false),
          _num(_muac, tr('MUAC (mm) - for 6 months and older'), icon: Icons.straighten_rounded),
          Text(tr('Leave a field empty if it was not measured.'), style: TextStyle(color: c.subtext, fontSize: 12.5)),
        ];
      case 2:
        return [
          NoticeBox(tr('Any general danger sign means the child needs URGENT referral.'), danger: true, icon: Icons.warning_amber_rounded),
          _switch(tr('Not able to drink or breastfeed'), x.unableToDrink, (v) => x.unableToDrink = v),
          _switch(tr('Vomits everything'), x.vomitsEverything, (v) => x.vomitsEverything = v),
          _switch(tr('Has had convulsions (or convulsing now)'), x.convulsions, (v) => x.convulsions = v),
          _switch(tr('Lethargic or unconscious'), x.lethargic, (v) => x.lethargic = v),
        ];
      case 3:
        return [
          _switch(tr('Does the child have cough or difficult breathing?'), x.cough, (v) => x.cough = v),
          if (x.cough) ...[
            _days(tr('For how many days?'), x.coughDays, (v) => x.coughDays = v),
            _switch(tr('Chest indrawing'), x.chestIndrawing, (v) => x.chestIndrawing = v, help: tr('Lower chest wall goes in when the child breathes in')),
            _switch(tr('Stridor in a calm child'), x.stridor, (v) => x.stridor = v, help: tr('Harsh noise when breathing in')),
            _switch(tr('Wheeze'), x.wheeze, (v) => x.wheeze = v),
            if (_rr.text.isEmpty) NoticeBox(tr('Count breaths for one full minute and enter it in Measurements for an accurate result.')),
          ],
        ];
      case 4:
        return [
          _switch(tr('Does the child have diarrhoea?'), x.diarrhoea, (v) => x.diarrhoea = v),
          if (x.diarrhoea) ...[
            _days(tr('For how many days?'), x.diarrhoeaDays, (v) => x.diarrhoeaDays = v),
            _switch(tr('Blood in the stool'), x.bloodInStool, (v) => x.bloodInStool = v),
            _switch(tr('Restless or irritable'), x.restless, (v) => x.restless = v),
            _switch(tr('Sunken eyes'), x.sunkenEyes, (v) => x.sunkenEyes = v),
            _switch(tr('Drinks eagerly, thirsty'), x.drinksEagerly, (v) => x.drinksEagerly = v),
            _switch(tr('Drinks poorly or not able to drink'), x.drinksPoorly, (v) => x.drinksPoorly = v),
            FieldLabel(tr('Skin pinch goes back')),
            ChoiceRow(
              values: const ['normal', 'slow', 'very_slow'],
              labels: [tr('Immediately'), tr('Slowly'), tr('Very slowly (over 2 seconds)')],
              selected: x.skinPinch,
              onChanged: (v) => setState(() => x.skinPinch = v),
            ),
          ],
        ];
      case 5:
        return [
          _switch(tr('Does the child have fever (by history, feels hot, or 37.5°C or above)?'), x.fever, (v) => x.fever = v),
          if (x.fever || (_d(_temp) ?? 0) >= 37.5) ...[
            _days(tr('For how many days?'), x.feverDays, (v) => x.feverDays = v),
            _switch(tr('Stiff neck'), x.stiffNeck, (v) => x.stiffNeck = v),
            _switch(tr('Generalised rash (measles-like)'), x.measlesRash, (v) => x.measlesRash = v),
            FieldLabel(tr('Malaria risk in the area')),
            ChoiceRow(
              values: const ['high', 'low', 'no'],
              labels: [tr('High'), tr('Low'), tr('No risk')],
              selected: x.malariaRisk,
              onChanged: (v) => setState(() => x.malariaRisk = v),
            ),
            if (x.malariaRisk != 'no') ...[
              FieldLabel(tr('Malaria test (RDT) result')),
              ChoiceRow(
                values: const ['positive', 'negative', 'not_done'],
                labels: [tr('Positive'), tr('Negative'), tr('Not done')],
                selected: x.rdt,
                onChanged: (v) => setState(() => x.rdt = v),
              ),
            ],
          ],
        ];
      default:
        return [
          _switch(tr('Oedema of both feet'), x.oedema, (v) => x.oedema = v, help: tr('Press the top of both feet for 3 seconds - a dent remains')),
          if (_muac.text.isEmpty && (_i(_age) ?? 0) >= 6)
            NoticeBox(tr('MUAC was not entered. Measuring MUAC improves the nutrition assessment.')),
        ];
    }
  }
}

// ---------------------------------------------------------------------------
class PediatricResultScreen extends StatefulWidget {
  final PedInput input;
  final DbRow patient;
  final int? savedId;
  const PediatricResultScreen({super.key, required this.input, required this.patient, this.savedId});
  @override
  State<PediatricResultScreen> createState() => _PediatricResultScreenState();
}

class _PediatricResultScreenState extends State<PediatricResultScreen> {
  PedResult? r;
  String? _error;
  late int? _savedId = widget.savedId;
  bool _busy = false;
  bool _followUpDone = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final res = await Backend.call('/child/assess', {'input': widget.input.toJson()});
      if (mounted) setState(() => r = PedResult.fromJson(res));
    } catch (e) {
      if (mounted) setState(() => _error = '$e');
    }
  }

  Future<int> _save() async {
    if (_savedId != null) return _savedId!;
    final res = await Backend.call('/child/save', {'patientId': widget.patient['id'], 'input': widget.input.toJson()});
    final id = (res['id'] as num).toInt();
    Bus.bump();
    setState(() => _savedId = id);
    return id;
  }

  Future<void> _scheduleFollowUp() async {
    try {
      final aid = await _save();
      final res = await Backend.call('/followup/schedule', {'assessmentId': aid});
      Bus.bump();
      if (!mounted || res['scheduled'] != true) return;
      setState(() => _followUpDone = true);
      showSnack(context, '${tr('Follow-up scheduled for')} ${fmtIso(res['due'])}');
    } catch (e) {
      if (mounted) showSnack(context, '$e', error: true);
    }
  }

  Future<void> _pdf() async {
    setState(() => _busy = true);
    try {
      final id = await _save();
      final rid = await ReportService.assessmentReport(id);
      Bus.bump();
      if (mounted) await openReport(context, rid);
    } catch (e) {
      if (mounted) showSnack(context, '${tr('Could not create the report')}: $e', error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final readOnly = widget.savedId != null;
    final r = this.r;
    if (r == null) {
      return Scaffold(
        appBar: tAppBar(context, tr('Child assessment result')),
        body: Center(
          child: _error == null
              ? const CircularProgressIndicator()
              : Padding(padding: const EdgeInsets.all(20), child: NoticeBox(_error!, danger: true)),
        ),
      );
    }
    return Scaffold(
      appBar: tAppBar(context, tr('Child assessment result')),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.fromLTRB(18, 6, 18, 28),
          children: [
            TCard(
              child: Row(children: [
                const IconBadge(Icons.child_care_outlined),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('${widget.patient['name']}', style: TextStyle(fontWeight: FontWeight.w700, color: c.text, fontSize: 16)),
                    Text('${widget.patient['id']} · ${widget.input.ageMonths} ${tr('months')}', style: TextStyle(color: c.subtext, fontSize: 13)),
                  ]),
                ),
              ]),
            ),
            UrgencyBanner(r.urgency),
            PedResultBody(result: r),
            const SizedBox(height: 6),
            if (!readOnly) ...[
              if (_savedId == null)
                PrimaryButton(tr('Save assessment'), icon: Icons.save_outlined, onPressed: () async {
                  await _save();
                  if (mounted) showSnack(context, tr('Assessment saved to your records'));
                })
              else
                NoticeBox(tr('Assessment saved to your records'), icon: Icons.check_circle_outline_rounded),
              const SizedBox(height: 10),
              if (r.followUpDays != null && !_followUpDone)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: SecondaryButton('${tr('Schedule follow-up in')} ${r.followUpDays} ${tr('days')}',
                      icon: Icons.event_repeat_outlined, onPressed: _scheduleFollowUp),
                ),
            ],
            SecondaryButton(_busy ? tr('Creating report...') : tr('Generate PDF report'),
                icon: Icons.picture_as_pdf_outlined, onPressed: _busy ? null : _pdf),
          ],
        ),
      ),
    );
  }
}

/// Renders paediatric classifications (also used in history).
class PedResultBody extends StatelessWidget {
  final PedResult result;
  const PedResultBody({super.key, required this.result});

  @override
  Widget build(BuildContext context) {
    final c = context.c;
    final r = result;
    Color sevColor(int s) => s == 2 ? Pal.pink : (s == 1 ? Pal.gold : Pal.seaTeal);
    String sevLabel(int s) => s == 2 ? tr('Urgent referral') : (s == 1 ? tr('Specific treatment') : tr('Home care'));
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      TCard(
        child: Row(children: [
          Icon(Icons.speed_rounded, color: c.primary),
          const SizedBox(width: 10),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text('${tr('Clinical confidence')}: ${r.confidence}%', style: TextStyle(fontWeight: FontWeight.w700, color: c.text)),
              Text(tr('Based on how complete the key measurements are - not a probability of disease.'),
                  style: TextStyle(color: c.subtext, fontSize: 12.5)),
            ]),
          ),
        ]),
      ),
      SectionTitle(tr('Classifications')),
      ...r.items.map((it) => TCard(
            padding: EdgeInsets.zero,
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                decoration: BoxDecoration(
                  color: sevColor(it.sev).withOpacity(0.9),
                  borderRadius: const BorderRadius.vertical(top: Radius.circular(15)),
                ),
                child: Row(children: [
                  Expanded(
                    child: Text(it.name.v,
                        style: TextStyle(fontWeight: FontWeight.w800, color: it.sev == 2 ? Colors.white : Pal.navy, fontSize: 15)),
                  ),
                  Text(sevLabel(it.sev),
                      style: TextStyle(fontSize: 11.5, fontWeight: FontWeight.w700, color: it.sev == 2 ? Colors.white : Pal.navy)),
                ]),
              ),
              Padding(
                padding: const EdgeInsets.all(14),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  if (it.treatment.isNotEmpty) ...[
                    FieldLabel(tr('Treatment and doses')),
                    Bullets(it.treatment.map((e) => e.v).toList(), icon: Icons.medication_outlined),
                  ],
                  if (it.tests.isNotEmpty) ...[
                    FieldLabel(tr('Confirmatory tests')),
                    Bullets(it.tests.map((e) => e.v).toList(), icon: Icons.biotech_outlined),
                  ],
                  if (it.home.isNotEmpty) ...[
                    FieldLabel(tr('Home care')),
                    Bullets(it.home.map((e) => e.v).toList(), icon: Icons.home_outlined),
                  ],
                  if (it.followUpDays != null)
                    Text('${tr('Follow up in')} ${it.followUpDays} ${tr('days')}',
                        style: TextStyle(color: c.primary, fontWeight: FontWeight.w700, fontSize: 13.5)),
                ]),
              ),
            ]),
          )),
      if (r.reasoning.isNotEmpty) ...[
        SectionTitle(tr('Clinical reasoning')),
        TCard(child: Bullets(r.reasoning.map((e) => e.v).toList(), icon: Icons.psychology_alt_outlined)),
      ],
      if (r.differentials.isNotEmpty) ...[
        SectionTitle(tr('Differential considerations')),
        TCard(child: Bullets(r.differentials.map((e) => e.v).toList(), icon: Icons.alt_route_rounded)),
      ],
      if (r.growth != null || r.vitalsNotes.isNotEmpty) ...[
        SectionTitle(tr('Growth and vital signs')),
        TCard(child: Bullets([if (r.growth != null) r.growth!.v, ...r.vitalsNotes.map((e) => e.v)], icon: Icons.show_chart_rounded)),
      ],
      Text(tr('Doses follow WHO IMCI guidance and must be checked by a trained health worker against local protocols before use.'),
          style: TextStyle(color: c.subtext, fontSize: 12, height: 1.4)),
      const SizedBox(height: 12),
    ]);
  }
}

