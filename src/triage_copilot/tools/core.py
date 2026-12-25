import io
import pandas as pd
try:
    import pandera.pandas as pa
except ImportError:
    import pandera as pa

SCHEMA = pa.DataFrameSchema({
    'acct_no': pa.Column(str, unique=True),
    'zip': pa.Column(str, pa.Check.str_matches(r'^[0-9]{5}$')),
    'plan_cd': pa.Column(str, pa.Check.isin(['FIB1G', 'FIB500', 'CAB200', 'DSL25'])),
    'status': pa.Column(str, pa.Check.isin(['ACTIVE', 'SUSPENDED', 'DISCONNECTED'])),
    'install_dt': pa.Column(str, pa.Check.str_matches(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$')),
    'tract_geoid': pa.Column(str, pa.Check.str_matches(r'^[0-9]{11}$')),
}, strict=False)

def validate_subscriber_csv(csv_text: str, max_samples: int = 3) -> dict:
    '''Row numbers only, never values: the report is safe to put in a prompt.'''
    df = pd.read_csv(io.StringIO(csv_text), dtype=str)
    try:
        SCHEMA.validate(df, lazy=True)
        return {'rows': len(df), 'ok': True, 'failures': []}
    except pa.errors.SchemaErrors as e:
        out = []
        for (col, chk), g in e.failure_cases.groupby(['column', 'check'], dropna=False):
            rows = [int(i) + 2 for i in g['index'].dropna().head(max_samples)]   # +2: header row, 1-based
            out.append({'column': str(col), 'rule': str(chk), 'count': int(len(g)), 'sample_rows': rows})
        return {'rows': len(df), 'ok': False, 'failures': sorted(out, key=lambda x: -x['count'])}

class Tools:
    def __init__(self, retriever, geo, outbox):
        self.retriever, self.geo, self.outbox = retriever, geo, outbox

    def search_runbooks(self, query: str, k: int = 4) -> list[dict]:
        return [{'chunk_id': h.chunk_id, 'doc_id': h.doc_id, 'title': h.title, 'text': h.text, 'score': round(h.score, 4)}
                for h in self.retriever.search(query, k)]

    def get_area_context(self, tract_geoid: str):
        return self.geo.area_context(tract_geoid)

    def lookup_serviceability(self, tract_geoid: str) -> dict:
        return {'tiers': self.geo.tiers(tract_geoid), 'providers': self.geo.providers(tract_geoid)}

    def validate_subscriber_csv(self, csv_text: str) -> dict:
        return validate_subscriber_csv(csv_text)

    def create_escalation(self, packet: dict) -> dict:
        return {'ticket_id': packet['ticket_id'], 'created': self.outbox.put(packet['ticket_id'], packet)}

def build_tools(s):
    from ..adapters.embeddings import build_embedder
    from ..adapters.store_sqlite import SqliteHybridStore
    from ..adapters.repos_sqlite import SqliteGeoRepo, SqliteOutbox
    from ..rag.retriever import Retriever
    return Tools(Retriever(SqliteHybridStore(s.index_path), build_embedder(s)),
                 SqliteGeoRepo(s.geo_path, s.acs_path), SqliteOutbox(s.outbox_path))