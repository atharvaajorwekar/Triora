"""Triora backend - runs inside the app (serious_python) and serves the Flutter
UI over a private, token-protected connection on 127.0.0.1. Fully offline."""
import os
import sys
import time
import traceback

DATA_DIR = os.environ.get('TRIORA_DATA_DIR') or os.getcwd()
LOG = os.path.join(DATA_DIR, 'engine.log')


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass


# Make the 'triora' package importable however the runtime starts this file.
try:
    _here = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _here = None
for _p in [_here, os.environ.get('TRIORA_APP_DIR'), os.getcwd()]:
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)

log(f'Engine starting. Python {sys.version.split()[0]}, app dir {_here}, data dir {DATA_DIR}')

try:
    import json
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    from triora import api, storage
except Exception:
    log('IMPORT FAILED:\n' + traceback.format_exc())
    raise

PORT = int(os.environ.get('TRIORA_PORT', '52817'))
TOKEN = os.environ.get('TRIORA_TOKEN', '')


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *args):  # keep the device log quiet
        pass

    def _send(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _authorised(self):
        return not TOKEN or self.headers.get('X-Triora-Token') == TOKEN

    def do_GET(self):
        if self.path == '/ping':
            return self._send(200, {'ok': True, 'app': 'triora'})
        self._send(404, {'error': 'not found'})

    def do_POST(self):
        if not self._authorised():
            return self._send(403, {'error': 'forbidden'})
        try:
            length = int(self.headers.get('Content-Length') or 0)
            body = json.loads(self.rfile.read(length) or b'{}') if length else {}
            self._send(200, api.handle(self.path, body))
        except KeyError as e:
            self._send(404, {'error': f'unknown action {e}'})
        except Exception as e:  # report the error to the UI instead of crashing
            log(f'Error in {self.path}:\n' + traceback.format_exc())
            self._send(400, {'error': str(e)})


def main():
    try:
        storage.conn()  # create / migrate the database before serving
        log('Database ready.')
        server = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    except OSError as e:
        log(f'Server not started (probably already running): {e}')
        return
    except Exception:
        log('START FAILED:\n' + traceback.format_exc())
        raise
    server.daemon_threads = True
    log(f'Listening on 127.0.0.1:{PORT}')
    server.serve_forever()


main()
