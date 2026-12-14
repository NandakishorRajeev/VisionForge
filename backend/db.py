"""SQLite storage. Fixed columns for progress, one JSON column for everything else."""
import json, sqlite3, time, uuid
from config import DB_PATH

COLS = {"status", "stage", "progress", "error"}

def _c():
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row; return c

def init():
    with _c() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY, created REAL,
            status TEXT, stage TEXT, progress INT, error TEXT, data TEXT)""")

def create(**data):
    pid = uuid.uuid4().hex[:10]
    with _c() as c:
        c.execute("INSERT INTO projects VALUES(?,?,?,?,?,?,?)",
                  (pid, time.time(), "queued", "scene", 0, None, json.dumps(data)))
    return pid

def get(pid):
    with _c() as c:
        r = c.execute("SELECT * FROM projects WHERE id=?", (pid,)).fetchone()
    if not r: return None
    d = json.loads(r["data"])
    d.update(id=r["id"], created=r["created"], status=r["status"], stage=r["stage"],
             progress=r["progress"], error=r["error"])
    return d

def update(pid, **kw):
    with _c() as c:
        data = json.loads(c.execute("SELECT data FROM projects WHERE id=?", (pid,)).fetchone()["data"])
        for k, v in kw.items():
            if k in COLS: c.execute(f"UPDATE projects SET {k}=? WHERE id=?", (v, pid))
            else: data[k] = v
        c.execute("UPDATE projects SET data=? WHERE id=?", (json.dumps(data), pid))

def list_all():
    with _c() as c:
        rows = c.execute("SELECT id, created, status, data FROM projects ORDER BY created DESC LIMIT 20").fetchall()
    return [{"id": r["id"], "status": r["status"], "prompt": json.loads(r["data"]).get("prompt", "")[:80]} for r in rows]
