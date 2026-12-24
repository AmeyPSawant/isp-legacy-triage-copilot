import re, sqlite3
import numpy as np
from ..ports import Hit

class SqliteHybridStore:
    def __init__(self, path: str):
        self.db = sqlite3.connect(f'file:{path}?mode=ro', uri=True, check_same_thread=False)
        rows = self.db.execute('SELECT chunk_id, doc_id, title, text, embedding FROM chunks').fetchall()
        self.meta = [r[:4] for r in rows]
        self.mat = np.vstack([np.frombuffer(r[4], dtype=np.float32) for r in rows])
        self.idx = {m[0]: i for i, m in enumerate(self.meta)}

    @staticmethod
    def create(path: str):
        db = sqlite3.connect(path)
        db.executescript('''
        CREATE TABLE chunks(chunk_id TEXT PRIMARY KEY, doc_id TEXT, title TEXT, category TEXT, text TEXT, embedding BLOB);
        CREATE VIRTUAL TABLE chunks_fts USING fts5(chunk_id UNINDEXED, title, text);
        CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);''')
        return db

    def search(self, query, query_vec, k=4):
        sims = self.mat @ query_vec.astype(np.float32)
        vec_rank = [int(i) for i in np.argsort(-sims)[:20]]
        terms = ' OR '.join(re.findall(r'[a-z0-9]{3,}', query.lower())[:40])
        kw = []
        if terms:
            kw = [r[0] for r in self.db.execute(
                'SELECT chunk_id FROM chunks_fts WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts) LIMIT 20', (terms,))]
        score = {}
        for r, i in enumerate(vec_rank):
            score[i] = score.get(i, 0) + 1 / (60 + r)
        for r, cid in enumerate(kw):
            i = self.idx[cid]
            score[i] = score.get(i, 0) + 1 / (60 + r)
        top = sorted(score.items(), key=lambda kv: -kv[1])[:k]
        return [Hit(*self.meta[i], score=float(s)) for i, s in top]