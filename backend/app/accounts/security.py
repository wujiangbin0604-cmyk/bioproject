import hashlib
import os
import re
import secrets
import threading
import unicodedata
from urllib.parse import urlsplit
from argon2 import PasswordHasher, Type
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import HTTPException, Request

HASHER = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2, type=Type.ID)
HASH_SLOTS = threading.BoundedSemaphore(2)
DUMMY_HASH = HASHER.hash(secrets.token_urlsafe(32))
TTL = 7 * 24 * 3600 * 1000


def fail(status, code, message):
    raise HTTPException(status, {'code': code, 'message': message})


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def cookie_options(request):
    secure = request.app.state.account_cookie_secure
    return ('__Host-genescope_session' if secure else 'genescope_session', secure)


def session(request, required=False):
    raw = request.cookies.get(cookie_options(request)[0], '')
    if not 30 <= len(raw) <= 100:
        raw = ''
    store = request.app.state.accounts
    with store.transaction() as db:
        row = db.execute('SELECT s.*,u.username,u.email,u.avatar,u.created_at AS joined_at FROM auth_sessions s LEFT JOIN users u ON u.id=s.user_id WHERE token_hash=? AND expires_at>?', (digest(raw), store.clock())).fetchone() if raw else None
    if required and (row is None or row['user_id'] is None):
        fail(401, 'authentication_required', '请先登录，登录状态可能已过期')
    return raw, row


def user_view(row):
    return None if row is None or row['user_id'] is None else dict(id=row['user_id'], username=row['username'], email=row['email'], avatar=row['avatar'], created_at=row['joined_at'])


def csrf(request: Request):
    allowed = os.environ.get('GENESCOPE_AUTH_ORIGINS', os.environ.get('GENESCOPE_ALLOWED_ORIGINS', 'https://47.243.232.201,http://127.0.0.1:5173,http://localhost:5173')).split(',')
    origin = request.headers.get('origin', '')
    origin_ok = origin in [x.strip().rstrip('/') for x in allowed]
    if request.app.state.account_loopback_only:
        # Local launcher binds only loopback. A forged non-loopback Host/Origin must
        # never turn DNS rebinding into an authorized mutation.
        try:
            parsed = urlsplit(origin)
            origin_ok = (parsed.hostname in {'127.0.0.1', 'localhost', '::1'}
                         and parsed.scheme in {'http', 'https'}
                         and parsed.scheme == request.url.scheme
                         and parsed.netloc.lower() == request.url.netloc.lower())
        except ValueError:
            origin_ok = False
    if not origin_ok or request.headers.get('sec-fetch-site') == 'cross-site':
        fail(403, 'origin_rejected', '请求来源不受信任，请从本站页面重试')
    if request.headers.get('content-type', '').split(';')[0] != 'application/json':
        fail(415, 'json_required', '请使用JSON请求')
    raw, row = session(request)
    token = request.headers.get('x-csrf-token', '')
    if row is None or not re.fullmatch(r'[0-9a-f]{64}', token) or not secrets.compare_digest(token, digest(raw + ':csrf')):
        fail(403, 'csrf_failed', '安全校验已过期，请刷新后重试')
    return raw, row


def new_session(request, response, user_id=None):
    store = request.app.state.accounts
    raw = secrets.token_urlsafe(32)
    old = request.cookies.get(cookie_options(request)[0], '')
    with store.transaction() as db:
        db.execute('DELETE FROM auth_sessions WHERE token_hash=? OR expires_at<=?', (digest(old), store.clock()))
        db.execute('INSERT INTO auth_sessions VALUES(?,?,?,?)', (digest(raw), user_id, store.clock(), store.clock() + TTL))
    name, secure = cookie_options(request)
    response.set_cookie(name, raw, max_age=TTL // 1000, httponly=True, secure=secure, samesite='lax', path='/')
    response.headers['Cache-Control'] = 'no-store'
    return digest(raw + ':csrf')


def rate(request, category, key, limit, window=900000):
    store = request.app.state.accounts
    now = store.clock()
    bucket = digest(category + ':' + key) + ':' + str(now // window)
    with store.transaction() as db:
        db.execute('DELETE FROM rate_limits WHERE expires_at<=?', (now,))
        db.execute('INSERT INTO rate_limits VALUES(?,1,?) ON CONFLICT(bucket) DO UPDATE SET count=count+1', (bucket, now + window))
        count = db.execute('SELECT count FROM rate_limits WHERE bucket=?', (bucket,)).fetchone()[0]
    if count > limit:
        fail(429, 'rate_limited', '操作过于频繁，请稍后再试')


def normalize_email(value):
    value = unicodedata.normalize('NFKC', value).strip().casefold()
    if len(value) > 254 or value.count('@') != 1:
        fail(422, 'invalid_email', '请输入有效邮箱')
    local, domain = value.split('@')
    try:
        domain = domain.encode('idna').decode('ascii')
    except UnicodeError:
        fail(422, 'invalid_email', '请输入有效邮箱')
    if not re.fullmatch(r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}", local) or local.startswith('.') or local.endswith('.') or '..' in local or not re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}', domain):
        fail(422, 'invalid_email', '请输入有效邮箱')
    return local + '@' + domain


def normalize_username(value):
    value = unicodedata.normalize('NFKC', value).strip()
    if not 3 <= len(value) <= 24 or not all(c.isalnum() or c == '_' for c in value):
        fail(422, 'invalid_username', '用户名须为3–24个汉字、字母、数字或下划线')
    return value, value.casefold()


def password(value, confirmation):
    if value != confirmation:
        fail(422, 'password_mismatch', '两次密码不一致')
    if not 12 <= len(value) <= 128 or not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
        fail(422, 'weak_password', '密码须为12–128位，包含字母和数字')


def hash_password(value):
    if not HASH_SLOTS.acquire(blocking=False):
        fail(429, 'hash_capacity', '登录服务繁忙，请稍后再试')
    try:
        return HASHER.hash(value)
    finally:
        HASH_SLOTS.release()


def verify_password(stored, value):
    if not HASH_SLOTS.acquire(blocking=False):
        fail(429, 'hash_capacity', '登录服务繁忙，请稍后再试')
    try:
        try:
            return HASHER.verify(stored or DUMMY_HASH, value) and bool(stored)
        except (VerificationError, InvalidHashError):
            return False
    finally:
        HASH_SLOTS.release()
