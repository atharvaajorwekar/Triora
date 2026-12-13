"""PDF reports with QR verification codes (generated fully offline)."""
import hashlib
import json
import os
import secrets
from datetime import date, datetime

import qrcode

from . import storage as st
from .adult import URGENCY_EN
from .pdfwriter import Pdf

_ALPHA = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
_URG_COLOR = {3: '#D84343', 2: '#FF5E62', 1: '#FFC371', 0: '#4DB6AC'}
_MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def _fmt(iso, with_time=False):
    try:
        d = datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return '-'
    s = f'{d.day} {_MONTHS[d.month - 1]} {d.year}'
    if with_time:
        h = d.hour % 12 or 12
        s += f", {h}:{d.minute:02d} {'AM' if d.hour < 12 else 'PM'}"
    return s


def _age_years(dob):
    try:
        d = datetime.fromisoformat(dob).date()
    except (TypeError, ValueError):
        return None
    t = date.today()
    return t.year - d.year - ((t.month, t.day) < (d.month, d.day))


def _age_months(dob):
    try:
        d = datetime.fromisoformat(dob).date()
    except (TypeError, ValueError):
        return None
    t = date.today()
    m = (t.year - d.year) * 12 + t.month - d.month - (1 if t.day < d.day else 0)
    return max(0, m)


def _hash(id_, title, created, body):
    return hashlib.sha256(f'{id_}|{title}|{created}|{json.dumps(body)}'.encode()).hexdigest()[:16].upper()


def _new_id():
    while True:
        rid = 'TRR-' + ''.join(secrets.choice(_ALPHA) for _ in range(8))
        if st.by_id('reports', rid) is None:
            return rid


def _footer(pdf, rid, code):
    pdf.ensure(110)
    pdf.y -= 10
    h = 92
    top = pdf.y
    pdf.rect(pdf.margin, top - h, pdf.content_w, h, '#E0F7FA')
    q = qrcode.QRCode(border=0, box_size=1)
    q.add_data(f'TRIORA|{rid}|{code}')
    q.make(fit=True)
    pdf.qr(q.get_matrix(), pdf.margin + 10, top - h + 11, 70)
    x = pdf.margin + 92
    pdf.text(x, top - 20, 'Report verification', 10, True)
    pdf.text(x, top - 34, f'Report ID: {rid}', 9)
    pdf.text(x, top - 46, f'Verification code: {code}', 9)
    pdf.text(x, top - 60, 'Scan the QR code or enter the code in Triora (Records > Reports > Verify).', 7.5, False, '#555555')
    pdf.text(x, top - 71, 'Triora provides health guidance and decision support only. It does not provide a', 7.5, False, '#555555')
    pdf.text(x, top - 81, 'diagnosis and does not replace a qualified medical professional.', 7.5, False, '#555555')
    pdf.y = top - h


def _save(pdf, rid):
    path = os.path.join(st.folder('reports'), f'{rid}.pdf')
    pdf.save(path)
    return path


def assessment_report(assessment_id):
    a = st.by_id('assessments', assessment_id)
    if a is None:
        raise ValueError('Assessment not found')
    data = json.loads(a.get('data') or '{}')
    report = data.get('report') or {}
    sections = report.get('sections') or []
    patient = st.by_id('patients', a['patient_id']) if a.get('patient_id') else None
    prof = st.profile()
    rid, created = _new_id(), st.now()
    title = report.get('title') or a.get('title') or 'Assessment'
    code = _hash(rid, title, created, sections)
    level = int(a.get('urgency') or 0)

    if patient:
        months = _age_months(patient.get('dob'))
        who = [('Patient', patient['name']), ('Patient ID', patient['id']),
               ('Age', f'{months} months' if months is not None else '-'), ('Sex', patient.get('sex') or '-')]
    else:
        yrs = _age_years(prof.get('dob'))
        who = [('Name', prof.get('name') or '-'), ('Age', f'{yrs} years' if yrs is not None else '-'),
               ('Sex', prof.get('sex') or '-')]

    pdf = Pdf(f'Triora report {rid}')
    pdf.header('Clinical Assessment Report', _fmt(created, True))
    pdf.key_values([('Report ID', rid), ('Assessment', title), ('Assessed on', _fmt(a['created'], True))] + who)
    pdf.box(f'Urgency: {URGENCY_EN[level]}', _URG_COLOR[level], '#FFFFFF' if level >= 2 else '#023047')
    if report.get('outcome'):
        pdf.paragraph(report['outcome'], 10.5)
    for sec in sections:
        pdf.section(sec.get('title', ''), [str(x) for x in sec.get('items', [])])
    _footer(pdf, rid, code)
    path = _save(pdf, rid)
    st.insert('reports', {'id': rid, 'assessment_id': assessment_id, 'patient_id': a.get('patient_id'),
                          'title': title, 'hash': code, 'path': path, 'created': created})
    st.audit('Report generated', f'{rid} for assessment #{assessment_id}')
    return {'id': rid, 'path': path}


_HISTORY = {'conditions': 'Existing condition', 'illnesses': 'Previous illness', 'surgeries': 'Surgery',
            'family': 'Family history', 'hospital': 'Hospitalisation', 'other': 'Other'}


def _hm(t):
    h, m = (int(x) for x in t.split(':'))
    return f"{h % 12 or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


def health_summary():
    prof = st.profile()

    def opt(v, fmt):
        return fmt.format(v) if v not in (None, '') else ''

    history = st.query('history', order='section, created DESC')
    meds = st.query('medicines', 'active = 1', order='name')
    allergies = st.query('allergies', order='allergen')
    vitals = st.query('vitals', order='recorded DESC', limit=12)
    assessments = st.query('assessments', 'patient_id IS NULL', order='created DESC', limit=10)
    contacts = st.query('contacts', order='name')
    sections = [
        {'title': 'Medical history', 'items': [
            f"{_HISTORY.get(h['section'], h['section'])}: {h['title']}{opt(h.get('year'), ' ({})')}{opt(h.get('details'), ' - {}')}"
            for h in history]},
        {'title': 'Current medicines', 'items': [
            f"{m['name']} {m.get('dose') or ''} - {', '.join(_hm(t) for t in (m.get('times') or '').split(',') if ':' in t)}"
            f"{opt(m.get('instructions'), ' ({})')}" for m in meds]},
        {'title': 'Allergies', 'items': [
            f"{x['allergen']}{opt(x.get('reaction'), ' - reaction: {}')}{opt(x.get('severity'), ' ({})')}" for x in allergies]},
        {'title': 'Recent health readings', 'items': [
            f"{v['kind']}: {v['value']} {v.get('unit') or ''} - {_fmt(v['recorded'], True)}" for v in vitals]},
        {'title': 'Recent assessments', 'items': [
            f"{_fmt(x['created'])} - {x['title']} - {URGENCY_EN[int(x.get('urgency') or 0)]}" for x in assessments]},
        {'title': 'Emergency contacts', 'items': [
            f"{c['name']}{opt(c.get('relation'), ' ({})')} - {c['phone']}" for c in contacts]},
    ]
    rid, created = _new_id(), st.now()
    title = 'Personal Health Summary'
    code = _hash(rid, title, created, sections)
    bmi = ''
    try:
        h, w = float(prof.get('height')), float(prof.get('weight'))
        if h > 50:
            bmi = f'  (BMI {w / ((h / 100) ** 2):.1f})'
    except (TypeError, ValueError):
        pass
    yrs = _age_years(prof.get('dob'))
    pdf = Pdf(f'Triora health summary {rid}')
    pdf.header(title, _fmt(created, True))
    pdf.key_values([
        ('Report ID', rid), ('Name', prof.get('name') or '-'),
        ('Date of birth', _fmt(prof.get('dob')) if prof.get('dob') else '-'),
        ('Age', f'{yrs} years' if yrs is not None else '-'), ('Sex', prof.get('sex') or '-'),
        ('Blood group', prof.get('blood') or '-'),
        ('Height / weight', f"{prof.get('height') or '-'} cm / {prof.get('weight') or '-'} kg{bmi}"),
        ('Phone', prof.get('phone') or '-'),
    ])
    for sec in sections:
        pdf.section(sec['title'], sec['items'])
    _footer(pdf, rid, code)
    path = _save(pdf, rid)
    st.insert('reports', {'id': rid, 'title': title, 'hash': code, 'path': path, 'created': created})
    st.audit('Report generated', f'{rid} personal health summary')
    return {'id': rid, 'path': path}


def verify(text):
    txt = (text or '').strip()
    if txt.upper().startswith('TRIORA|'):
        parts = txt.split('|')
        rid = parts[1].strip() if len(parts) > 1 else ''
        code = parts[2].strip() if len(parts) > 2 else None
    else:
        parts = txt.replace(',', ' ').replace(';', ' ').split()
        rid = parts[0] if parts else ''
        code = parts[1] if len(parts) > 1 else None
    r = st.by_id('reports', rid.upper())
    status = 'notfound' if r is None else ('mismatch' if code and code.upper() != r['hash'].upper() else 'valid')
    st.audit('Report verification', f'{txt[:40]} -> {status}')
    return {'status': status, 'report': r}
