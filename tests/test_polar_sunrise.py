"""An allowed near-polar location can still lack a refracted sunrise/sunset.

The report and day Panchang must give a clean explanation; astronomical natal
positions, which do not require this sunrise, should remain available.
All requests use synthetic details and make no external payment calls.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
from fastapi.testclient import TestClient

client = TestClient(app.app)
base = dict(name='Fictional polar case', date='2024-06-21', time='12:00',
            lat=66.0, lon=25.0, tz=3.0)
for route in ('/api/report', '/api/panchang'):
    r = client.post(route, json=base)
    assert r.status_code == 422, (route, r.status_code)
    assert r.json()['error'] == 'sunrise_unavailable'
    assert 'Sunrise or sunset is unavailable' in r.json()['detail']
    assert base['name'] not in r.text and '4713' not in r.text

r = client.post('/api/facts', json=base)
assert r.status_code == 200 and len(r.json()['facts']['planets']) == 9, r.status_code
assert client.post('/api/birth-tools/names', json=base).status_code == 200

regular = dict(base, lat=28.6139, lon=77.209, tz=5.5)
r = client.post('/api/panchang', json=regular)
assert r.status_code == 200 and r.json()['sunrise'] != r.json()['sunset']
assert client.post('/api/report', json=regular).status_code == 200
print('PASS honest near-polar sunrise error, regular Panchang/report, and near-polar natal positions still available')
