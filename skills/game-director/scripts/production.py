"""Common local storage for build evidence and production jobs. Python 3.10+."""
import hashlib
import json
import math
import os
import shutil
import sqlite3
import stat
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


def require(ok, why):
    if not ok:
        raise ValueError(why)


def canonical(obj):
    return json.dumps(obj, allow_nan=False, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def read(path):
    def unique(pairs):
        result = dict(pairs)
        require(len(pairs) == len(result), 'duplicate JSON key')
        return result
    obj = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)
    canonical(obj)
    return obj


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def label(s):
    require(isinstance(s, str) and s.strip(), 'nonempty text required')
    return s


def fingerprint(src):
    """Fingerprint a staged build or source artifact. Reject special files/links."""
    src = Path(src)
    require(src.exists() and not src.is_symlink(), f'invalid input {src}')
    records = []
    size = 0
    for p in sorted(src.rglob('*')) if src.is_dir() else [src]:
        require(not p.is_symlink(), 'stage ordinary files only')
        if p.is_dir():
            continue
        require(stat.S_ISREG(p.lstat().st_mode), f'unsupported file {p}')
        rel = p.relative_to(src).as_posix()
        require(not any(t in {'.git','.ssh','node_modules'} or t.startswith('.env')
                        for t in (p.relative_to(src).parts or (p.name,))), 'stage only build or input files')
        h = hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda: f.read(1048576), b''):
                h.update(chunk)
                size += len(chunk)
        records.append([rel, h.hexdigest(), bool(p.stat().st_mode & 0o111)])
    require(records, 'empty artifact')
    return {'sha256': digest(records), 'bytes': size, 'files': len(records)}


def stage(root, src):
    root, src = Path(root).resolve(), Path(src)
    require(not root.is_relative_to(src.resolve()), 'keep the ledger outside the source')
    meta = fingerprint(src)
    folder = root / 'snapshots' / meta['sha256']
    target = folder / 'artifact'
    if not folder.exists():
        folder.parent.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(dir=folder.parent))
        try:
            clone(src, tmp/'artifact')
            require(fingerprint(tmp/'artifact') == meta, 'source changed while staging')
            try:
                tmp.rename(folder)
            except OSError:
                if not folder.is_dir():
                    raise
        finally:
            if tmp.exists():
                shutil.rmtree(tmp)
    require(fingerprint(target) == meta, 'snapshot corruption')
    return meta


def clone(src, dest):
    src, dest = Path(src), Path(dest)
    require(not dest.exists() and not dest.is_symlink(), 'restore to a new path')
    require(not dest.resolve().is_relative_to(src.resolve()), 'destination inside snapshot')
    dest.parent.mkdir(exist_ok=True, parents=True)
    if src.is_dir():
        shutil.copytree(src, dest, symlinks=True)
    else:
        with dest.open('xb') as out, src.open('rb') as inp:
            shutil.copyfileobj(inp, out)
        shutil.copymode(src, dest)


def snapshot(root, meta):
    key=meta['sha256']
    require(len(key)==64 and set(key)<=set('0123456789abcdef'), 'invalid snapshot ID')
    path = Path(root)/'snapshots'/key/'artifact'
    require(fingerprint(path)==meta, 'damaged retained artifact')
    return path


@contextmanager
def update(root, domain, key):
    """Serialise state transitions. A process exit cannot produce a half-written record."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(root/'production.sqlite', timeout=20)
    try:
        with db:
            db.execute('CREATE TABLE IF NOT EXISTS records (domain TEXT, id TEXT, data TEXT, PRIMARY KEY(domain,id))')
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT data FROM records WHERE domain=? AND id=?',(domain,key)).fetchone()
            data = json.loads(row[0]) if row else {}
            yield data
            if data and (not row or canonical(data) != row[0]):
                db.execute('INSERT OR REPLACE INTO records VALUES(?,?,?)',(domain,key,canonical(data)))
    finally:
        db.close()


def show(value):
    print(json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2))

