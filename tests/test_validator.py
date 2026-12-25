import json, pathlib
from triage_copilot.tools.core import validate_subscriber_csv

def test_validator_matches_seeded_defects():
    csv_text = pathlib.Path('data/synthetic/accounts_legacy.csv').read_text()
    manifest = json.loads(pathlib.Path('data/synthetic/defect_manifest.json').read_text())
    res = validate_subscriber_csv(csv_text)
    assert res['ok'] is False
    by_col = {}
    for f in res['failures']:
        by_col[f['column']] = by_col.get(f['column'], 0) + f['count']
    expected = {'duplicate_acct': 'acct_no', 'bad_zip': 'zip', 'plan_alias': 'plan_cd',
                'bad_date': 'install_dt', 'missing_tract': 'tract_geoid'}
    for defect, col in expected.items():
        assert by_col.get(col, 0) >= manifest[defect], (defect, by_col)