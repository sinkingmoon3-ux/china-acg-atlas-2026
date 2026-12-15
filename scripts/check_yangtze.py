"""Data contracts that protect the regional atlas against plausible location/count mistakes."""
import json,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
j=json.loads((R/'dist/data/yangtze.json').read_text(encoding='utf8'))
assert len(j['cities'])==41
assert collections.Counter(c['province_code'] for c in j['cities'])=={'31':1,'32':13,'33':11,'34':16}
cities={c['id']:c for c in j['cities']}
for key,idfield in [('events','event_id'),('shops','space_id')]:
 rows=j[key];assert len({r[idfield] for r in rows})==len(rows)
 for r in rows:
  assert r['city'] in cities and r['source_url'].startswith('https://')
  if r['lat'] is not None:
   assert r['lon'] is not None and r['venue_id'] and r['coordinate_source'].startswith('https://www.openstreetmap.org/')
   assert (r['lat'],r['lon'])!=(cities[r['city']]['lat'],cities[r['city']]['lon']), 'city centroid substituted for venue'
   assert r['coordinate_quality']=='independent_building_match'
assert sum(e.get('source_kind')=='directory' for e in j['events'])==1300
assert not any('aek' in r for r in j['shops'])
e=next(e for e in j['events'] if e['event_id']=='cicaf-2022');assert e['venue']=='杭州国际博览中心'
e=next(e for e in j['events'] if e['event_id']=='cicaf-2023');assert e['venue']=='杭州白马湖国际会展中心'
for e in j['events']:
 assert '2016'<=e['start_date'][:4]<='2025'
 if 'Paradox Live ONLY' in e['name'] or 'Love Live！ ONLY' in e['name']:assert e['kind']=='expo'
zx=next(s for s in j['shops'] if '四平路2500' in s['address']);mall=next(v for v in j['venues'] if v['name']=='上海百联又一城');assert zx['venue_id']!=mall['venue_id']
for s in j['shops']:
 if s['raw_lat'] is not None and not s['venue_id']:assert s['lat'] is None
print(json.dumps(dict(events=len(j['events']),shops=len(j['shops']),data_cities=sum(c['event_records']+c['store_records']>0 for c in j['cities']),located_events=sum(e['lat'] is not None for e in j['events']),located_shops=sum(s['lat'] is not None for s in j['shops']),result='passed'),ensure_ascii=False))
