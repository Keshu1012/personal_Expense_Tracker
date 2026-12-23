import sys, tempfile, threading, json
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parent))
import server
with tempfile.TemporaryDirectory() as folder:
    server.DB=Path(folder)/'test.sqlite3'
    server.initialize()
    http=ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
    threading.Thread(target=http.serve_forever,daemon=True).start()
    def call(path,method='GET',body=None):
        req=Request('http://127.0.0.1:'+str(http.server_port)+path,method=method,data=json.dumps(body).encode() if body else None,headers={'Content-Type':'application/json'})
        with urlopen(req) as response:return response.status,response.read()
    try:
        assert len(json.loads(call('/api/expenses')[1]))==419
        body=dict(day='2026-12-23',item='Test purchase',category='Study',amount=-120)
        status,data=call('/api/expenses','POST',body)
        assert status==201
        entry_id=json.loads(data)['id']
        server.initialize()
        rows=json.loads(call('/api/expenses')[1]);assert len(rows)==420
        assert next(x['amount'] for x in rows if x['id']==entry_id)==-120
        assert call('/api/expenses/'+str(entry_id),'DELETE')[0]==200
        for changes in [dict(amount=1.5),dict(day='bad'),dict(item=''),dict(amount=True)]:
            try:call('/api/expenses','POST',body|changes);raise AssertionError('Invalid input accepted')
            except HTTPError as e:assert e.code==400
        for path in ['/tracker.sqlite3','/server.py','/../expenses.csv']:
            try:call(path);raise AssertionError('Private file exposed')
            except HTTPError as e:assert e.code==404
        assert b'Expense Studio' in call('/live.html')[1]
        print('PASS: seed, create, persistence, delete, invalid input, private file isolation, frontend delivery')
    finally:http.shutdown();http.server_close()
