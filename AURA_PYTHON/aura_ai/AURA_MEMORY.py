"""Persistent knowledge memory with transparent source metadata and lightweight retrieval."""
import sqlite3, time
from contextlib import contextmanager
from .learning_common import data_root

class AuraMemory:
    def __init__(self, path=None):
        self.path = str(path or data_root() / "knowledge.sqlite3")
        with self._db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS memories(
                id INTEGER PRIMARY KEY, text TEXT NOT NULL, source TEXT, domain TEXT,
                created REAL NOT NULL, metadata TEXT NOT NULL DEFAULT '{}')""")
            db.execute("CREATE INDEX IF NOT EXISTS memories_domain ON memories(domain)")
    @contextmanager
    def _db(self):
        db = sqlite3.connect(self.path)
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
    def add(self, text, source="user", domain="general", metadata=None):
        text = str(text or "").strip()
        if not text or len(text) > 2_000_000: raise ValueError("Memory must contain 1-2,000,000 characters.")
        with self._db() as db:
            cur = db.execute("INSERT INTO memories(text,source,domain,created,metadata) VALUES(?,?,?,?,?)",
                (text, str(source)[:2000], str(domain)[:100], time.time(),
                 __import__("json").dumps(metadata or {}, ensure_ascii=False)))
            return cur.lastrowid
    def search(self, query, limit=8, domain=None):
        terms = [x.lower() for x in str(query).split() if len(x) > 1][:20]
        limit = max(1, min(int(limit), 50))
        sql = "SELECT id,text,source,domain,created FROM memories"
        args=[]
        if domain: sql += " WHERE domain=?"; args.append(str(domain))
        with self._db() as db: rows=db.execute(sql+" ORDER BY created DESC LIMIT 5000", args).fetchall()
        scored=[]
        for row in rows:
            body=row[1].lower(); score=sum(body.count(t) for t in terms)
            if score: scored.append((score,row))
        scored.sort(key=lambda x:(x[0],x[1][4]), reverse=True)
        return [{"id":r[0],"text":r[1],"source":r[2],"domain":r[3],"created":r[4],"score":s}
                for s,r in scored[:limit]]
    def semantic_search(self, query, model_path, limit=8):
        from pathlib import Path
        model_path=Path(model_path).expanduser().resolve()
        if not model_path.exists(): raise FileNotFoundError("Provide a locally installed embedding model directory.")
        try: from sentence_transformers import SentenceTransformer
        except ImportError as exc: raise RuntimeError("Install the training extras for semantic embeddings.") from exc
        with self._db() as db: rows=db.execute("SELECT id,text,source,domain,created FROM memories ORDER BY created DESC LIMIT 5000").fetchall()
        if not rows: return []
        model=SentenceTransformer(str(model_path),local_files_only=True)
        vectors=model.encode([str(query)]+[r[1] for r in rows],normalize_embeddings=True)
        scores=vectors[1:] @ vectors[0]
        ranked=sorted(zip(scores,rows),key=lambda item:float(item[0]),reverse=True)
        return [{"id":r[0],"text":r[1],"source":r[2],"domain":r[3],"created":r[4],"score":float(score)} for score,r in ranked[:max(1,min(int(limit),50))]]
    def count(self):
        with self._db() as db: return db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]

MEMORY = AuraMemory()
