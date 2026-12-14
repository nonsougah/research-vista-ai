import os, sqlite3, hashlib, hmac, secrets, time, base64, json
from contextlib import contextmanager
from backend.app.core.config import settings

class _PostgresConnection:
    """Small compatibility wrapper so the API can use the same SQL on SQLite/Postgres."""
    def __init__(self, connection):
        self.connection = connection
    def execute(self, sql, params=()):
        return self.connection.execute(sql.replace('?', '%s'), params)
    def executescript(self, sql):
        for statement in sql.split(';'):
            if statement.strip():
                self.connection.execute(statement)

@contextmanager
def connect():
    if settings.database_url:
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise RuntimeError('PostgreSQL support is missing. Install backend requirements.') from exc
        c = psycopg.connect(settings.database_url, row_factory=dict_row, connect_timeout=15)
        wrapped = _PostgresConnection(c)
    else:
        os.makedirs(os.path.dirname(settings.database_path) or '.', exist_ok=True)
        c = sqlite3.connect(settings.database_path, timeout=20)
        c.row_factory = sqlite3.Row
        c.execute('PRAGMA foreign_keys=ON')
        wrapped = c
    try:
        yield wrapped
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()

def init_db():
    if settings.database_url:
        with connect() as c:
            c.executescript('''
                CREATE TABLE IF NOT EXISTS users (
                    id BIGSERIAL PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at BIGINT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS research (
                    id BIGSERIAL PRIMARY KEY,
                    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    question TEXT NOT NULL,
                    title TEXT NOT NULL,
                    model TEXT NOT NULL,
                    report TEXT NOT NULL,
                    verification_status TEXT NOT NULL,
                    limitations TEXT NOT NULL,
                    agents_json TEXT NOT NULL,
                    sources_json TEXT NOT NULL,
                    created_at BIGINT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_research_user_created ON research(user_id, created_at DESC);
            ''')
    else:
        with connect() as c:
            c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,created_at INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS research(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,question TEXT NOT NULL,title TEXT NOT NULL,model TEXT NOT NULL,report TEXT NOT NULL,verification_status TEXT NOT NULL,limitations TEXT NOT NULL,agents_json TEXT NOT NULL,sources_json TEXT NOT NULL,created_at INTEGER NOT NULL); CREATE INDEX IF NOT EXISTS idx_research_user_created ON research(user_id,created_at DESC);''')
            cols={r['name'] for r in c.execute('PRAGMA table_info(research)').fetchall()}
            if 'title' not in cols:c.execute("ALTER TABLE research ADD COLUMN title TEXT NOT NULL DEFAULT ''")
            c.execute("UPDATE research SET title=question WHERE title=''")

def hash_password(p):
    s=secrets.token_bytes(16)
    return s.hex()+':'+hashlib.pbkdf2_hmac('sha256',p.encode(),s,310000).hex()

def verify_password(p,v):
    try:
        s,h=v.split(':')
        return hmac.compare_digest(hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),310000).hex(),h)
    except Exception:
        return False

def _secret():
    if settings.token_secret:
        return settings.token_secret
    if settings.database_url:
        raise RuntimeError('TOKEN_SECRET must be set for cloud deployment.')
    path=os.path.join(os.path.dirname(settings.database_path) or '.', '.session_secret')
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True)
    if not os.path.exists(path):
        try:
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'w') as f:f.write(secrets.token_urlsafe(48))
        except FileExistsError:
            pass
    with open(path) as f:
        return f.read().strip()

def issue_token(uid):
    secret=_secret()
    p=base64.urlsafe_b64encode(json.dumps({'uid':uid,'exp':int(time.time())+settings.token_hours*3600}).encode()).decode().rstrip('=')
    sig=hmac.new(secret.encode(),p.encode(),hashlib.sha256).hexdigest()
    return p+'.'+sig

def read_token(t):
    try:
        p,s=t.split('.',1)
        exp=hmac.new(_secret().encode(),p.encode(),hashlib.sha256).hexdigest()
        if not hmac.compare_digest(s,exp):return None
        d=json.loads(base64.urlsafe_b64decode(p+'='*(-len(p)%4)))
        return d['uid'] if d['exp']>time.time() else None
    except Exception:
        return None
