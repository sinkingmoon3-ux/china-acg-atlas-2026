import json
from pathlib import Path

p=Path(__file__).resolve().parents[1]/'dist/data/dataset.json'
d=json.loads(p.read_text(encoding='utf-8'))
assert d['years']==list(range(2016,2026))
assert len({e['event_id'] for e in d['events']})==len(d['events'])
assert all(e['source_url'].startswith('http') for e in d['events'])
assert all(s['source_url'].startswith('http') for s in d['spaces'])
assert all(r['heat_score'] is None and r['space_count'] is None for r in d['annual']), 'Current spaces must not populate historical years'
assert all(r['activity_days'] is None for r in d['annual'] if r['coverage_status']=='missing')
assert all(c['lon'] is None or (-180<=c['lon']<=180 and -90<=c['lat']<=90) for c in d['cities'])
assert d['meta']['annual_composite_available'] is False
assert len(d['cities'])>300, 'The city registry must retain places without observations'
assert len(d['annual'])==len(d['cities'])*10
assert max(r['activity_score'] or 0 for r in d['annual'])==100
xiamen=next(r for r in d['annual'] if r['city']=='厦门市' and r['year']==2025)
assert xiamen['activity_days']==1, 'Only the 2025 opening date belongs to the observation window'
assert not any(r['year']==2026 for r in d['annual'])
assert all(r['heat_score'] is None for r in d['overview'] if r['activity_days'] is None or r['space_count'] is None)
assert all(abs(r['heat_score']-(.7*r['activity_score']+.3*r['space_score']))<1e-8 for r in d['overview'] if r['heat_score'] is not None)
assert all(e['event_id']!='cicaf-2025' or e['status']=='held_dates_conflict' for e in d['events'])
assert len({r['event_id'] for r in d['directory']})==len(d['directory'])
assert all(not r['map_eligible'] for r in d['directory'] if r['is_online']=='true' or not r['city'] or r['status']=='directory_cancelled_or_postponed')
assert all(r['activity_days'] is None or r['activity_days']>0 for r in d['directory_annual'])
assert all(r['city'] in {c['name'] for c in d['cities']} for r in d['directory'] if r['map_eligible'])
assert all(r['heat_score'] is None for r in d['directory_overview'] if r['activity_days'] is None or r['space_count'] is None)
print('PASS: provenance, uniqueness, missingness, chronology, and historical-space safeguards')

assert all(not s['count_eligible'] for s in d['spaces'] if s['status']=='possible_duplicate')
assert len([r for r in d['directory'] if r['map_eligible']])==d['meta']['directory_diagnostics']['eligible_records']
print('PASS: directory exclusions, source counts, and ambiguous-space safeguard')
