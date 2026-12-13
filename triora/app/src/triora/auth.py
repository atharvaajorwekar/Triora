"""Offline multi-user PIN authentication. Each person on the device has their own
account; only salted PBKDF2 hashes are stored."""
import hashlib
import hmac
import json
import secrets
import time

from . import storage as st

_ALPHA = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def _hash(secret, salt):
    return hashlib.pbkdf2_hmac('sha256', secret.encode(), salt.encode(), 120_000).hex()


def _code():
    raw = ''.join(secrets.choice(_ALPHA) for _ in range(8))
    return f'{raw[:4]}-{raw[4:]}'


def _user(uid):
    if uid is None:
        return None
    with st._lock:
        r = st.conn().execute('SELECT * FROM users WHERE id = ?', [int(uid)]).fetchone()
    return dict(r) if r else None


def _set(uid, **cols):
    keys = list(cols)
    with st._lock:
        st.conn().execute(f"UPDATE users SET {', '.join(k + ' = ?' for k in keys)} WHERE id = ?",
                          [cols[k] for k in keys] + [int(uid)])
        st.conn().commit()


def users():
    with st._lock:
        rows = st.conn().execute('SELECT id, name FROM users ORDER BY name COLLATE NOCASE').fetchall()
    return [{'id': r['id'], 'name': r['name']} for r in rows]


def state(selected=None):
    """Session state for the UI. Never contains hashes."""
    current = st.setting('current_user')
    session = bool(st.setting('session', False)) and _user(current) is not None
    u = _user(selected if selected is not None else current)
    return {
        'hasUsers': len(users()) > 0,
        'users': users(),
        'session': session,
        'userId': current if session else None,
        'lastUserId': current if _user(current) else None,
        'failed': int(u['failed']) if u else 0,
        'lockoutUntil': int(u['lock_until']) if u else 0,
    }


def create(name, pin):
    """Creates a new account on this device and signs it in. Returns a one-time recovery code."""
    name = (name or '').strip() or 'User'
    salt = secrets.token_hex(16)
    code = _code()
    with st._lock:
        cur = st.conn().execute(
            'INSERT INTO users (name, salt, pin_hash, recovery_hash, profile, created) VALUES (?, ?, ?, ?, ?, ?)',
            [name, salt, _hash(pin, salt), _hash(code, salt), json.dumps({'name': name}), st.now()])
        st.conn().commit()
        uid = cur.lastrowid
    st.set_setting('current_user', uid)
    st.set_setting('session', True)
    st.audit('PIN created', f'Account "{name}" set up on this device', user_id=uid)
    return {'recovery': code, **state()}


def check(pin):
    """Checks the signed-in user's PIN."""
    u = _user(st.current_user())
    return u is not None and hmac.compare_digest(u['pin_hash'], _hash(pin, u['salt']))


def check_recovery(user_id, code):
    u = _user(user_id)
    return u is not None and u['recovery_hash'] is not None and hmac.compare_digest(
        u['recovery_hash'], _hash(code.strip().upper(), u['salt']))


def login(user_id, pin):
    u = _user(user_id)
    if u is None:
        return {'ok': False, **state()}
    if int(u['lock_until']) > int(time.time() * 1000):
        return {'ok': False, **state(user_id)}
    if hmac.compare_digest(u['pin_hash'], _hash(pin, u['salt'])):
        _set(u['id'], failed=0)
        st.set_setting('current_user', u['id'])
        st.set_setting('session', True)
        st.audit('Signed in', 'PIN verified', user_id=u['id'])
        return {'ok': True, **state()}
    failed = int(u['failed']) + 1
    _set(u['id'], failed=failed, lock_until=int(time.time() * 1000) + 30_000 if failed % 5 == 0 else int(u['lock_until']))
    st.audit('Failed sign-in', 'Incorrect PIN entered', user_id=u['id'])
    return {'ok': False, **state(user_id)}


def change(pin):
    u = _user(st.current_user())
    if u is None:
        raise st.NotSignedIn('Not signed in')
    _set(u['id'], pin_hash=_hash(pin, u['salt']), failed=0)
    st.audit('PIN changed', 'Security PIN updated')
    return state()


def new_recovery():
    u = _user(st.current_user())
    if u is None:
        raise st.NotSignedIn('Not signed in')
    code = _code()
    _set(u['id'], recovery_hash=_hash(code, u['salt']))
    return code


def reset(user_id, code, pin):
    if not check_recovery(user_id, code):
        return {'ok': False}
    u = _user(user_id)
    _set(u['id'], pin_hash=_hash(pin, u['salt']), failed=0, lock_until=0)
    st.set_setting('current_user', u['id'])
    st.set_setting('session', True)
    new_code = new_recovery()
    st.audit('PIN reset', 'PIN reset using recovery code')
    return {'ok': True, 'recovery': new_code, **state()}


def logout():
    st.audit('Logged out', 'User logged out')
    st.set_setting('session', False)
    return state()
