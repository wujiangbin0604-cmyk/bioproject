"""Immutable additive schema; migrations are checksummed, never drop production tables."""
STATEMENTS = [
'''CREATE TABLE users (
 id TEXT PRIMARY KEY, username TEXT NOT NULL, username_key TEXT NOT NULL UNIQUE,
 email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, avatar TEXT NOT NULL,
 created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL)''',
'''CREATE TABLE auth_sessions (
 token_hash TEXT PRIMARY KEY, user_id TEXT REFERENCES users(id),
 created_at INTEGER NOT NULL, expires_at INTEGER NOT NULL)''',
'''CREATE INDEX auth_expiry ON auth_sessions(expires_at)''',
'''CREATE TABLE rate_limits (bucket TEXT PRIMARY KEY, count INTEGER NOT NULL,
 expires_at INTEGER NOT NULL)''',
'''CREATE TABLE game_sessions (
 id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
 game_type TEXT NOT NULL CHECK(game_type='gene_hunter'), started_at INTEGER NOT NULL,
 finished_at INTEGER, status TEXT NOT NULL CHECK(status IN ('active','completed','abandoned')),
 challenge_config TEXT NOT NULL, state TEXT NOT NULL, sequence INTEGER NOT NULL DEFAULT 0,
 expires_at INTEGER NOT NULL)''',
'''CREATE INDEX game_owner ON game_sessions(user_id, started_at DESC)''',
'''CREATE TABLE game_scores (
 id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id),
 session_id TEXT NOT NULL UNIQUE REFERENCES game_sessions(id),
 game_type TEXT NOT NULL CHECK(game_type='gene_hunter'), score INTEGER NOT NULL CHECK(score>=0),
 accuracy REAL NOT NULL CHECK(accuracy>=0 AND accuracy<=1),
 duration_ms INTEGER NOT NULL CHECK(duration_ms>=0), max_combo INTEGER NOT NULL CHECK(max_combo>=0),
 correct_count INTEGER NOT NULL CHECK(correct_count>=0), played_at INTEGER NOT NULL,
 verification_status TEXT NOT NULL CHECK(verification_status='verified'))''',
'''CREATE INDEX scores_period ON game_scores(verification_status, played_at, user_id)''',
'''CREATE INDEX scores_ranking ON game_scores(user_id, score DESC, duration_ms, played_at, id)''',
'''CREATE TABLE game_events(session_id TEXT NOT NULL REFERENCES game_sessions(id),
 sequence INTEGER NOT NULL, action TEXT NOT NULL, level_id INTEGER NOT NULL,
 gene_id TEXT, received_at INTEGER NOT NULL, PRIMARY KEY(session_id,sequence))'''
]
