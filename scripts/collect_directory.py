"""Read public listing pages, with caching and four workers. Never use disallowed /api/.

Only minimal facts; no descriptions, photos, authors, account data, or ticket records.
Directory ended labels are NOT independent confirmation of actual performance.
The region filter contains demonstrably misplaced overseas records: map only explicit cities.
"""
import csv,hashlib,html,json,re,time
from pathlib import Path
from datetime import date
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import requests,urllib3

ROOT=Path(__file__).resolve().parents[1];CACHE=ROOT/'.cache/directory';CACHE.mkdir(parents=True,exist_ok=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
BASE='https://www.koyomi.today'
FIELDS=['event_id','name','start_date','end_date','activity_days','city','city_match_basis','address','source_url','status','is_online','evidence_note','listing_page']
REGISTRY=json.loads((ROOT/'data/city_registry.json').read_text(encoding='utf8'))
CITIES=sorted({r['name'] for r in REGISTRY if r['name'] not in ['市辖区','县'] and '直辖县级' not in r['name']}|{'北京市','天津市','上海市','重庆市','台北市','臺北市','香港','澳门'},key=len,reverse=True)

def city_match(name,address):
    def unique(values):
        return [c for c in values if not any(c!=d and c in d for d in values)]
    full=unique([c for c in CITIES if c in address and (c.endswith(('市','州','盟','地区')) or not re.search(re.escape(c)+r'(?:[东西南北中])?[路街巷道]',address))])
    if len(full)==1:return full[0].replace('臺','台'),'地址明确行政城市名；未推断县区归属'
    if len(full)>1:return '', '地址涉及多个城市，待人工对应'
    prefix_text=re.sub(r'^(?:20\d\d年?[\s.·\-]*)?', '', name.lstrip('【[（('))
    explicit=[]
    for c in CITIES:
        stem=c.removesuffix('市')
        forbidden=re.search(re.escape(stem)+r'(?:省|区|县|[东西南北中]?[路街巷道])',address)
        prefix=prefix_text.startswith(stem) and not any(prefix_text.startswith(stem+suffix) for suffix in ('省','区','县'))
        if name.startswith(c) or (c.endswith('市') and stem!='吉林' and (prefix or stem in address and not forbidden)):
            explicit.append(c)
    explicit=unique(explicit)
    if len(explicit)==1:return explicit[0].replace('臺','台'),'标题城市前缀或地址简称匹配，待复核；已排除常见同名区县和道路'
    if len(explicit)>1:return '', '多城市歧义'
    english={'Shanghai':'上海市','Beijing':'北京市','Guangzhou':'广州市','Shenzhen':'深圳市','Chengdu':'成都市','Hangzhou':'杭州市','Wuhan':'武汉市','Nanjing':'南京市'}
    for token,city in english.items():
        if re.fullmatch(re.escape(token)+r',?\s+China',address,re.I):return city,'地址英文城市与China明确对应'
    return '', '缺少明确地级城市，待人工对应'

class Cards(HTMLParser):
    def __init__(self):super().__init__();self.items=[];self.current=None;self.depth=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a' and re.fullmatch(r'/event-\d+\.htm',a.get('href','')):
            self.current={'url':BASE+a['href'],'parts':[]}
    def handle_data(self,data):
        if self.current and data.strip():self.current['parts'].append(data.strip())
    def handle_endtag(self,tag):
        if tag=='a' and self.current:self.items.append(self.current);self.current=None

def fetch(page):
    url=BASE+f'/events.htm?region_code=CN&status=ended&sort=earliest&page={page}'
    cache=CACHE/f'{page}.html'
    if cache.exists():t=cache.read_text(encoding='utf8')
    else:
        r=requests.get(url,verify=False,timeout=12,headers={'User-Agent':'UniversityCourseAtlas/1.0 (public event facts research)'})
        r.raise_for_status();r.encoding='utf8';t=r.text;cache.write_text(t,encoding='utf8');time.sleep(.5)
    parser=Cards();parser.feed(t);rows=[]
    for card in parser.items:
        parts=card['parts'];combined=' '.join(parts)
        dates=re.findall(r'\b20\d\d-\d\d-\d\d\b',combined)
        if not dates:continue
        start=date.fromisoformat(dates[0]);end=date.fromisoformat(dates[1] if len(dates)>1 else dates[0])
        if start.year>2025 or end.year<2016:continue
        name=parts[0];dateidx=next(i for i,x in enumerate(parts) if dates[0] in x)
        address=' '.join(x for x in parts[dateidx+1:] if x not in ['已结束','正在进行'])
        online=bool(re.search(r'线上|オンライン|online',name+' '+address,re.I))
        city,basis=city_match(name,address)
        rows.append(dict(event_id='koyomi-'+re.search(r'event-(\d+)',card['url']).group(1),name=name,start_date=start.isoformat(),end_date=end.isoformat(),activity_days=(end-start).days+1,city=city,city_match_basis=basis,address=address,source_url=card['url'],status='directory_ended_unverified',is_online=str(online).lower(),evidence_note='第三方目录历史条目；日期为目录展期，已结束标签不证明实际举办。取消、重复与搬期尚待原始主办方核验，默认不计已举办活动日。',listing_page=url))
    return rows

def run():
    failures=[];rows=[]
    def safe(p):
        try:return fetch(p)
        except Exception as e:failures.append(dict(page=p,error=str(e)[:180]));return []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i,batch in enumerate(pool.map(safe,range(1,436)),1):
            rows.extend(batch)
            if i%25==0:
                print(json.dumps(dict(pages=i,records=len(rows),city_matched=sum(bool(r['city']) and r['is_online']=='false' for r in rows)),ensure_ascii=False),flush=True)
                with (ROOT/'data/directory_checkpoint.csv').open('w',encoding='utf-8-sig',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    unique={r['event_id']:r for r in rows}
    with (ROOT/'data/directory_events.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(unique.values())
    (ROOT/'data/directory_collection_log.json').write_text(json.dumps(dict(retrieved_at='2026-12-03',source=BASE,pages_requested=435,records=len(unique),failures=failures,notes='公开HTML目录，尊重robots禁用/api；CN过滤器存在错误归类，城市映射另行检查。'),ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(complete=True,records=len(unique),failures=len(failures))),flush=True)
if __name__=='__main__':run()
