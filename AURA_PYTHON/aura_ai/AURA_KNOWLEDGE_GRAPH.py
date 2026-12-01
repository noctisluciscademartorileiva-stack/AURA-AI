"""Lightweight explicit knowledge graph for explainable RAG expansion."""
import sqlite3, time
from contextlib import contextmanager
from .learning_common import data_root

class AuraKnowledgeGraph:
    def __init__(self, path=None):
        self.path=str(path or data_root()/"knowledge_graph.sqlite3")
        with self._db() as db:
            db.execute("CREATE TABLE IF NOT EXISTS nodes(id TEXT PRIMARY KEY,label TEXT NOT NULL,kind TEXT NOT NULL,source TEXT NOT NULL,updated REAL NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS edges(source_id TEXT NOT NULL,relation TEXT NOT NULL,target_id TEXT NOT NULL,source_ref TEXT NOT NULL,created REAL NOT NULL,PRIMARY KEY(source_id,relation,target_id))")
            db.execute("CREATE INDEX IF NOT EXISTS edges_target ON edges(target_id)")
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
    def add_node(self,node_id,label,kind="concept",source="user"):
        node_id=str(node_id).strip()[:200]; label=str(label).strip()[:1000]
        if not node_id or not label: raise ValueError("Node id and label are required.")
        with self._db() as db:
            db.execute("INSERT INTO nodes VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET label=excluded.label,kind=excluded.kind,source=excluded.source,updated=excluded.updated",
                (node_id,label,str(kind)[:100],str(source)[:2000],time.time()))
        return {"id":node_id,"label":label,"kind":kind}
    def add_edge(self,source_id,relation,target_id,source_ref="user"):
        relation=str(relation).strip()[:200]
        if not relation: raise ValueError("Relation is required.")
        with self._db() as db:
            for node_id in (source_id,target_id):
                if not db.execute("SELECT 1 FROM nodes WHERE id=?",(str(node_id),)).fetchone():
                    raise ValueError("Both graph nodes must exist before adding a relation.")
            db.execute("INSERT OR REPLACE INTO edges VALUES(?,?,?,?,?)",(str(source_id),relation,str(target_id),str(source_ref)[:2000],time.time()))
        return {"source":source_id,"relation":relation,"target":target_id}
    def search(self,query,limit=10):
        terms=[x.strip() for x in str(query).split() if len(x.strip())>1][:10]
        if not terms: return []
        clauses=" OR ".join(["label LIKE ? OR id LIKE ?" for _ in terms])
        params=[]
        for term in terms: params.extend(["%"+term+"%","%"+term+"%"])
        with self._db() as db:
            rows=db.execute("SELECT id,label,kind,source FROM nodes WHERE "+clauses+" LIMIT ?",params+[max(1,min(int(limit),50))]).fetchall()
        return [{"id":r[0],"label":r[1],"kind":r[2],"source":r[3]} for r in rows]
    def neighborhood(self,node_id,depth=1,limit=100):
        depth=max(1,min(int(depth),3)); limit=max(1,min(int(limit),500)); seen={str(node_id)}; frontier={str(node_id)}; edges=[]
        with self._db() as db:
            for _ in range(depth):
                if not frontier: break
                marks=",".join("?" for _ in frontier); params=list(frontier)
                rows=db.execute(f"SELECT source_id,relation,target_id,source_ref FROM edges WHERE source_id IN ({marks}) OR target_id IN ({marks}) LIMIT ?",params+params+[limit]).fetchall()
                nxt=set()
                for row in rows:
                    edges.append({"source":row[0],"relation":row[1],"target":row[2],"source_ref":row[3]})
                    for item in (row[0],row[2]):
                        if item not in seen: seen.add(item); nxt.add(item)
                frontier=nxt
                if len(edges)>=limit: break
            nodes=[]
            if seen:
                marks=",".join("?" for _ in seen)
                nodes=[{"id":r[0],"label":r[1],"kind":r[2],"source":r[3]} for r in db.execute(f"SELECT id,label,kind,source FROM nodes WHERE id IN ({marks})",list(seen)).fetchall()]
        return {"nodes":nodes,"edges":edges[:limit]}
GRAPH=AuraKnowledgeGraph()
