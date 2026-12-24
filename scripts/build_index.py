import pathlib
import numpy as np
from triage_copilot.config import Settings
from triage_copilot.adapters.embeddings import build_embedder
from triage_copilot.adapters.store_sqlite import SqliteHybridStore
from triage_copilot.rag.chunking import load_runbooks, chunk

s = Settings()
rows = []
for meta, body in load_runbooks():
    for cid, text in chunk(meta, body):
        rows.append((cid, meta['id'], meta['title'], meta['category'], text))
vecs = build_embedder(s).embed_documents([r[4] for r in rows]).astype(np.float32)
path = pathlib.Path(s.index_path)
path.unlink(missing_ok=True)
db = SqliteHybridStore.create(str(path))
for r, v in zip(rows, vecs):
    db.execute('INSERT INTO chunks VALUES (?,?,?,?,?,?)', (*r, v.tobytes()))
    db.execute('INSERT INTO chunks_fts(chunk_id, title, text) VALUES (?,?,?)', (r[0], r[2], r[4]))
db.execute('INSERT INTO meta VALUES (?, ?)', ('embed_model', s.embed_model if s.embed_provider == 'fastembed' else 'bedrock'))
db.commit()
print(len(rows), 'chunks, dim', vecs.shape[1])