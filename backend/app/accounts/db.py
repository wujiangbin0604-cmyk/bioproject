from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import time
from .migrations.v001 import STATEMENTS


class Database:
    def __init__(self, path, clock=None):
        self.path = Path(path)
        self.clock = clock or (lambda: int(time.time() * 1000))
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.migrate()

    def connect(self):
        db = sqlite3.connect(self.path, timeout=15, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        db.execute('PRAGMA busy_timeout=15000')
        return db

    @contextmanager
    def transaction(self):
        db = self.connect()
        try:
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def migrate(self):
        db = self.connect()
        try:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('PRAGMA synchronous=FULL')
        finally:
            db.close()
        digest = hashlib.sha256(json.dumps(STATEMENTS).encode()).hexdigest()
        with self.transaction() as db:
            db.execute('CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY, checksum TEXT NOT NULL, applied_at INTEGER NOT NULL)')
            versions = db.execute('SELECT * FROM schema_migrations ORDER BY version').fetchall()
            if versions and (len(versions) != 1 or versions[0]['version'] != 1 or versions[0]['checksum'] != digest):
                raise RuntimeError('账户数据库迁移版本或摘要不兼容，拒绝改写')
            if not versions:
                for statement in STATEMENTS:
                    db.execute(statement)
                db.execute('INSERT INTO schema_migrations VALUES(1,?,?)', (digest, self.clock()))
        if os.name == 'posix':
            os.chmod(self.path, 0o600)

    def backup(self, destination):
        target = Path(destination)
        if target.exists():
            raise FileExistsError('不覆盖已有数据库备份')
        target.parent.mkdir(parents=True, exist_ok=True)
        source = self.connect()
        backup = sqlite3.connect(target)
        try:
            source.backup(backup)
        finally:
            backup.close()
            source.close()
        if os.name == 'posix':
            os.chmod(target, 0o600)


def initialize(app, root):
    path = os.environ.get('GENESCOPE_ACCOUNT_DB') or str(Path(root) / 'account_data/accounts.sqlite3')
    app.state.accounts = Database(path)
    app.state.account_cookie_secure = os.environ.get('GENESCOPE_COOKIE_SECURE', '1') == '1'
    app.state.account_loopback_only = False
