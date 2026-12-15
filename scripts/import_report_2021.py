"""Extract ACG facts from report appendix; preserve printed page references and conflicts.

Input: publicly available original report, cached locally, not redistributed.
The report is not an exhaustive listing of small/local events.
"""
import csv,json,re
from pathlib import Path
from datetime import datetime,date
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
SOURCE='https://mice-gz.org/hz/f/file/202209/1662431096223.pdf'
SKIP={'915':'ccg-2021','983':'cj-2021','1197':'cicaf-2021'}

def run():
    path=ROOT/'data/events.csv'
    events=list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
    known={e['event_id'] for e in events};extracted=[]
    doc=pymupdf.open(ROOT/'.cache/reports/exhibition-index-2021.pdf')
    for pno,page in enumerate(doc):
        if pno<260:continue
        lines=[x.strip() for x in page.get_text().splitlines()]
        for i,x in enumerate(lines):
            if not re.fullmatch(r'2021/\d{1,2}/\d{1,2}',x):continue
            if i+4>=len(lines) or not re.fullmatch(r'2021/\d{1,2}/\d{1,2}',lines[i+1]):continue
            if lines[i-1] not in ['固定','流动']:continue
            j=i-3
            while j>=0 and not re.fullmatch(r'\d+',lines[j]):j-=1
            if j<0:continue
            name=''.join(lines[j+1:i-2])
            if not re.search(r'动漫|漫画|同人|COMIC|BILIBILI|ChinaJoy|数码互动娱乐|二次元|手办',name,re.I):continue
            serial=lines[j];city=lines[i+3];k=i+4
            if not city.endswith(('市','州','盟','地区')):city+=lines[k];k+=1
            city=city.split('|')[-1].strip()
            start=datetime.strptime(x,'%Y/%m/%d').date();end=datetime.strptime(lines[i+1],'%Y/%m/%d').date()
            n=int(lines[i+2]);eid='index2021-'+serial
            note=f'北辰会展研究院《中国展览指数报告（2021）》附录，PDF第{pno+1}页、序号{serial}；行业报告记载，未逐日实地核验。'
            row=dict(event_id=eid,name=name,city=city,start_date=start.isoformat(),end_date=end.isoformat(),activity_days=n,
                category='同人展' if re.search('同人|Comicup',name,re.I) else '手办模型展' if '手办' in name else '综合动漫展',
                status='report_recorded',source_url=SOURCE+f'#page={pno+1}',evidence_note=note)
            if serial=='406':
                row['status']='held_dates_conflict'
                row['evidence_note']+=' 报告列5月1—3日，与其他来源所述9月30日至10月4日及璧山场地存在冲突，排除计分，待查是否改期或混入另一活动。'
            if serial=='731':
                row['status']='held_dates_conflict'
                row['evidence_note']+=' 参展商档案中同场Wonder Festival公众日期为6月13—14日，与报告11—14日不一致；待确认是否包含布展或另一活动，排除计分。'
            if n!=(end-start).days+1:
                row['status']='held_dates_conflict';row['evidence_note']+=' 展期与起止日期不一致，排除计分。'
            extracted.append(row)
            if serial in SKIP:
                for event in events:
                    if event['event_id']==SKIP[serial] and SOURCE not in event['evidence_note']:
                        event['evidence_note']+=' 交叉报告：'+SOURCE+f'#page={pno+1}'
                continue
            if eid not in known:events.append(row);known.add(eid)
            else:
                next(e for e in events if e['event_id']==eid).update(row)
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(events[0]));w.writeheader();w.writerows(events)
    (ROOT/'data/report_2021_extracted.json').write_text(json.dumps(extracted,ensure_ascii=False,indent=2),encoding='utf8')
    print('Report rows',len(extracted),'Merged event records',len(events))
if __name__=='__main__':run()
