"""Minimal public facts from a publisher's activity-store endpoint; no opaque fields published."""
import json,re,csv,hashlib,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]
SOURCE='https://wechat.bandainamcotoyshobbysh.com/H5/store.php?id=367'
def run():
 j=json.loads((R/'.cache/yrd/bandai.json').read_text(encoding='utf8'))
 registry=json.loads((R/'data/city_registry.json').read_text(encoding='utf8'))
 cities={r['name'] for r in registry if r['provinceCode'] in ['32','33','34']}|{'上海市'}
 city_lookup={x['City']:x['CityName'] for x in j['cityList']}
 province_ids={'104':'上海市','111':'江苏省','112':'浙江省','113':'安徽省'}
 rows=[];seen=set();rejected=[]
 for x in j['data']:
  province=province_ids.get(x.get('province'))
  address=x.get('address') or '';name=x.get('name') or ''
  if not province:
   m=re.match(r'^(上海|江苏|浙江|安徽)',address)
   if not m:continue
   province={'上海':'上海市','江苏':'江苏省','浙江':'浙江省','安徽':'安徽省'}[m[1]]
  city=city_lookup.get(x.get('city'))
  if city not in cities:
   full=[c for c in cities if c in address]
   city=full[0] if len(full)==1 else city or '城市归属待核'
  identity=re.sub(r'\s+','',name+'|'+address).casefold()
  if identity in seen:continue
  seen.add(identity)
  lat,lon=None,None;raw_lat,raw_lon=None,None
  try:
   raw_lon,raw_lat=float(x['lng']),float(x['lat'])
   if not (114.8<raw_lon<123 and 27<raw_lat<35.5):raise ValueError('outside YRD bounding box')
   # The publisher does not declare a CRS. Cross-checks show that blindly applying
   # a GCJ inverse can worsen the position; do not certify these as WGS84 points.
  except (KeyError,ValueError,TypeError):rejected.append(dict(name=name,reason='坐标缺失或超出区域外包范围'));lat,lon=None,None
  if re.search(r'谷|次元|动漫|漫魂|IPSTAR|潮玩星球|三月兽|animate|安利美特|模玩|一番|秋叶|秋葉',name,re.I):kind='acg_store'
  elif re.search(r'X11|GETOY|酷乐潮玩|TOP.?TOY|玩具|潮玩|模型|积木',name,re.I):kind='toy_collection'
  else:kind='general_retail'
  rows.append(dict(space_id='bandai-'+hashlib.sha256(identity.encode()).hexdigest()[:14],name=name,address=address,province=province,city=city,category=kind,retail_type=kind,status='publisher_sales_listing',lat=lat,lon=lon,raw_lon=raw_lon,raw_lat=raw_lat,raw_crs='not_declared',coordinate_source=SOURCE,source_url=SOURCE,retrieved_at='2026-12-04',coordinate_note='官方名单附带自动定位，坐标系未声明；未直接认证为WGS84。只有独立匹配场馆/商场后才给出正式图钉，其余原定位单独标为待核参考。',evidence_note='一番赏《世界之外 启航》发售前门店名单，不能证明当前营业、即时有货或专营二次元；综合零售店单独分类。'))
 (R/'data/yrd_retail.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
 with (R/'data/yrd_retail.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 audit=dict(source=SOURCE,endpoint='POST /H5/getActivityStore; ntype=367; no location or identity sent',retrieved_at='2026-12-04',national_source_records=len(j['data']),yrd_records=len(rows),types=dict(collections.Counter(r['retail_type'] for r in rows)),provinces=dict(collections.Counter(r['province'] for r in rows)),missing_coordinates=rejected,raw_data_sha256=hashlib.sha256((R/'.cache/yrd/bandai.json').read_bytes()).hexdigest(),note='地图位置是发布方自动定位结果，不是本项目逐点认证；未发布aek等无关字段。')
 (R/'data/yrd_retail_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
 print(json.dumps(audit,ensure_ascii=False))
if __name__=='__main__':run()
