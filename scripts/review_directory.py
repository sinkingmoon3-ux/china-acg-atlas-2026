"""Repeatable city matching and obvious exclusion flags; never certify events as held."""
import csv,json,re
from pathlib import Path
from collections import Counter
from collect_directory import city_match,FIELDS
ROOT=Path(__file__).resolve().parents[1]

def run():
    path=ROOT/'data/directory_events.csv'
    rows=list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
    for r in rows:
        r['city'],r['city_match_basis']=city_match(r['name'],r['address'])
        if re.search('取消|延期|中止',r['name']+' '+r['address']):
            r['status']='directory_cancelled_or_postponed'
            if '标题/地址发现取消或延期字样' not in r['evidence_note']:r['evidence_note']+=' 标题/地址发现取消或延期字样，排除目录统计。'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    report=dict(records=len(rows),online=sum(r['is_online']=='true' for r in rows),cities=Counter(r['city'] for r in rows if r['city'] and r['is_online']=='false'),years=Counter(r['start_date'][:4] for r in rows),unmapped_venues=Counter(r['address'] for r in rows if not r['city'] and r['is_online']=='false').most_common(50),warning='匹配结果并非已完成逐条人工审核。行政区简称、同名区县、场馆别名可能导致遗漏；原始记录全量保留供复核。')
    (ROOT/'data/directory_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(records=len(rows),cities=len(report['cities']),online=report['online']),ensure_ascii=False))
if __name__=='__main__':run()
