'''Real FCC internet-complaint counts by state and issue. No personal data.'''
import pathlib, sys
import httpx, pandas as pd

BASE = 'https://opendata.fcc.gov/resource/3xyp-aqkj.json'
COLS = 'https://opendata.fcc.gov/api/views/3xyp-aqkj/columns.json'
OUT = pathlib.Path('data/processed'); OUT.mkdir(parents=True, exist_ok=True)

cols = [c['fieldName'] for c in httpx.get(COLS, timeout=60).json()]
print('FCC columns:', cols)
for need in ('issue_type', 'issue', 'state'):
    if need not in cols:
        sys.exit(f'column {need} not found; edit the query below to match the printout')

params = {'$select': 'state, issue, count(*) as n', '$where': "issue_type = 'Internet'", '$group': 'state, issue', '$limit': 50000}
rows = httpx.get(BASE, params=params, timeout=120).json()
df = pd.DataFrame(rows); df['n'] = df['n'].astype(int)
df = df[df['issue'].notna() & (df['issue'] != '')]
df.to_csv(OUT / 'fcc_internet_issue_mix.csv', index=False)
print(df.groupby('issue')['n'].sum().sort_values(ascending=False).head(25))