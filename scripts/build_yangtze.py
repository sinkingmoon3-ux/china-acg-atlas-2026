"""Regional venue atlas. Explicit reviewed OSM matches; publisher coordinates stay uncertain."""
import json, re, csv, collections, hashlib
from pathlib import Path
R = Path(__file__).resolve().parents[1]
def read(p): return json.loads((R/p).read_text(encoding='utf8'))
def write(p,x):
 options = {'separators': (',', ':')} if str(p) == 'dist/data/yangtze.json' else {'indent': 2}
 (R/p).write_text(json.dumps(x,ensure_ascii=False,**options),encoding='utf8')
def compact(s): return re.sub(r'[\s·・]', '', s or '')
PN={'31':'上海市','32':'江苏省','33':'浙江省','34':'安徽省'}

# Each accepted candidate was checked against its name, city, object type and address.
# Search results for roads, stations, schools and similarly named sites elsewhere are rejected.
APPROVED={n:0 for n in [
'杭州大会展中心','杭州白马湖国际会展中心','杭州顺丰创新中心','杭州工联CC','杭州湖滨银泰in77','杭州澳都大酒店','杭州龙禧福朋喜来登酒店','杭州西溪喜来登',
'南京国际博览中心','南京国际展览中心','南京太阳宫','南京鹏欣水游城','南京新街口百货商店','南京江宁金鹰',
'苏州国际博览中心','合肥滨湖国际会展中心','安徽国际会展中心','合肥百盛','合肥之心城','合肥银泰中心',
'宁波天一广场','宁波鄞州万达广场','温州国际会展中心','温州印象城MEGA','绍兴金帝银泰城','无锡太湖国际博览中心','无锡苏宁广场',
'常州国际会展中心','常州文化广场','徐州淮海国际博览中心','徐州金鹰国际购物中心','嘉兴国际会展中心','嘉兴南湖天地',
'义乌国际博览中心','义乌之心','芜湖苏宁广场','镇江苏宁广场','南通国际会展中心',
'上海白玉兰广场','上海百联又一城','上海静安大悦城','上海新世界城','上海环球港','上海梅龙镇广场','上海智慧湾科创园','上海展览中心',
'上海凯德虹口商业中心','上海中庚漫游城','上海世纪汇广场','上海维璟印象城','上海长宁来福士','上海迪士尼小镇','上海松江万达广场',
'杭州城北万象城','杭州龙湖金沙天街','苏州中心','嘉兴南湖万达广场','海宁银泰城','宣城万达广场','瑞安吾悦广场',
'上海浅水湾文化艺术中心','上海育音堂音乐公园','上海育音堂']}
APPROVED.update({'苏州尹山湖美术馆':2,'杭州滨江宝龙城':2})
OVERRIDES={
'上海白玉兰广场':r'北外滩.*白玉兰|白玉兰.*北外滩|东大名路501',
'上海环球港':r'环球港|中山北路3300',
'上海静安大悦城':r'静安大悦城|西藏北路166',
'上海中庚漫游城':r'中庚.*漫游城|闵虹路8号',
'上海育音堂音乐公园':r'育音堂音乐公园|愚园路1398',
'上海浅水湾文化艺术中心':r'浅水湾|万代南梦宫|宜昌路179',
'南京新街口百货商店':r'南京新百|新百中心|新街口百货|中山南路1号',
'南京江宁金鹰':r'江宁金鹰|金鹰GE66|双龙大道1688',
'徐州金鹰国际购物中心':r'金鹰.*彭城|彭城.*金鹰|中山北路2号',
'上海松江万达广场':r'松江.*万达|广富林路658',
'杭州湖滨银泰in77':r'湖滨银泰|in77',
'苏州中心':r'苏州中心',
'嘉兴南湖万达广场':r'南湖.*万达|广益路1108',
}

def event_kind(e):
 name=e['name']
 if re.search(r'Paradox\s*Live\s*ONLY|Love\s*Live[！!]?\s*ONLY',name,re.I): return 'expo'
 return 'music' if re.search(r'音乐会|音樂會|演唱会|演奏会|歌谣祭|音樂祭|音乐祭|live\s*tour|live.*夜场|only\s*live|\bBML\b|Macro\s*Link|MIKU\s*WITH\s*YOU',name,re.I) or ('音乐' in e.get('category','') and not re.search('ONLY',name,re.I)) else 'expo'

def run():
 d=read('dist/data/dataset.json'); cities=[dict(c,province=PN[c['province_code']]) for c in d['cities'] if c['province_code'] in PN]; citymap={c['id']:c for c in cities}
 update=read('data/yrd_20261215_sources.json')
 catalog=read('data/yrd_venue_catalog.json'); cache=read('data/yrd_geocodes.json'); venues=[]
 for c in catalog:
  if c['name'] not in APPROVED: continue
  candidates=cache.get(c['name'],[]); index=APPROVED[c['name']]
  if not isinstance(candidates,list) or len(candidates)<=index:continue
  m=candidates[index]
  assert c['city'] in m['display_name'], (c,m)
  assert m.get('category') not in ['highway','railway','aeroway'], c
  venues.append(dict(venue_id='osm-'+m['osm_type']+'-'+str(m['osm_id']),name=c['name'],city=c['city'],pattern=OVERRIDES.get(c['name'],c['pattern']),lat=float(m['lat']),lon=float(m['lon']),coordinate_source='https://www.openstreetmap.org/'+m['osm_type']+'/'+str(m['osm_id']),coordinate_label=m['display_name'],coordinate_quality='independent_building_match',coordinate_note='独立匹配的场馆／商场代表点，不是楼层店门或舞台位置'))
 # Reuse reviewed Shanghai matches; retain their OSM provenance.
 sh=read('dist/data/shanghai.json')
 for v in sh['venues']:
  if v['lat'] is None or any(x['city']=='上海市' and x['name']==v['name'] for x in venues):continue
  pattern={'上海新国际博览中心':'新国际博览','国家会展中心 上海':'国家会展中心','上海世博展览馆':'世博展览馆','上海世贸商城':'世贸商城|世贸展馆','上海跨国采购会展中心':'跨国采购','上海宝龙美术馆':'宝龙美术馆','上海影城':'上海影城','梅赛德斯奔驰文化中心':'梅赛德斯|梅賽德斯|奔驰文化中心|Mercedes'}.get(v['name'])
  if not pattern:continue
  venues.append(dict(venue_id='osm-'+v['source'].split('org/')[-1].replace('/','-'),name=v['name'],city='上海市',pattern=pattern,lat=v['lat'],lon=v['lon'],coordinate_source=v['source'],coordinate_label=v['geocode_label'],coordinate_quality='independent_building_match',coordinate_note='场馆代表点，不区分展厅或舞台'))
 # Source-reviewed mall coordinates for earlier official brand records.
 sg=read('data/shanghai_geocodes.json')
 for key,pattern in [('美罗城','美罗城|肇嘉浜路1111'),('五角场万达广场','五角场万达|邯郸路600|淞沪路77'),('百联ZX创趣场','百联ZX创趣场|南京东路340')]:
  match=next((m for m in sg.get(key,[]) if ('百联ZX' if key=='百联ZX创趣场' else key.replace('五角场','')) in m.get('display_name','') and m.get('category')!='highway' and '上海市' in m['display_name']),None)
  if not match:continue
  venues.append(dict(venue_id='osm-'+match['osm_type']+'-'+str(match['osm_id']),name=key,city='上海市',pattern=pattern,lat=float(match['lat']),lon=float(match['lon']),coordinate_source='https://www.openstreetmap.org/'+match['osm_type']+'/'+str(match['osm_id']),coordinate_label=match['display_name'],coordinate_quality='independent_building_match',coordinate_note='所在商场代表点，不是楼层店门坐标'))
 extra=read('data/yrd_geocodes_extra.json') if (R/'data/yrd_geocodes_extra.json').exists() else {}
 for query,city,name,pattern,token in [('宁波国际会议展览中心','宁波市','宁波国际会展中心','国际会展|国际会议展览','宁波国际会议展览'),('MAO Livehouse Shanghai','上海市','上海MAO Livehouse','重庆南路308|MAO.*Livehouse.*上海','MAO Livehouse'),('AIA Grand Theatre Shanghai','上海市','上海北外滩友邦大剧院','友邦大剧院|东大名路889','North Bund AIA Grand Theatre'),('百联ZX造趣场','上海市','百联ZX造趣场','ZX造趣场|四平路2500','百联ZX造趣场'),('杭州国际博览中心 萧山区','杭州市','杭州国际博览中心','国际博览中心','杭州国际博览中心'),('上海环贸iapm','上海市','环贸iapm','环贸iapm|淮海中路999','环贸iapm'),('安庆会展中心','安庆市','安庆会展中心','安庆会展中心','安庆会展中心'),('铜陵北斗星城','铜陵市','铜陵北斗星城','北斗星城','北斗星城'),('丽水国际会展中心','丽水市','丽水国际会展中心','丽水国际会展中心','丽水国际会展中心')]:
  match=next((m for m in extra.get(query,[]) if isinstance(m,dict) and token in m.get('display_name','') and city in m['display_name'] and m.get('category') not in ('highway','railway')),None) if isinstance(extra.get(query),list) else None
  if match:venues.append(dict(venue_id='osm-'+match['osm_type']+'-'+str(match['osm_id']),name=name,city=city,pattern=pattern,lat=float(match['lat']),lon=float(match['lon']),coordinate_source='https://www.openstreetmap.org/'+match['osm_type']+'/'+str(match['osm_id']),coordinate_label=match['display_name'],coordinate_quality='independent_building_match',coordinate_note='场馆代表点，不是楼层／舞台精确位置'))
 for matched in update['venues']:
  link=matched['coordinate_source']
  assert re.fullmatch(r'https://www.openstreetmap.org/(node|way|relation)/\d+',link)
  venue_id='osm-'+link.split('org/')[-1].replace('/','-')
  if not any(v['venue_id']==venue_id and v['city']==matched['city'] for v in venues):
   venues.append(dict(matched,venue_id=venue_id,coordinate_quality='independent_building_match',
                     coordinate_note='独立匹配的场馆或商场代表点，不是楼层店门或舞台位置'))
 def locate(row):
  text=compact(row.get('address','')+' '+row.get('venue','')+' '+row.get('name','') if row.get('retail_type') else row.get('address','')+' '+row.get('venue',''))
  matches=[v for v in venues if v['city']==row['city'] and re.search(compact(v['pattern']),text,re.I)]
  # Never infer one building from an ambiguous multi-venue address.
  if len({v['venue_id'] for v in matches})==1:
   v=matches[0];row.update({k:v[k] for k in ['venue_id','lat','lon','coordinate_source','coordinate_quality','coordinate_note']});row['venue']=v['name']
  else:row.update(venue_id=None,lat=None,lon=None,coordinate_quality='unlocated',coordinate_note='地址保留，未匹配到独立场馆坐标')
  row['province']=citymap[row['city']]['province']
  return row
 events=[]
 for raw in d['directory']:
  if raw['city'] not in citymap:continue
  e=dict(raw);e.update(kind=event_kind(e),source_kind='directory',sources=[e['source_url']],venue=e.get('address') or '地址缺失');events.append(locate(e))
 supplemental=[]
 for raw in d['events']:
  if raw['city'] not in citymap:continue
  e=dict(raw);eid=e['event_id'];address=''
  if eid.startswith('cj-'):address='上海新国际博览中心'
  elif eid.startswith('ccg-'):address='上海展览中心' if eid.endswith('2024') else '上海跨国采购会展中心' if eid.endswith('2025') else '上海世博展览馆'
  elif eid=='bml-2016':address='梅赛德斯奔驰文化中心'
  elif eid=='cicaf-2023':address='杭州白马湖国际会展中心';e['venue_source']='https://www.nppa.gov.cn/xxfb/ywdt/202306/t20230620_718171.html'
  elif eid=='cicaf-2022':address='杭州国际博览中心';e['venue_source']='https://www.hangzhou2022.cn/xwzx/jdxw/ttxw/202211/t20221124_53966.shtml'
  e.update(address=address,venue=address or '场馆待核',kind=event_kind(e),source_kind='curated',sources=[e['source_url']],map_eligible=e['status'] in ['held','report_recorded'])
  supplemental.append(e)
 supplemental += [dict(event_id='yrd-bml-2017-series',name='BILIBILI MACRO LINK 2017系列演唱会',city='上海市',start_date='2017-07-21',end_date='2017-07-23',activity_days=3,category='音乐与舞台演出',kind='music',address='上海梅赛德斯奔驰文化中心',venue='梅赛德斯奔驰文化中心',status='archived_schedule',source_kind='organizer_schedule',source_url='https://hk.prnasia.com/story/180354-2.shtml',sources=['https://hk.prnasia.com/story/180354-2.shtml','https://bml.bilibili.com/2017/macro-m.html'],map_eligible=True,evidence_note='主办方发布的2017系列日程：VR、SP、主场合并为一个三日系列，不重复按子活动计数；此新增条目按档期记录，不作为新增举办证据。'),dict(event_id='yrd-miku-2019',name='MIKU WITH YOU 2019 上海站',city='上海市',start_date='2019-11-02',end_date='2019-11-03',activity_days=2,category='音乐与舞台演出',kind='music',address='上海1862时尚艺术中心 滨江大道1777号',venue='上海1862时尚艺术中心',status='archived_schedule',source_kind='participant_schedule',source_url='https://event.goodsmile.info/event-5278/',sources=['https://event.goodsmile.info/event-5278/'],map_eligible=True,evidence_note='参展方Good Smile历史活动档期，未独立核验实际举办。')]
 for raw in read('data/yrd_additional_events.json') + update['events']:
  e=dict(raw);e.setdefault('kind','expo');e.setdefault('category','动漫与游戏音乐演出' if e['kind']=='music' else '综合动漫展')
  e.setdefault('venue',e['address']);e.setdefault('sources',[e['source_url']])
  e.setdefault('retrieved_at','2026-12-15' if raw in update['events'] else '2026-12-04')
  e['map_eligible']=e['status'] in {'held','report_recorded','archived_schedule'}
  supplemental.append(e)
 merges=[]
 def series(name):
  for p,k in [(r'中国国际动漫节|CICAF','cicaf'),(r'China\s*Joy','cj'),(r'CCG','ccg'),(r'Bilibili\s*World|BilibiliWorld|哔哩哔哩.*展','bw'),(r'Comicup|COMICUP','cp')]:
   if re.search(p,name,re.I):return k
  return None
 for e in supplemental:
  duplicate=next((x for x in events if x['city']==e['city'] and x['start_date']==e['start_date'] and x['end_date']==e['end_date'] and series(e['name']) and series(x['name'])==series(e['name'])),None)
  if duplicate:
   duplicate['sources']+=e['sources'];duplicate['curated_status']=e['status'];duplicate['curated_evidence']=e['evidence_note'];merges.append([e['event_id'],duplicate['event_id']])
   if not duplicate['address'] and e['address']:duplicate.update(address=e['address'],venue=e['venue']);locate(duplicate)
  else:events.append(locate(e))
 shops=[]
 for raw in d['spaces']:
  if raw['city'] in citymap:
   s=dict(raw);s.update(retail_type='acg_store',sources=[s['source_url']],raw_lat=None,raw_lon=None);shops.append(locate(s))
 for raw in read('data/yrd_retail.json'):
  s=dict(raw)
  if s['city'] not in citymap:raise ValueError(s['city'])
  s['sources']=[s['source_url']];locate(s)
  brand=lambda n:'三月兽' if '三月兽' in n else 'animate' if re.search('animate|安利美特',n,re.I) else None
  street=lambda a:{token for token in ['新市路1号','中山东路238号','山西路1号'] if token in compact(a)}
  duplicate=next((x for x in shops if s['city']==x['city'] and brand(s['name']) and brand(s['name'])==brand(x['name']) and ((s['venue_id'] and s['venue_id']==x['venue_id']) or street(s['address']) & street(x['address']))),None)
  if duplicate:
   duplicate['sources']+=s['sources'];duplicate['alternate_listing']=dict(name=s['name'],address=s['address'],raw_lat=s['raw_lat'],raw_lon=s['raw_lon']);duplicate['evidence_note']+='；同品牌同商场销售名单合并，楼层描述仍以各来源原文为准。';merges.append([s['space_id'],duplicate['space_id']])
  else:shops.append(s)
 for raw in update['shops']:
  s=dict(raw);s.setdefault('sources',[s['source_url']]);shops.append(locate(s))
 # Explicit same-brand/same-address duplicates only. Different brands in one mall remain separate.
 shoptypes=collections.Counter(s['retail_type'] for s in shops)
 for c in cities:
  es=[e for e in events if e['city']==c['id']];ss=[s for s in shops if s['city']==c['id']]
  c.update(event_records=len(es),located_events=sum(e['lat'] is not None for e in es),store_records=len(ss),acg_toy_records=sum(s['retail_type']!='general_retail' for s in ss),located_stores=sum(s['lat'] is not None for s in ss))
 meta=dict(version='yrd-20261204-1',window='2016—2025',retrieved_at='2026-12-04',scope='沪苏浙皖全域，41个地级行政单元',scope_source='https://www.ndrc.gov.cn/xwdt/ztzl/cjsjyth1/ghzc/202007/t20200728_1234708.html',directory_records=1300,event_records=len(events),shop_records=len(shops),raw_new_retail_records=443,shop_types=dict(shoptypes),located_events=sum(e['lat'] is not None for e in events),located_stores=sum(s['lat'] is not None for s in shops),located_venue_points=len({v['venue_id'] for v in venues}),coordinate_crs='独立匹配OSM点为WGS84；发布方附带坐标未声明坐标系，只作待核参考',notes=['当前商店来源为2026检索快照，不代表2016—2025各年营业。','官方销售名单包括综合零售网点；不能全部称为谷子店，也不证明仍营业或有货。','目录和事前档期不等于实际举办，取消／延期与日期冲突默认不标点。','未定位活动仍可按城市、年份检索；不使用城市中心点代替场馆。','发布方参考位置未经本项目认证；同一商场的不同结果可偏差数公里。','上海百联ZX造趣场（四平路2500号）与又一城（淞沪路8号）不同，未合并。'],sources=[dict(name='Koyomi.Today 历史目录',url='https://www.koyomi.today/',role='第三方目录，2016—2025，1300条区域记录'),dict(name='品牌官方店铺目录',url='https://www.fanfannet.com/index.php/portal/offline_stores/index/id/11.html',role='原有三月兽、animate目录21条，保留各条原链接'),dict(name='万代一番赏《世界之外 启航》销售名单',url='https://wechat.bandainamcotoyshobbysh.com/H5/store.php?id=367',role='新增443条，销售网点线索，非全行业普查'),dict(name='OpenStreetMap / Nominatim',url='https://www.openstreetmap.org/copyright',role='场馆与商场代表点 / ODbL；候选结果人工规则审核')])
 meta.update(version='yrd-20261215',retrieved_at='2026-12-15',
             new_event_sources=len(update['events']),new_store_sources=len(update['shops']))
 meta['notes'].append('补充店铺保留来源观察日期。历史开店报道只能说明报道当时的店铺线索，不证明今日仍在营业。')
 meta['sources'].append(dict(name='独立补充档案',url='./data/yangtze_events.csv',
                             role='公开报道、票务及演出机构档期，逐条保留原页链接。'))
 out=dict(meta=meta,cities=cities,venues=venues,events=events,shops=shops)
 write('dist/data/yangtze.json',out);write('data/yrd_merge_audit.json',merges)
 for key in ['events','shops']:
  fields=['event_id','space_id','name','city','province','start_date','end_date','activity_days','category','kind','retail_type','status','address','venue','lat','lon','coordinate_quality','coordinate_source','raw_lat','raw_lon','observed_at','retrieved_at','source_url','evidence_note']
  with (R/f'dist/data/yangtze_{key}.csv').open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(out[key])
 print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=='__main__':run()
