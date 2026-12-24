import json, sqlite3
import pandas as pd

def _f(x):
    return None if pd.isna(x) else float(x)

class SqliteGeoRepo:
    def __init__(self, geo_path: str, acs_path: str):
        self.db = sqlite3.connect(f'file:{geo_path}?mode=ro', uri=True, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.acs = pd.read_csv(acs_path, dtype={'tract_geoid': str}).set_index('tract_geoid')

    def tiers(self, t):
        r = self.db.execute('SELECT * FROM bdc_tract_tiers WHERE tract_geoid=?', (t,)).fetchone()
        return dict(r) if r else None

    def providers(self, t):
        q = ('SELECT brand_name, technology, locations, max_down, max_up FROM bdc_tract_providers '
             'WHERE tract_geoid=? ORDER BY locations DESC LIMIT 10')
        return [dict(r) for r in self.db.execute(q, (t,))]

    def area_context(self, t):
        if t not in self.acs.index:
            return None
        a = self.acs.loc[t]
        return {'tract_geoid': t, 'households': _f(a['hh_total']), 'pct_no_internet': _f(a['pct_no_internet']),
                'pct_broadband': _f(a['pct_broadband']), 'tiers': self.tiers(t)}

class SqliteOutbox:
    def __init__(self, path: str):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute('CREATE TABLE IF NOT EXISTS outbox(ticket_id TEXT PRIMARY KEY, payload TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)')

    def put(self, ticket_id, payload):
        cur = self.db.execute('INSERT OR IGNORE INTO outbox(ticket_id, payload) VALUES (?, ?)', (ticket_id, json.dumps(payload)))
        self.db.commit()
        return cur.rowcount == 1