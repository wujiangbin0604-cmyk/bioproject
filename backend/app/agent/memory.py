"""SQLite migration v1; transactions serialize lifecycle, calls and event cursors."""
import json
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

def now():
    return datetime.now(timezone.utc).isoformat()

def dumps(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False)

class ResearchMemory:
    def __init__(self, root):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.path = root/'research.sqlite3'
        with self.connect() as db:
            db.executescript((Path(__file__).parent/'migrations/001.sql').read_text(encoding='utf-8'))

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def message(self, session_id, role, content, task_id):
        with self.lock, self.connect() as db:
            db.execute('INSERT INTO messages(session_id,role,content,task_id,created_at) VALUES(?,?,?,?,?)', (session_id,role,content,task_id,now()))

    def history(self, session_id):
        with self.connect() as db:
            return [dict(r) for r in db.execute('SELECT * FROM messages WHERE session_id=? ORDER BY id', (session_id,))]

    def create(self, request):
        key, session = uuid4().hex, request.session_id or uuid4().hex
        with self.lock, self.connect() as db:
            existing = db.execute('SELECT project_id FROM sessions WHERE id=?', (session,)).fetchone()
            if existing and existing['project_id'] != request.project_id:
                raise ValueError('会话与项目不一致')
            db.execute('INSERT OR IGNORE INTO sessions VALUES(?,?,?)', (session, request.project_id, now()))
            state = dict(task_id=key, session_id=session, project_id=request.project_id, status='queued', revision=0,
                request=request.model_dump(), created_at=now(), updated_at=now(), elapsed_seconds=0.,
                experiments=[], calls=[], plans=[], decisions=[], evidence=[], evaluation=None,
                used_fits=0, experiment_attempts=0, error=None, dataset_id=request.dataset_id, dataset_version=None,
                report=None, provider=None, progress=0)
            db.execute('INSERT INTO tasks VALUES(?,?,?,?)', (key,session,request.project_id,dumps(state)))
        self.message(session,'user',request.goal,key)
        self.update(key, 'created', lambda s: None)
        return self.get(key)

    def get(self, key):
        with self.connect() as db:
            row = db.execute('SELECT body FROM tasks WHERE id=?', (key,)).fetchone()
        if row is None:
            raise FileNotFoundError('科研任务不存在')
        return json.loads(row['body'])

    def list(self, project_id=None):
        with self.connect() as db:
            rows = db.execute('SELECT body FROM tasks ORDER BY rowid DESC').fetchall()
        return [s for row in rows if (s := json.loads(row['body'])) and (project_id is None or s['project_id']==project_id)]

    def update(self, key, kind, change):
        with self.lock, self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT body FROM tasks WHERE id=?', (key,)).fetchone()
            if not row:
                raise FileNotFoundError('科研任务不存在')
            s = json.loads(row['body'])
            change(s)
            s['revision'] += 1
            s['updated_at'] = now()
            db.execute('UPDATE tasks SET body=? WHERE id=?', (dumps(s),key))
            # Event log keeps every revision; SSE sends latest snapshots plus durable event cursors.
            db.execute('INSERT INTO events(task_id,kind,body,created_at) VALUES(?,?,?,?)',
                       (key,kind,dumps({'revision':s['revision'], 'status':s['status']}),now()))
        return s

    def patch(self, key, kind='snapshot', **fields):
        return self.update(key,kind,lambda s:s.update(fields))

    def events(self, key, after=0):
        with self.connect() as db:
            return [dict(r) for r in db.execute('SELECT * FROM events WHERE task_id=? AND id>? ORDER BY id LIMIT 100', (key,after))]
