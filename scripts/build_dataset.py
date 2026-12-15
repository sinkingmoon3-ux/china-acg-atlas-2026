"""Build a traceable atlas. Missing observations are never converted to zero."""
import csv
import json
import re
import unicodedata
from pathlib import Path
from datetime import date, timedelta
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
YEARS = list(range(2016, 2026))

def read(name):
    p = ROOT / 'data' / name
    return list(csv.DictReader(p.open(encoding='utf-8-sig', newline=''))) if p.exists() else []

def build():
    events, spaces = read('events.csv'), read('spaces.csv')
    directory=read('directory_events.csv')
    directory_days=defaultdict(int)
    directory_seen=set()
    exclusion_counts=defaultdict(int)
    for row in directory:
        title=row['name']
        row['category']='综合／其他（待核类别）'
        if re.search(r'COMICUP|COMIDAY|同人(?:展|祭|交流)',title,re.I):row['category']='同人综合展'
        if re.search(r'only',title,re.I):row['category']='同人专场（ONLY）'
        if re.search(r'茶会|茶話會|茶话会|茶會',title):row['category']='同好茶会'
        if re.search(r'音乐会|音樂會|演唱会|演唱會|演奏会|BML|(?<![a-z])live(?![a-z])',title,re.I):row['category']='音乐与舞台（标题识别）'
        if re.search(r'手办|手辦|模型展|Wonder.?Festival|FIGUP',title,re.I):row['category']='手办模型活动'
        row['category_basis']='按标题规则暂分类，非完整内容标签'
        row['map_eligible']=False
        if row.get('status')=='directory_cancelled_or_postponed':exclusion_counts['cancelled_or_postponed']+=1;continue
        if row.get('is_online')=='true':exclusion_counts['online']+=1;continue
        if not row.get('city'):exclusion_counts['city_unmatched']+=1;continue
        start,end=date.fromisoformat(row['start_date']),date.fromisoformat(row['end_date'])
        duration=(end-start).days+1
        if duration<1 or duration>31:exclusion_counts['duration_needs_review']+=1;continue
        if re.fullmatch(r'[\d\s\W]+',row['name']):exclusion_counts['name_needs_review']+=1;continue
        name=re.sub(r'\W+','',unicodedata.normalize('NFKC',row['name'])).lower()
        key=(row['city'],name,row['start_date'],row['end_date'])
        if key in directory_seen:exclusion_counts['exact_duplicate']+=1;continue
        directory_seen.add(key);row['map_eligible']=True
        for i in range(duration):
            day=start+timedelta(days=i)
            if day.year in YEARS:directory_days[(day.year,row['city'])]+=1
    def normalize_city(value):
        return value if value.endswith(('市','州','盟','地区')) else value+'市'
    for row in events + spaces:
        row['city'] = normalize_city(row['city'])
    for row in spaces:
        row['count_eligible']=row.get('status') not in ('possible_duplicate','closed','unknown')
    days = defaultdict(int)
    seen = set()
    for e in events:
        key = e['event_id']
        if key in seen:
            raise ValueError(f'Duplicate event: {key}')
        seen.add(key)
        if not e.get('source_url', '').startswith('http'):
            raise ValueError(f'Missing source: {key}')
        if e.get('status') not in ('confirmed', 'confirmed_held', 'held', 'report_recorded'):
            continue
        start, end = date.fromisoformat(e['start_date']), date.fromisoformat(e['end_date'])
        opening = e.get('actual_dates')
        if opening:
            opening = opening if isinstance(opening,list) else opening.split(';')
            dates = sorted({date.fromisoformat(x) for x in opening})
        else:
            dates = [start+timedelta(days=i) for i in range((end-start).days+1)]
        if not dates or int(e['activity_days']) != len(dates) or any(d<start or d>end for d in dates):
            raise ValueError(f'Needs explicit opening-date list: {key}')
        e['actual_dates']=[d.isoformat() for d in dates]
        for day in dates:
            if day.year in YEARS:
                days[(day.year, e['city'])] += 1
    registry=json.loads((ROOT/'data/city_registry.json').read_text(encoding='utf8'))
    municipalities={'11':'北京市','12':'天津市','31':'上海市','50':'重庆市'}
    city_info={}
    for row in registry:
        if row['name']=='县' or '直辖县级' in row['name']:continue
        name=municipalities.get(row['provinceCode'],row['name'])
        city_info[name]=dict(admin_code=row['code'],province_code=row['provinceCode'],unit='直辖市' if row['provinceCode'] in municipalities else '地级行政区')
    for name in {e['city'] for e in events}|{s['city'] for s in spaces}|{r['city'] for r in directory if r['map_eligible']}:
        city_info.setdefault(name,dict(admin_code=None,province_code=None,unit='补充观察单位，行政口径待统一'))
    names=sorted(city_info)
    cities = [dict(id=n,name=n,lon=None,lat=None,**city_info[n]) for n in names]
    geo = ROOT/'data'/'geonames_cities15000.txt'
    candidates = {}
    if geo.exists():
        for line in geo.open(encoding='utf-8'):
            c = line.rstrip('\n').split('\t')
            if len(c)<19 or c[8] not in ('CN','TW','HK','MO'): continue
            aliases = set(c[3].split(',')) | {c[1],c[2]}
            for city in names:
                if city in aliases or city.removesuffix('市') in aliases:
                    population = int(c[14] or 0)
                    if city not in candidates or population>candidates[city][0]:
                        candidates[city]=(population,c)
        for city in cities:
            if city['name'] in candidates:
                c = candidates[city['name']][1]
                city.update(lon=float(c[5]),lat=float(c[4]),coordinate_source='https://www.geonames.org/'+c[0]+'/',coordinate_note='GeoNames城市地理点，非场馆坐标，非行政边界')
    maximum = max(days.values(), default=0)
    annual = []
    directory_annual=[]
    directory_max=max(directory_days.values(),default=0)
    for year in YEARS:
        for city in names:
            value = days.get((year, city))
            annual.append(dict(year=year, city=city, activity_days=value,
                space_count=None, activity_score=100*value/maximum if value is not None and maximum else None,
                space_score=None, heat_score=None, coverage_status='partial_records' if value is not None else 'missing'))
            dv=directory_days.get((year,city))
            directory_annual.append(dict(year=year,city=city,activity_days=dv,activity_score=100*dv/directory_max if dv is not None and directory_max else None,coverage_status='directory_schedule' if dv is not None else 'missing'))
    totals={n:sum(v for (y,c),v in days.items() if c==n) for n in names}
    counts={n:sum(s['city']==n and s['count_eligible'] for s in spaces) for n in names}
    eligible=[n for n in names if totals[n] and counts[n]]
    dm=max((totals[n] for n in eligible),default=0);pm=max((counts[n] for n in eligible),default=0)
    overview=[dict(city=n,activity_days=totals[n] or None,space_count=counts[n] or None,
        heat_score=(.7*100*totals[n]/dm+.3*100*counts[n]/pm) if n in eligible else None,
        activity_score=100*totals[n]/dm if n in eligible else None,
        space_score=100*counts[n]/pm if n in eligible else None) for n in names]
    directory_totals={n:sum(v for (y,c),v in directory_days.items() if c==n) for n in names}
    directory_eligible=[n for n in names if directory_totals[n] and counts[n]]
    ddm=max((directory_totals[n] for n in directory_eligible),default=0);dpm=max((counts[n] for n in directory_eligible),default=0)
    directory_overview=[dict(city=n,activity_days=directory_totals[n] or None,space_count=counts[n] or None,
        activity_score=100*directory_totals[n]/ddm if n in directory_eligible else None,
        space_score=100*counts[n]/dpm if n in directory_eligible else None,
        heat_score=.7*100*directory_totals[n]/ddm+.3*100*counts[n]/dpm if n in directory_eligible else None) for n in names]
    candidates=read('archive_candidates.csv')
    dataset = dict(years=YEARS,cities=cities,events=events,spaces=spaces,annual=annual,overview=overview,candidates=candidates,
        directory=directory,directory_annual=directory_annual,directory_overview=directory_overview,
        meta=dict(title='中国城市二次元浓度地图',version='2026-12-03-expanded',
        activity_unit='活动日',activity_weight=.7,space_weight=.3,
        coverage='公开来源观察样本，非全国完整统计；无记录表示缺失。',
        overview_note='十年已核实活动日与采集时点门店目录构成的跨时段观察指数；仅在两项均有记录的共同集合内归一化，不能解释为任何一年的浓度或完整城市排名。',
        overview_eligible_cities=eligible,
        directory_diagnostics=dict(raw_records=len(directory),eligible_records=sum(r['map_eligible'] for r in directory),exclusions=dict(exclusion_counts),source='https://www.koyomi.today/legal/sources.htm',note='第三方目录展期，不代表实际举办日；来源集合及取消信息可能不完整。'),
        city_registry_source='https://github.com/modood/Administrative-divisions-of-China',
        city_registry_note='2026-12-03下载的城市目录快照，直辖市合并；省直辖县级集合不当作一座城市。港澳台观察单位尚未完整补齐，补充单位另行标注。',
        annual_score_scope='年度活动分采用全时段固定最大城市年活动日，便于动画跨年比较；它不是十年综合分。',
        annual_composite_available=False,
        annual_composite_note='尚无逐年空间存量证据，年度综合指数留空。',
        basemap_metadata='./data/national-basemap.json',basemap_status='自然资源部2023年版标准地图界线版',
        spatial_coordinates_status='城市代表点来自GeoNames，未匹配者留空；非场馆位置',
        sources=[{'name':'活动来源说明','url':'./data/sources_events.md'},
                 {'name':'空间来源说明','url':'./data/sources_spaces.md'}]))
    out = ROOT/'dist'/'data'
    out.mkdir(parents=True,exist_ok=True)
    (out/'dataset.json').write_text(json.dumps(dataset,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    for name in ('events.csv','spaces.csv','archive_candidates.csv','directory_events.csv','directory_review.json','directory_collection_log.json','collection_log.json','sources_events.md','sources_spaces.md'):
        p=ROOT/'data'/name
        if p.exists(): (out/name).write_bytes(p.read_bytes())
    with (out/'annual.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(annual[0]));w.writeheader();w.writerows(annual)
    with (out/'directory_annual.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(directory_annual[0]));w.writeheader();w.writerows(directory_annual)
    print(json.dumps(dict(events=len(events),spaces=len(spaces),cities=len(names),observed_city_years=len(days)),ensure_ascii=False))
    return dataset

if __name__ == '__main__': build()
