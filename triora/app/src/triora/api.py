"""Request routing: every action the Flutter UI performs is handled here."""
from . import adult, auth, documents, imci, meds, records, reminders, reports
from . import storage as st
from .i18n import UI_STRINGS


def _session(_):
    return {'settings': st.settings_all(), 'auth': auth.state(), 'profile': st.profile()}


def _bootstrap(b):
    return {**_session(b), 'strings': UI_STRINGS, 'content': adult.content_json()}


def _profile_save(b):
    st.save_profile(b.get('profile') or {})
    st.audit('Profile updated', 'Personal details saved')
    return {'ok': True}


# Activity-log entries written automatically for changes made from the UI.
_AUDIT = {
    'medicines': ('Medicine added', 'Medicine updated', 'Medicine removed', 'name'),
    'allergies': ('Allergy saved', 'Allergy saved', 'Allergy removed', 'allergen'),
    'appointments': ('Appointment saved', 'Appointment saved', 'Appointment deleted', 'doctor'),
    'history': ('Medical history updated', 'Medical history updated', 'Medical history updated', 'title'),
    'patients': (None, None, 'Patient deleted', 'id'),
    'assessments': (None, None, 'Assessment deleted', 'id'),
}


def _db_insert(b):
    rid = st.insert(b['table'], b['row'])
    a = _AUDIT.get(b['table'])
    if a and a[0]:
        st.audit(a[0], str(b['row'].get(a[3], '')))
    return {'id': rid}


def _db_update(b):
    n = st.update(b['table'], b['row'], b['id'])
    a = _AUDIT.get(b['table'])
    if a and a[1]:
        row = st.by_id(b['table'], b['id']) or {}
        st.audit(a[1], str(row.get(a[3], '')))
    if b['table'] == 'followups' and b['row'].get('status') == 'done':
        row = st.by_id('followups', b['id']) or {}
        st.audit('Follow-up completed', str(row.get('patient_id', '')))
    return {'n': n}


def _db_delete(b):
    a = _AUDIT.get(b['table'])
    row = st.by_id(b['table'], b['id']) if a else None
    n = st.delete(b['table'], b['id'])
    if a and a[2] and row:
        st.audit(a[2], str(row.get(a[3], '')))
    return {'n': n}


def _settings_set(b):
    k = str(b['k'])
    if k.startswith(st.SECRET_PREFIXES):
        raise ValueError('Not allowed')
    st.set_user_setting(k, b.get('v'))
    return {'ok': True}


def _wipe(_):
    st.delete_current_user()
    return {'ok': True, **auth.state()}


def _reset(b):
    return auth.reset(b['userId'], b['code'], b['pin'])


ROUTES = {
    '/bootstrap': _bootstrap,
    '/session': _session,
    '/settings/set': _settings_set,
    '/profile/save': _profile_save,
    '/audit': lambda b: (st.audit(b.get('action', ''), b.get('details', '')), {'ok': True})[1],
    # Storage
    '/db/query': lambda b: {'rows': st.query(b['table'], b.get('where'), b.get('args'), b.get('orderBy'), b.get('limit'))},
    '/db/byId': lambda b: {'row': st.by_id(b['table'], b['id'])},
    '/db/count': lambda b: {'n': st.count(b['table'], b.get('where'), b.get('args'))},
    '/db/insert': _db_insert,
    '/db/update': _db_update,
    '/db/delete': _db_delete,
    '/db/wipe': _wipe,
    '/account/delete': _wipe,
    '/files/import': lambda b: {'path': st.import_file(b['path'], b.get('kind', 'photos'))},
    # Authentication
    '/auth/state': lambda b: auth.state(),
    '/auth/create': lambda b: auth.create(b.get('name'), b['pin']),
    '/auth/login': lambda b: auth.login(b['userId'], b['pin']),
    '/auth/check': lambda b: {'ok': auth.check(b['pin'])},
    '/auth/checkRecovery': lambda b: {'ok': auth.check_recovery(b['userId'], b['code'])},
    '/auth/change': lambda b: auth.change(b['pin']),
    '/auth/reset': _reset,
    '/auth/recovery/new': lambda b: (st.audit('Recovery code changed', 'New recovery code created'),
                                     {'recovery': auth.new_recovery()})[1],
    '/auth/logout': lambda b: auth.logout(),
    # Clinical
    '/adult/evaluate': lambda b: adult.evaluate(b.get('module'), b.get('symptoms'), b.get('answers')),
    '/adult/save': lambda b: records.save_adult(b.get('module'), b.get('symptoms'), b.get('answers')),
    '/child/assess': lambda b: imci.assess_child(b.get('input')),
    '/child/save': lambda b: records.save_child(b['patientId'], b.get('input') or {}),
    '/followup/schedule': lambda b: records.schedule_followup(b['assessmentId']),
    '/patients/save': lambda b: records.save_patient(b.get('row'), b.get('id')),
    # Documents
    '/documents/extract': lambda b: documents.extract(b['path']),
    '/documents/ocrText': lambda b: {'text': documents.ocr_text(b.get('lines', []))},
    '/documents/analyse': lambda b: documents.analyse(b.get('text', '')),
    '/documents/save': lambda b: records.save_document(b['title'], b['category'], b.get('path'), b.get('fileType'), b.get('text')),
    '/documents/delete': lambda b: records.delete_document(b['id']),
    # Medicines & reminders
    '/meds/doses': lambda b: {'doses': meds.doses_for(b.get('day'))},
    '/meds/log': lambda b: meds.log_dose(b['medId'], b['time'], b['status'], b.get('day')),
    '/meds/adherence': lambda b: meds.adherence(b.get('days', 7)),
    '/reminders/plan': lambda b: reminders.plan(),
    # Reports
    '/reports/assessment': lambda b: reports.assessment_report(b['assessmentId']),
    '/reports/summary': lambda b: reports.health_summary(),
    '/reports/verify': lambda b: reports.verify(b.get('text', '')),
}


def handle(path, body=None):
    fn = ROUTES.get(path)
    if fn is None:
        raise KeyError(path)
    return fn(body or {})
