import os, sqlite3, hashlib, secrets
from pathlib import Path
from datetime import datetime, timezone, timedelta

DEFAULT_DB = Path(__file__).resolve().parent.parent / "data" / "theorems.db"
class HistoryStore:
    def __init__(self, path=None):
        self.path = Path(path or os.getenv("DATABASE_PATH") or DEFAULT_DB)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, salt TEXT NOT NULL, password_hash TEXT NOT NULL, created_at TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires_at TEXT NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id))""")
            con.execute("""CREATE TABLE IF NOT EXISTS generation_events (id INTEGER PRIMARY KEY AUTOINCREMENT, language TEXT NOT NULL, category TEXT NOT NULL, duration_ms REAL NOT NULL, created_at TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS proofs (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, theorem TEXT NOT NULL, category TEXT NOT NULL, status TEXT NOT NULL, summary TEXT NOT NULL DEFAULT '', explanation TEXT NOT NULL DEFAULT '', algorithm_steps TEXT NOT NULL DEFAULT '', language TEXT NOT NULL DEFAULT 'Java', source_code TEXT NOT NULL DEFAULT '', verification_detail TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL)""")
            cols = {r[1] for r in con.execute("PRAGMA table_info(proofs)")}
            for name, definition in [("user_id", "INTEGER"), ("algorithm_steps", "TEXT NOT NULL DEFAULT ''"), ("language", "TEXT NOT NULL DEFAULT 'Java'"), ("source_code", "TEXT NOT NULL DEFAULT ''")]:
                if name not in cols: con.execute(f"ALTER TABLE proofs ADD COLUMN {name} {definition}")
            # Preserve code saved by earlier versions.
            cols = {r[1] for r in con.execute("PRAGMA table_info(proofs)")}
            if "lean_code" in cols: con.execute("UPDATE proofs SET source_code=lean_code WHERE source_code='' AND lean_code IS NOT NULL")
    def _connect(self):
        con=sqlite3.connect(self.path, timeout=20); con.row_factory=sqlite3.Row; return con
    def register(self, username, password):
        salt=secrets.token_hex(16); digest=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),200000).hex()
        try:
            with self._connect() as c:
                cur=c.execute("INSERT INTO users(username,salt,password_hash,created_at) VALUES(?,?,?,?)",(username,salt,digest,datetime.now(timezone.utc).isoformat()))
                uid=cur.lastrowid
                c.execute("UPDATE proofs SET user_id=? WHERE user_id IS NULL",(uid,))
                return uid
        except sqlite3.IntegrityError: return None
    def login(self, username, password):
        with self._connect() as c: row=c.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
        if not row: return None
        digest=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(row['salt']),200000).hex()
        if not secrets.compare_digest(digest,row['password_hash']): return None
        token=secrets.token_urlsafe(32); expiry=(datetime.now(timezone.utc)+timedelta(days=7)).isoformat()
        with self._connect() as c: c.execute("INSERT INTO sessions VALUES(?,?,?)",(token,row['id'],expiry))
        return token, {"id":row['id'],"username":row['username']}
    def user_for_token(self, token):
        if not token: return None
        with self._connect() as c:
            row=c.execute("SELECT users.id,users.username,sessions.expires_at FROM sessions JOIN users ON users.id=sessions.user_id WHERE sessions.token=?",(token,)).fetchone()
            if not row: return None
            if datetime.fromisoformat(row['expires_at']) < datetime.now(timezone.utc):
                c.execute("DELETE FROM sessions WHERE token=?",(token,)); return None
            return {"id":row['id'],"username":row['username']}
    def logout(self, token):
        with self._connect() as c: c.execute("DELETE FROM sessions WHERE token=?",(token,))
    def add(self, item, user_id):
        with self._connect() as c:
            cols={r[1] for r in c.execute("PRAGMA table_info(proofs)")}
            names=["user_id","theorem","category","status","summary","explanation","algorithm_steps","language","source_code","verification_detail","created_at"]
            values=[user_id,item['theorem'],item['category'],item['status'],item.get('summary',''),item.get('explanation',''),item.get('algorithm_steps',''),item.get('language','Java'),item.get('source_code',''),item.get('verification_detail',''),datetime.now(timezone.utc).isoformat()]
            if "lean_code" in cols:
                names.append("lean_code"); values.append(item.get('source_code',''))
            cur=c.execute(f"INSERT INTO proofs({','.join(names)}) VALUES({','.join('?' for _ in names)})",values)
            pid=cur.lastrowid
        return self.get(pid,user_id)
    def all(self,user_id):
        with self._connect() as c: return [dict(r) for r in c.execute("SELECT * FROM proofs WHERE user_id=? ORDER BY id DESC",(user_id,))]
    def get(self,pid,user_id):
        with self._connect() as c: row=c.execute("SELECT * FROM proofs WHERE id=? AND user_id=?",(pid,user_id)).fetchone(); return dict(row) if row else None
    def delete(self,pid,user_id):
        with self._connect() as c: return c.execute("DELETE FROM proofs WHERE id=? AND user_id=?",(pid,user_id)).rowcount>0


    def record_generation(self, language, category, duration_ms):
        with self._connect() as c:
            c.execute("INSERT INTO generation_events(language,category,duration_ms,created_at) VALUES(?,?,?,?)",
                      (language, category, float(duration_ms), datetime.now(timezone.utc).isoformat()))

    def performance(self):
        with self._connect() as c:
            total = c.execute("SELECT COUNT(*) FROM generation_events").fetchone()[0]
            languages = [dict(r) for r in c.execute("SELECT language,COUNT(*) AS count FROM generation_events GROUP BY language ORDER BY count DESC")]
            categories = [dict(r) for r in c.execute("SELECT category,COUNT(*) AS count FROM generation_events GROUP BY category ORDER BY count DESC")]
            avg = c.execute("SELECT AVG(duration_ms) FROM generation_events").fetchone()[0] or 0
            saved = c.execute("SELECT COUNT(*) FROM proofs").fetchone()[0]
            users = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        return {"total_generations": total, "language_usage": languages, "category_usage": categories,
                "average_generation_ms": round(avg, 2), "saved_proofs": saved, "registered_users": users,
                "formal_verifications": 0,
                "verification_note": "No Lean kernel is connected; generated scripts are not counted as verified.",
                "engine_status": "Rule-based generator · Ready"}
