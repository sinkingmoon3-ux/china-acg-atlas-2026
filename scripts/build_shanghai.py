"""Shanghai directory atlas: explicit venue aliases, sourced geocodes, no invented locations."""
import json,re
from pathlib import Path
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'dist/data/dataset.json').read_text(encoding='utf8'))
geo=json.loads((R/'data/shanghai_geocodes.json').read_text(encoding='utf8'))
groups=[('上海新国际博览中心','新国际博览'),('国家会展中心 上海','国家会展中心'),('上海世博展览馆','世博展览馆'),('上海世贸商城','世贸商城|世贸展馆'),('上海跨国采购会展中心','跨国采购'),('上海光大会展中心','光大会展'),('上海木文化博物馆','木文化博物馆'),('万代南梦宫上海文化中心','万代南梦宫'),('上海诺宝中心酒店','诺宝|漕宝路1688'),('上海宝丰联大酒店','宝丰联大'),('上海宝龙美术馆','宝龙美术馆'),('上海影城','上海影城'),('上海智慧湾科创园','智慧湾|呼青路158')]
groups.append(('梅赛德斯奔驰文化中心','梅赛德斯|梅賽德斯|奔驰文化中心|Mercedes'))
venues={};events=[]
for raw in d['directory']:
 if raw['city']!='上海市':continue
 e=dict(raw);a=e['address'];name=next((n for n,p in groups if re.search(p,a)),a or '地址缺失')
 e['venue']=name;e['located']=False
 if name not in venues:
  candidates=geo.get(name,[])
  tokens={'梅赛德斯奔驰文化中心':'文化中心','上海新国际博览中心':'新国际博览','国家会展中心 上海':'国家会展中心','上海世博展览馆':'世博展览馆','上海世贸商城':'世贸商城','上海诺宝中心酒店':'诺宝','上海宝丰联大酒店':'宝丰联大','上海宝龙美术馆':'宝龙美术馆','上海影城':'上海影城','上海智慧湾科创园':'智慧湾','上海跨国采购会展中心':'跨国采购','上海光大会展中心':'光大','上海木文化博物馆':'木文化','万代南梦宫上海文化中心':'万代南梦宫'}
  match=next((x for x in candidates if (tokens.get(name,name) in x['display_name'] or name=='上海影城' and 'Shanghai Film Art Center' in x['display_name']) and x.get('category')!='highway' and x.get('type') not in ('hospital','sports_centre') and 30.6<float(x['lat'])<31.9 and 120.8<float(x['lon'])<122),None)
  venues[name]=dict(name=name,lat=float(match['lat']) if match else None,lon=float(match['lon']) if match else None,source='https://www.openstreetmap.org/'+match['osm_type']+'/'+str(match['osm_id']) if match else None,geocode_label=match['display_name'] if match else None)
 e['located']=venues[name]['lat'] is not None;events.append(e)
shops=[]
for s in d['spaces']:
 if s['city']!='上海市':continue
 s=dict(s);key='美罗城' if '美罗城' in s['name'] else '五角场万达广场' if '万达' in s['name'] else '百联ZX造趣场' if '五角场' in s['name'] else '百联ZX创趣场'
 matches=geo.get(key,[]);token={'美罗城':'美罗城','五角场万达广场':'万达广场','百联ZX创趣场':'百联ZX','百联ZX造趣场':'百联'}[key]
 match=next((x for x in matches if token in x['display_name'] and x.get('category')!='highway' and 30.6<float(x['lat'])<31.9 and 120.8<float(x['lon'])<122),None)
 s.update(lat=float(match['lat']) if match else None,lon=float(match['lon']) if match else None,coordinate_note='所在商场代表点，不是楼层店门坐标',coordinate_source='https://www.openstreetmap.org/'+match['osm_type']+'/'+str(match['osm_id']) if match else None);shops.append(s)
performances=[]
for e in d['events']:
 if e['event_id']!='bml-2016':continue
 e=dict(e);e.update(venue='梅赛德斯奔驰文化中心',address='上海梅赛德斯奔驰文化中心',located=False,is_online='false');performances.append(e)
if performances:
 match=next(iter(geo.get('梅赛德斯奔驰文化中心',[])),None)
 if match and '文化中心' in match['display_name']:
  venues['梅赛德斯奔驰文化中心']=dict(name='梅赛德斯奔驰文化中心',lat=float(match['lat']),lon=float(match['lon']),source='https://www.openstreetmap.org/'+match['osm_type']+'/'+str(match['osm_id']),geocode_label=match['display_name']);performances[0]['located']=True
out=dict(events=events,performances=performances,shops=shops,venues=list(venues.values()),meta=dict(window='2016—2025',source='Koyomi.Today历史目录；补充演出来自举办证据表，店铺来自品牌目录',coordinate_source='OpenStreetMap / Nominatim',coordinate_note='场馆或商场代表点，不是楼层店门或舞台精确位置。其他记录不猜位置。',note='目录记录不等于核实举办；当前店铺不回填历史年份。'))
(R/'dist/data/shanghai.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print(dict(events=len(events),address_groups=len(venues),located_venues=sum(v['lat'] is not None for v in venues.values()),located_events=sum(e['located'] for e in events)))
