import os, pathlib
import httpx, pandas as pd

FIPS = os.getenv('STATE_FIPS', '50')
VARS = {'B28002_001E': 'hh_total', 'B28002_002E': 'hh_with_sub',
        'B28002_004E': 'hh_broadband', 'B28002_013E': 'hh_no_internet'}
r = httpx.get('https://api.census.gov/data/2024/acs/acs5', timeout=120, params={
    'get': 'NAME,' + ','.join(VARS), 'for': 'tract:*',
    'in': [f'state:{FIPS}', 'county:*'], 'key': os.environ['CENSUS_API_KEY']})
r.raise_for_status()
head, *rows = r.json()
df = pd.DataFrame(rows, columns=head).rename(columns=VARS)
for c in VARS.values():
    df[c] = pd.to_numeric(df[c], errors='coerce')
    df[c] = df[c].where(df[c] >= 0)          # Census uses large negative sentinels for missing
df['tract_geoid'] = df['state'] + df['county'] + df['tract']
df['pct_no_internet'] = (df['hh_no_internet'] / df['hh_total']).round(4)
df['pct_broadband'] = (df['hh_broadband'] / df['hh_total']).round(4)
pathlib.Path('data/processed').mkdir(parents=True, exist_ok=True)
df.to_csv('data/processed/acs_tract_internet.csv', index=False)
print(len(df), 'tracts')