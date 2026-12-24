'''Aggregate FCC BDC fixed availability to census tracts (BEAD-style tiers).'''
import os, pathlib, sqlite3
import duckdb

AS_OF = os.getenv('BDC_AS_OF', 'unknown')   # in PowerShell, set $env:BDC_AS_OF='2025-12-31' (the date you chose) before you run it
con = duckdb.connect()
# FCC BDC CSVs quote fields that contain commas, so set quote and escape explicitly.
con.execute('''
CREATE TABLE avail AS
SELECT provider_id, brand_name, technology, location_id,
       max_advertised_download_speed AS dl, max_advertised_upload_speed AS ul,
       substr(CAST(block_geoid AS VARCHAR), 1, 11) AS tract_geoid
FROM read_csv_auto('data/raw/bdc/*.csv',
                   quote='"', escape='"', sample_size=-1,
                   types={'block_geoid': 'VARCHAR', 'location_id': 'VARCHAR',
                          'provider_id': 'VARCHAR', 'brand_name': 'VARCHAR'})
WHERE business_residential_code IN ('R', 'X')
''')
# Tiers ignore satellite (60, 61) and unlicensed fixed wireless (70), as BEAD-style counts do.
# Verify the technology codes in the spec PDF before you publish any claim.
con.execute('''
CREATE TABLE loc AS
SELECT location_id, any_value(tract_geoid) AS tract_geoid,
  coalesce(max(CASE WHEN technology NOT IN (60, 61, 70) THEN dl END), 0) AS dl,
  coalesce(max(CASE WHEN technology NOT IN (60, 61, 70) THEN ul END), 0) AS ul
FROM avail GROUP BY location_id
''')
tiers = con.execute('''
SELECT tract_geoid, count(*) AS locations,
  sum(CASE WHEN dl >= 100 AND ul >= 20 THEN 1 ELSE 0 END) AS served,
  sum(CASE WHEN NOT (dl >= 100 AND ul >= 20) AND (dl < 25 OR ul < 3) THEN 1 ELSE 0 END) AS unserved,
  sum(CASE WHEN NOT (dl >= 100 AND ul >= 20) AND NOT (dl < 25 OR ul < 3) THEN 1 ELSE 0 END) AS underserved
FROM loc GROUP BY tract_geoid
''').df()
prov = con.execute('''
SELECT tract_geoid, provider_id, any_value(brand_name) AS brand_name, technology,
       count(*) AS locations, max(dl) AS max_down, max(ul) AS max_up
FROM avail GROUP BY tract_geoid, provider_id, technology
''').df()

out = pathlib.Path('data/processed/serviceability.sqlite')
db = sqlite3.connect(out)
tiers.to_sql('bdc_tract_tiers', db, if_exists='replace', index=False)
prov.to_sql('bdc_tract_providers', db, if_exists='replace', index=False)
db.execute('CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT)')
db.execute('INSERT OR REPLACE INTO meta VALUES (?, ?)', ('bdc_as_of', AS_OF))
db.commit()
print(out.stat().st_size // 1024, 'KB')   # keep this well under 50 MB; commit it