"""Medicine schedule, dose logging and adherence."""
from datetime import date, datetime, timedelta

from . import storage as st


def _parse(s):
    try:
        return datetime.fromisoformat(s) if s else None
    except ValueError:
        return None


def times_of(m):
    return sorted(t.strip() for t in (m.get('times') or '').split(',') if ':' in t)


def active_on(m, day):
    if int(m.get('active') or 0) != 1:
        return False
    start, end = _parse(m.get('start')), _parse(m.get('end_date'))
    if start and day < start.date():
        return False
    if end and day > end.date():
        return False
    return True


def doses_for(day_iso=None):
    day = date.fromisoformat(day_iso[:10]) if day_iso else date.today()
    key = day.isoformat()
    meds = st.query('medicines', 'active = 1', order='name')
    logs = st.query('dose_logs', 'day = ?', [key])
    now = datetime.now()
    out = []
    for m in meds:
        if not active_on(m, day):
            continue
        for t in times_of(m):
            h, mi = (int(x) for x in t.split(':'))
            at = datetime(day.year, day.month, day.day, h, mi)
            log = [l for l in logs if l['medicine_id'] == m['id'] and l['time'] == t]
            status = log[0]['status'] if log else 'pending'
            out.append({'med': m, 'time': t, 'status': status, 'at': at.isoformat(),
                        'overdue': status == 'pending' and now > at + timedelta(minutes=30)})
    out.sort(key=lambda d: d['at'])
    return out


def log_dose(med_id, time, status, day_iso=None):
    key = (day_iso or date.today().isoformat())[:10]
    if st.by_id('medicines', med_id) is None:
        raise ValueError('Medicine not found')
    st.execute('DELETE FROM dose_logs WHERE user_id = ? AND medicine_id = ? AND day = ? AND time = ?',
               [st.current_user(), med_id, key, time])
    if status != 'pending':
        st.insert('dose_logs', {'medicine_id': med_id, 'day': key, 'time': time, 'status': status, 'logged': st.now()})
    return {'ok': True}


def adherence(days):
    since = (date.today() - timedelta(days=int(days) - 1)).isoformat()
    logs = st.query('dose_logs', 'day >= ?', [since])
    return {'taken': sum(1 for l in logs if l['status'] == 'taken'),
            'missed': sum(1 for l in logs if l['status'] == 'missed')}
