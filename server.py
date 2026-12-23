"""Local expense API and dashboard. Run python server.py, then localhost:8000/live.html."""
import csv
import json
import sqlite3
from contextlib import contextmanager
from datetime import date
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'tracker.sqlite3'

@contextmanager
def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()

def initialize():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY, day TEXT NOT NULL, item TEXT NOT NULL, category TEXT NOT NULL, amount INTEGER NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY)')
        if not db.execute("SELECT 1 FROM metadata WHERE key='seeded'").fetchone():
            with (ROOT / 'expenses.csv').open(newline='', encoding='utf-8-sig') as f:
                db.executemany('INSERT INTO expenses VALUES (?,?,?,?,?)', [(int(r['ID']), r['Day'], r['Item'], r['Category'], int(r['Amount'])) for r in csv.DictReader(f)])
            db.execute("INSERT INTO metadata VALUES ('seeded')")

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/api/expenses':
            with connect() as db:
                rows = [dict(r) for r in db.execute('SELECT * FROM expenses ORDER BY day DESC, id DESC')]
            return self.reply(200, rows)
        if path in ('/', '/live.html', '/live.js', '/live.css'):
            if path == '/':
                self.path = '/live.html'
            return super().do_GET()
        self.reply(404, {'error': 'Not found'})

    def do_POST(self):
        if self.path != '/api/expenses':
            return self.reply(404, {'error': 'Not found'})
        # Browser writes must come from this local app; reject cross-site forms.
        if self.headers.get('Content-Type', '').split(';')[0] != 'application/json' or self.headers.get('Sec-Fetch-Site') == 'cross-site':
            return self.reply(415, {'error': 'Use same-origin JSON requests'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 4096:
                raise ValueError('Invalid request size')
            body = json.loads(self.rfile.read(length))
            day = date.fromisoformat(body['day']).isoformat()
            item, category = body['item'].strip(), body['category'].strip()
            amount = body['amount']
            if not item or len(item) > 100 or not category or len(category) > 40 or type(amount) is not int or abs(amount) > 100000000:
                raise ValueError('Use a title, category, and whole-rupee amount within 100 million')
            with connect() as db:
                row = db.execute('INSERT INTO expenses(day,item,category,amount) VALUES (?,?,?,?)', (day, item, category, amount))
                entry_id = row.lastrowid
            self.reply(201, {'id': entry_id})
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            self.reply(400, {'error': str(error)})

    def do_DELETE(self):
        if self.headers.get('Sec-Fetch-Site') == 'cross-site':
            return self.reply(403, {'error': 'Cross-site writes are disabled'})
        parts = self.path.split('/')
        if len(parts) != 4 or parts[1:3] != ['api', 'expenses'] or not parts[3].isdigit():
            return self.reply(404, {'error': 'Not found'})
        with connect() as db:
            count = db.execute('DELETE FROM expenses WHERE id=?', (int(parts[3]),)).rowcount
        self.reply(200 if count else 404, {'deleted': bool(count)})

if __name__ == '__main__':
    initialize()
    print('Expense tracker: http://127.0.0.1:8000/live.html (Ctrl+C to stop)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
