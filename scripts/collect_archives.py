"""Collect minimal event facts from a participant's public sitemap; no page prose is republished.

Archive entries describe scheduled participation, not independently verified attendance.
Raw HTML stays in an ignored local cache. The CSV is a review queue, not actual activity totals.
"""
import csv, hashlib, html, json, re, time, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
import urllib3

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache' / 'sources'
CACHE.mkdir(parents=True, exist_ok=True)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def fetch(url):
    p = CACHE / (hashlib.sha256(url.encode()).hexdigest()+'.html')
    if p.exists(): return p.read_text(encoding='utf8')
    r = requests.get(url, timeout=25, verify=False, headers={'User-Agent':'UniversityCourseAtlas/1.0 (public event facts research)'})
    r.raise_for_status()
    r.encoding='utf8'
    p.write_text(r.text, encoding='utf8')
    time.sleep(.35)
    return r.text

def clean(value):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', value))).strip(' :')

def collect():
    xml=fetch('https://event.goodsmile.info/wp-sitemap-posts-event-1.xml')
    entries=re.findall(r'<url><loc>(.*?)</loc><lastmod>(.*?)</lastmod></url>',xml)
    urls=[u for u,d in entries if '2016' <= d[:4] <= '2026']
    records=[]; failures=[]
    def process(url):
        try:
            t=fetch(url)
            facts={clean(k):clean(v) for k,v in re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>',t,re.S)}
            region=facts.get('開催地域','')
            if not any(x in region for x in ['中国','台湾','香港','中國','台灣']):return
            title=clean(re.search(r'<title>(.*?)</title>',t,re.S).group(1)).split('|')[0].strip()
            return dict(source_url=url,name=facts.get('イベント名',title),date_text=facts.get('日付',''),region=region,
                venue=facts.get('会場',''),address=facts.get('住所',''),status='archived_schedule',
                evidence_note='参展商官方活动档案；结束标签不等于实际举办核验，默认不计入已举办活动日。',retrieved_at='2026-12-03')
        except Exception as exc:
            failures.append({'url':url,'error':str(exc)[:180]})
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i,row in enumerate(pool.map(process,urls),1):
            if row: records.append(row)
            if i%40==0: print(json.dumps({'fetched':i,'total':len(urls),'china_records':len(records)},ensure_ascii=False),flush=True)
    fields=['source_url','name','date_text','region','venue','address','status','evidence_note','retrieved_at']
    with (ROOT/'data'/'archive_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
    (ROOT/'data'/'collection_log.json').write_text(json.dumps(dict(source='https://event.goodsmile.info/wp-sitemap-posts-event-1.xml',retrieved_at='2026-12-03',pages=len(urls),records=len(records),failures=failures),ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({'complete':True,'candidates':len(records),'failures':len(failures)},ensure_ascii=False),flush=True)

if __name__=='__main__':collect()
