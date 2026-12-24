import json, sqlite3
import pandas as pd

def test_acs_geoids():
    df = pd.read_csv('data/processed/acs_tract_internet.csv', dtype={'tract_geoid': str})
    assert df['tract_geoid'].str.len().eq(11).all()

def test_bdc_tiers_partition_locations():
    con = sqlite3.connect('data/processed/serviceability.sqlite')
    bad = con.execute('SELECT count(*) FROM bdc_tract_tiers WHERE served + unserved + underserved != locations').fetchone()[0]
    assert bad == 0

def test_synthetic_has_no_pii_columns():
    cols = set(pd.read_csv('data/synthetic/accounts_legacy.csv').columns)
    assert not (cols & {'name', 'email', 'phone', 'address', 'ssn'})

def test_gold_references_existing_runbooks():
    import pathlib
    ids = {p.stem.split('_')[0] for p in pathlib.Path('data/runbooks').glob('RB-*.md')}
    gold = [json.loads(l) for l in open('data/eval/gold.jsonl')]
    assert all(d in ids for g in gold for d in g['gold_docs'])