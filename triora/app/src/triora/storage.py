"""Local SQLite storage, settings and private files (all on the device)."""
import json
import os
import re
import shutil
import sqlite3
import threading
from datetime import datetime

DATA_DIR = os.environ.get('TRIORA_DATA_DIR') or os.getcwd()
_lock = threading.RLock()
_conn = None

SCHEMA_VERSION = 2
SCHEMA = [
    'CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT)',
    'CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT)',
    '''CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, salt TEXT NOT NULL, pin_hash TEXT NOT NULL,
      recovery_hash TEXT, failed INTEGER NOT NULL DEFAULT 0, lock_until INTEGER NOT NULL DEFAULT 0,
      profile TEXT, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS patients (
      user_id INTEGER, id TEXT PRIMARY KEY, name TEXT NOT NULL, dob TEXT, sex TEXT, guardian TEXT,
      phone TEXT, address TEXT, history TEXT, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS assessments (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id TEXT, type TEXT NOT NULL,
      title TEXT NOT NULL, urgency INTEGER NOT NULL DEFAULT 0, outcome TEXT,
      data TEXT, created TEXT NOT NULL,
      FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE)''',
    '''CREATE TABLE IF NOT EXISTS followups (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id TEXT, assessment_id INTEGER,
      due TEXT NOT NULL, reason TEXT, status TEXT NOT NULL DEFAULT 'pending',
      notes TEXT, completed TEXT, created TEXT NOT NULL,
      FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE)''',
    '''CREATE TABLE IF NOT EXISTS reports (
      user_id INTEGER, id TEXT PRIMARY KEY, assessment_id INTEGER, patient_id TEXT, title TEXT NOT NULL,
      hash TEXT NOT NULL, path TEXT NOT NULL, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS documents (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, category TEXT NOT NULL,
      file_path TEXT, file_type TEXT, text TEXT, extracted TEXT, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS medicines (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, dose TEXT, form TEXT,
      instructions TEXT, times TEXT, start TEXT, end_date TEXT,
      reminder INTEGER NOT NULL DEFAULT 1, active INTEGER NOT NULL DEFAULT 1, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS dose_logs (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, medicine_id INTEGER NOT NULL, day TEXT NOT NULL,
      time TEXT NOT NULL, status TEXT NOT NULL, logged TEXT NOT NULL,
      FOREIGN KEY (medicine_id) REFERENCES medicines(id) ON DELETE CASCADE)''',
    '''CREATE TABLE IF NOT EXISTS allergies (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, allergen TEXT NOT NULL, kind TEXT,
      reaction TEXT, severity TEXT, notes TEXT, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS appointments (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, doctor TEXT NOT NULL, facility TEXT, purpose TEXT,
      at TEXT NOT NULL, reminder INTEGER NOT NULL DEFAULT 1, status TEXT NOT NULL DEFAULT 'upcoming',
      notes TEXT, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS history (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, section TEXT NOT NULL, title TEXT NOT NULL,
      details TEXT, year TEXT, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS vitals (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, value TEXT NOT NULL,
      unit TEXT, note TEXT, recorded TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS contacts (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, relation TEXT,
      phone TEXT NOT NULL, created TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS audit (
      user_id INTEGER, id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, details TEXT, created TEXT NOT NULL)''',
    'CREATE INDEX IF NOT EXISTS idx_assess_created ON assessments(created)',
    'CREATE INDEX IF NOT EXISTS idx_dose_day ON dose_logs(day)',
]

TABLES = {'patients', 'assessments', 'followups', 'reports', 'documents', 'medicines', 'dose_logs',
          'allergies', 'appointments', 'history', 'vitals', 'contacts', 'audit'}
_SAFE_WHERE = re.compile(r"^[\w\s=<>!?(),.'%-]*$")
_SAFE_ORDER = re.compile(r'^[\w\s,]*$')
_cols = {}


def now():
    return datetime.now().isoformat()


def folder(name):
    path = os.path.join(DATA_DIR, name)
    os.makedirs(path, exist_ok=True)
    return path


def conn():
    global _conn
    if _conn is None:
        os.makedirs(DATA_DIR, exist_ok=True)
        c = sqlite3.connect(os.path.join(DATA_DIR, 'triora.db'), check_same_thread=False)
        c.row_factory = sqlite3.Row
        c.execute('PRAGMA foreign_keys = ON')
        version = c.execute('PRAGMA user_version').fetchone()[0]
        for sql in SCHEMA:
            c.execute(sql)
        if version < 2:
            _migrate_to_v2(c)
        for t in TABLES:
            c.execute(f'CREATE INDEX IF NOT EXISTS idx_{t}_user ON {t}(user_id)')
        if version < SCHEMA_VERSION:
            c.execute(f'PRAGMA user_version = {SCHEMA_VERSION}')
        c.commit()
        _conn = c
    return _conn


def _migrate_to_v2(c):
    """Version 1 had a single account. Move it into the users table and tag all
    existing records with that user's id, so nothing is lost."""
    for t in TABLES:
        cols = {r['name'] for r in c.execute(f'PRAGMA table_info({t})')}
        if 'user_id' not in cols:
            c.execute(f'ALTER TABLE {t} ADD COLUMN user_id INTEGER')
    old = {r['k']: json.loads(r['v']) for r in c.execute("SELECT k, v FROM settings WHERE k IN ('pin_salt','pin_hash','recovery_hash')")}
    if old.get('pin_hash'):
        prof_row = c.execute("SELECT v FROM kv WHERE k = 'profile'").fetchone()
        profile = json.loads(prof_row['v']) if prof_row else {}
        cur = c.execute('INSERT INTO users (name, salt, pin_hash, recovery_hash, profile, created) VALUES (?, ?, ?, ?, ?, ?)',
                        [profile.get('name') or 'User', old.get('pin_salt', ''), old['pin_hash'], old.get('recovery_hash'),
                         json.dumps(profile), now()])
        uid = cur.lastrowid
        for t in TABLES:
            c.execute(f'UPDATE {t} SET user_id = ? WHERE user_id IS NULL', [uid])
        c.execute("INSERT OR REPLACE INTO settings (k, v) VALUES ('current_user', ?)", [json.dumps(uid)])
        c.execute("DELETE FROM settings WHERE k IN ('pin_salt','pin_hash','recovery_hash','failed','lockUntil')")
        c.execute("DELETE FROM kv WHERE k = 'profile'")


# ---------------------------------------------------------------- current user
class NotSignedIn(Exception):
    pass


def current_user():
    """Id of the signed-in user, or None. Every data query is limited to this user."""
    if not setting('session', False):
        return None
    return setting('current_user')


def _uid():
    u = current_user()
    if u is None:
        raise NotSignedIn('Not signed in')
    return int(u)


def _columns(table):
    if table not in _cols:
        _cols[table] = {r['name'] for r in conn().execute(f'PRAGMA table_info({table})')}
    return _cols[table]


def _check(table, where=None, order=None, row=None):
    if table not in TABLES:
        raise ValueError(f'Unknown table {table}')
    if where and not _SAFE_WHERE.match(where):
        raise ValueError('Invalid filter')
    if order and not _SAFE_ORDER.match(order):
        raise ValueError('Invalid order')
    if row:
        bad = set(row) - _columns(table)
        if bad:
            raise ValueError(f'Unknown columns {sorted(bad)}')


def query(table, where=None, args=None, order=None, limit=None):
    """SELECT limited to the signed-in user's rows."""
    _check(table, where, order)
    sql = f'SELECT * FROM {table} WHERE user_id = ?'
    if where:
        sql += f' AND ({where})'
    if order:
        sql += f' ORDER BY {order}'
    if limit:
        sql += f' LIMIT {int(limit)}'
    with _lock:
        rows = [dict(r) for r in conn().execute(sql, [_uid()] + list(args or []))]
    for r in rows:
        r.pop('user_id', None)
    return rows


def by_id(table, id_):
    rows = query(table, 'id = ?', [id_], limit=1)
    return rows[0] if rows else None


def count(table, where=None, args=None):
    _check(table, where)
    sql = f'SELECT COUNT(*) AS n FROM {table} WHERE user_id = ?' + (f' AND ({where})' if where else '')
    with _lock:
        return conn().execute(sql, [_uid()] + list(args or [])).fetchone()['n']


def insert(table, row, user_id=None):
    row = {k: v for k, v in row.items() if k != 'user_id'}
    _check(table, row=row)
    row['user_id'] = user_id if user_id is not None else _uid()
    keys = list(row)
    with _lock:
        cur = conn().execute(f"INSERT INTO {table} ({', '.join(keys)}) VALUES ({', '.join('?' * len(keys))})",
                             [row[k] for k in keys])
        conn().commit()
        return cur.lastrowid


def update(table, row, id_):
    row = {k: v for k, v in row.items() if k != 'user_id'}
    _check(table, row=row)
    keys = list(row)
    if not keys:
        return 0
    with _lock:
        cur = conn().execute(f"UPDATE {table} SET {', '.join(k + ' = ?' for k in keys)} WHERE id = ? AND user_id = ?",
                             [row[k] for k in keys] + [id_, _uid()])
        conn().commit()
        return cur.rowcount


def delete(table, id_):
    _check(table)
    with _lock:
        cur = conn().execute(f'DELETE FROM {table} WHERE id = ? AND user_id = ?', [id_, _uid()])
        conn().commit()
        return cur.rowcount


def execute(sql, args=()):
    """Raw statement for internal use; callers must include 'user_id = ?' themselves."""
    with _lock:
        cur = conn().execute(sql, list(args))
        conn().commit()
        return cur.rowcount


# ---------------------------------------------------------------- key/value + settings
def get_kv(k, default=None):
    with _lock:
        r = conn().execute('SELECT v FROM kv WHERE k = ?', [k]).fetchone()
    return json.loads(r['v']) if r else default


def set_kv(k, v):
    with _lock:
        conn().execute('INSERT OR REPLACE INTO kv (k, v) VALUES (?, ?)', [k, json.dumps(v)])
        conn().commit()


SECRET_PREFIXES = ('pin_', 'recovery_', 'current_user', 'session')


PER_USER_SETTINGS = {'resume_assessment'}


def _skey(k):
    if k in PER_USER_SETTINGS:
        u = current_user()
        return f'{k}@{u}' if u is not None else None
    return k


def settings_all(include_secrets=False):
    with _lock:
        rows = conn().execute('SELECT k, v FROM settings').fetchall()
    u = current_user()
    out = {}
    for r in rows:
        k = r['k']
        if '@' in k:
            base, owner = k.split('@', 1)
            if u is not None and owner == str(u):
                out[base] = json.loads(r['v'])
            continue
        out[k] = json.loads(r['v'])
    if not include_secrets:
        out = {k: v for k, v in out.items() if not k.startswith(SECRET_PREFIXES) and k not in ('current_user', 'session')}
    return out


def setting(k, default=None):
    with _lock:
        r = conn().execute('SELECT v FROM settings WHERE k = ?', [k]).fetchone()
    return json.loads(r['v']) if r else default


def set_user_setting(k, v):
    """Settings changed from the UI; some keys are kept per user."""
    key = _skey(k)
    if key is not None:
        set_setting(key, v)


def set_setting(k, v):
    with _lock:
        if v is None:
            conn().execute('DELETE FROM settings WHERE k = ?', [k])
        else:
            conn().execute('INSERT OR REPLACE INTO settings (k, v) VALUES (?, ?)', [k, json.dumps(v)])
        conn().commit()


def profile():
    u = current_user()
    if u is None:
        return {}
    with _lock:
        r = conn().execute('SELECT profile FROM users WHERE id = ?', [u]).fetchone()
    return json.loads(r['profile']) if r and r['profile'] else {}


def save_profile(p):
    with _lock:
        conn().execute('UPDATE users SET profile = ?, name = ? WHERE id = ?',
                       [json.dumps(p), (p.get('name') or 'User').strip() or 'User', _uid()])
        conn().commit()


def audit(action, details='', user_id=None):
    try:
        uid = user_id if user_id is not None else current_user()
        if uid is not None:
            insert('audit', {'action': action, 'details': details, 'created': now()}, user_id=uid)
    except Exception:
        pass


# ---------------------------------------------------------------- files
def import_file(source, kind):
    """Copies a file picked in the UI into Triora's private folder; returns the new path."""
    dest_dir = folder(kind)
    name = f"{int(datetime.now().timestamp() * 1000)}_{os.path.basename(source)}"
    dest = os.path.join(dest_dir, name)
    shutil.copyfile(source, dest)
    return dest


def remove_file(path):
    try:
        if path and os.path.abspath(path).startswith(os.path.abspath(DATA_DIR)):
            os.remove(path)
    except OSError:
        pass


def delete_current_user():
    """Deletes the signed-in user's account, records and files. Other users are untouched."""
    uid = _uid()
    paths = [r['file_path'] for r in query('documents') if r.get('file_path')]
    paths += [r['path'] for r in query('reports') if r.get('path')]
    photo = profile().get('photo')
    if photo:
        paths.append(photo)
    with _lock:
        for t in ['dose_logs', 'followups', 'reports', 'assessments', 'patients', 'documents', 'medicines',
                  'allergies', 'appointments', 'history', 'vitals', 'contacts', 'audit']:
            conn().execute(f'DELETE FROM {t} WHERE user_id = ?', [uid])
        conn().execute('DELETE FROM settings WHERE k LIKE ?', [f'%@{uid}'])
        conn().execute('DELETE FROM users WHERE id = ?', [uid])
        conn().execute("DELETE FROM settings WHERE k IN ('current_user', 'session')")
        remaining = conn().execute('SELECT COUNT(*) AS n FROM users').fetchone()['n']
        if remaining == 0:
            conn().execute('DELETE FROM settings')
            conn().execute('DELETE FROM kv')
        conn().commit()
    for path in paths:
        remove_file(path)
