"""Builds the list of local notifications the phone should schedule."""
from datetime import datetime, timedelta

from . import storage as st
from .i18n import tr
from .meds import times_of

_MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def _fmt(dt):
    h = dt.hour % 12 or 12
    return f"{dt.day} {_MONTHS[dt.month - 1]} {dt.year}, {h}:{dt.minute:02d} {'AM' if dt.hour < 12 else 'PM'}"


def plan():
    if st.current_user() is None:
        return {'items': []}  # nobody signed in: no reminders on screen
    s = st.settings_all()
    lang = s.get('lang', 'en')
    now = datetime.now()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    items = []
    if s.get('medReminders', True):
        for m in st.query('medicines', 'active = 1 AND reminder = 1'):
            end = m.get('end_date')
            if end:
                try:
                    if datetime.fromisoformat(end) < today:
                        continue
                except ValueError:
                    pass
            for i, t in enumerate(times_of(m)[:10]):
                h, mi = (int(x) for x in t.split(':'))
                when = now.replace(hour=h, minute=mi, second=0, microsecond=0)
                if when <= now:
                    when += timedelta(days=1)
                dose = (m.get('dose') or '').strip()
                items.append({
                    'id': 100000 + m['id'] * 10 + i,
                    'channel': 'med',
                    'title': f"{tr('Medicine reminder', lang)}: {m['name']}",
                    'body': f"{tr('Dose', lang)}: {dose}" if dose else tr('Time to take your medicine', lang),
                    'at': when.isoformat(),
                    'daily': True,
                })
    if s.get('apptReminders', True):
        lead = int(s.get('apptLead', 60))
        for a in st.query('appointments', "status = 'upcoming' AND reminder = 1"):
            try:
                at = datetime.fromisoformat(a['at'])
            except (TypeError, ValueError):
                continue
            when = at - timedelta(minutes=lead)
            if when <= now:
                continue
            fac = (a.get('facility') or '').strip()
            items.append({
                'id': 200000 + a['id'],
                'channel': 'appt',
                'title': f"{tr('Upcoming appointment', lang)}: {a['doctor']}",
                'body': _fmt(at) + (f' · {fac}' if fac else ''),
                'at': when.isoformat(),
                'daily': False,
            })
    return {'items': items}
