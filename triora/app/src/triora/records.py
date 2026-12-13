"""Saving assessments, patients, follow-ups and documents."""
import json
import os
import secrets
from datetime import datetime, timedelta

from . import adult, documents, imci
from . import storage as st

_ALPHA = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def save_adult(module_id, symptom_ids, answers):
    r = adult.evaluate(module_id, symptom_ids, answers)
    data = {'kind': 'adult', 'module': module_id, 'symptoms': symptom_ids or [], 'answers': answers or {},
            'report': r['report']}
    aid = st.insert('assessments', {
        'patient_id': None,
        'type': 'condition' if module_id else 'symptom_check',
        'title': r['recordTitle'],
        'urgency': r['level'],
        'outcome': r['possible'][0]['name'][0] if r['possible'] else '',
        'data': json.dumps(data),
        'created': st.now(),
    })
    st.audit('Assessment saved', f"{r['report']['title']} (#{aid})")
    return {'id': aid}


def save_child(patient_id, input_):
    p = st.by_id('patients', patient_id)
    if p is None:
        raise ValueError('Patient not found')
    r = imci.assess_child(input_)
    aid = st.insert('assessments', {
        'patient_id': patient_id,
        'type': 'pediatric',
        'title': f"Child assessment (IMCI): {p['name']}",
        'urgency': r['urgency'],
        'outcome': r['items'][0]['name'][0],
        'data': json.dumps({'kind': 'pediatric', 'input': input_, 'report': r['report']}),
        'created': st.now(),
    })
    st.audit('Assessment saved', f'IMCI assessment for {patient_id} (#{aid})')
    return {'id': aid}


def schedule_followup(assessment_id):
    a = st.by_id('assessments', assessment_id)
    data = json.loads(a.get('data') or '{}')
    r = imci.assess_child(data.get('input') or {})
    days = r['followUpDays']
    if days is None:
        return {'scheduled': False}
    due = (datetime.now() + timedelta(days=days)).replace(hour=10, minute=0, second=0, microsecond=0)
    st.insert('followups', {'patient_id': a['patient_id'], 'assessment_id': assessment_id, 'due': due.isoformat(),
                            'reason': r['followReason'], 'status': 'pending', 'created': st.now()})
    st.audit('Follow-up scheduled', f"{a['patient_id']} in {days} days")
    return {'scheduled': True, 'due': due.isoformat()}


def save_patient(row, existing_id=None):
    allowed = {'name', 'dob', 'sex', 'guardian', 'phone', 'address', 'history'}
    row = {k: v for k, v in (row or {}).items() if k in allowed}
    if existing_id:
        st.update('patients', row, existing_id)
        st.audit('Patient updated', existing_id)
        return {'id': existing_id}
    while True:
        n = datetime.now()
        pid = f"TRI-{n.year % 100}{n.month:02d}{n.day:02d}-{''.join(secrets.choice(_ALPHA) for _ in range(4))}"
        if st.by_id('patients', pid) is None:
            break
    st.insert('patients', {**row, 'id': pid, 'created': st.now()})
    st.audit('Patient registered', pid)
    return {'id': pid}


def save_document(title, category, source_path, file_type, text):
    stored = st.import_file(source_path, 'documents') if source_path and os.path.exists(source_path) else None
    analysis = documents.analyse(text or '')
    did = st.insert('documents', {'title': title, 'category': category, 'file_path': stored, 'file_type': file_type,
                                  'text': text or '', 'extracted': json.dumps(analysis), 'created': st.now()})
    st.audit('Document saved', title)
    return {'id': did}


def delete_document(doc_id):
    d = st.by_id('documents', doc_id)
    if d:
        st.remove_file(d.get('file_path'))
        st.delete('documents', doc_id)
        st.audit('Document deleted', d['title'])
    return {'ok': True}
