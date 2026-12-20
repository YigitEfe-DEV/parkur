"""Local storage. Settings and results live in SQLite, secrets in the OS keychain."""
import json
import os
import re
import sqlite3
import subprocess
import sys
import threading
import time
from pathlib import Path

from .i18n import tr

HOME = Path(os.getenv("PARKUR_HOME", Path.home() / ".parkur"))
HOME.mkdir(parents=True, exist_ok=True)
HOME.chmod(0o700)
_lock = threading.RLock()
_db = sqlite3.connect(HOME / "parkur.db", check_same_thread=False, isolation_level=None)
_db.row_factory = sqlite3.Row
_db.executescript("""
PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS providers(id TEXT PRIMARY KEY, name TEXT, base_url TEXT, created REAL);
CREATE TABLE IF NOT EXISTS models(id TEXT PRIMARY KEY, provider_id TEXT, model TEXT, label TEXT, color INTEGER,
  opts TEXT NOT NULL DEFAULT '{}', created REAL);
CREATE TABLE IF NOT EXISTS suites(id TEXT PRIMARY KEY, body TEXT, created REAL);
CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, title TEXT, config TEXT, status TEXT, note TEXT, created REAL, finished REAL);
CREATE TABLE IF NOT EXISTS results(id INTEGER PRIMARY KEY, run_id TEXT REFERENCES runs(id) ON DELETE CASCADE,
  model_id TEXT, suite_id TEXT, case_id TEXT, score REAL, output TEXT, reason TEXT, stats TEXT);
CREATE INDEX IF NOT EXISTS res_run ON results(run_id, id);
CREATE TABLE IF NOT EXISTS chats(id TEXT PRIMARY KEY, title TEXT, body TEXT, updated REAL);
""")
if "beat" not in [r["name"] for r in _db.execute("PRAGMA table_info(runs)")]:
    _db.execute("ALTER TABLE runs ADD COLUMN beat REAL")


def q(sql, *a):
    with _lock:
        return [dict(r) for r in _db.execute(sql, a).fetchall()]


def one(sql, *a):
    r = q(sql, *a)
    return r[0] if r else None


def run(sql, *a):
    with _lock:
        return _db.execute(sql, a).lastrowid


def sweep():
    """A race belongs to the process that started it (the app or the MCP server); close the ones whose process is gone."""
    run("UPDATE runs SET status='stopped', note='closed' WHERE status IN ('running','stopping') AND coalesce(beat, 0) < ?", time.time() - 20)


# ---------- secrets

_SAFE = re.compile(r"[\x21\x23-\x5b\x5d-\x7e]{6,600}")  # printable, no space, quote or backslash
_FALLBACK = HOME / "keys.json"
KEYCHAIN = sys.platform == "darwin" and os.getenv("PARKUR_KEYS") != "file"


def _service(pid):
    # EVREN keys are shared with other local tools through one Keychain item.
    return ("evren-api-key", "evren") if pid == "evren" else (f"parkur-{pid}", "parkur")


def key_variable(pid):
    return "PARKUR_KEY_" + pid.upper().replace("-", "_")


def get_key(pid):
    if key := os.getenv(key_variable(pid), "").strip():
        return key
    if KEYCHAIN:
        s, a = _service(pid)
        p = subprocess.run(["security", "find-generic-password", "-s", s, "-a", a, "-w"], capture_output=True, text=True)
        return p.stdout.strip() if p.returncode == 0 else ""
    return json.loads(_FALLBACK.read_text()).get(pid, "") if _FALLBACK.exists() else ""


def set_key(pid, key):
    if not _SAFE.fullmatch(key):
        raise ValueError(tr("Anahtar boşluk ya da geçersiz karakter içeriyor."))
    if KEYCHAIN:
        s, a = _service(pid)
        # through stdin, so the key never shows in the process list
        subprocess.run(["security", "-i"], input=f'add-generic-password -U -s {s} -a {a} -w "{key}"\n', text=True, capture_output=True)
        if get_key(pid) != key:
            raise ValueError(tr("Anahtar Keychain'e yazılamadı."))
        return
    data = json.loads(_FALLBACK.read_text()) if _FALLBACK.exists() else {}
    data[pid] = key
    fd = os.open(_FALLBACK, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)


def del_key(pid):
    if pid == "evren":
        return  # shared with other tools
    if KEYCHAIN:
        s, a = _service(pid)
        subprocess.run(["security", "delete-generic-password", "-s", s, "-a", a], capture_output=True)
    elif _FALLBACK.exists():
        data = json.loads(_FALLBACK.read_text())
        data.pop(pid, None)
        _FALLBACK.write_text(json.dumps(data))  # keeps the 0600 mode
