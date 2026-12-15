"""Curated facts: date ranges and original evidence, not inferred yearly recurrences."""
import csv
from pathlib import Path
from datetime import date
P=Path(__file__).resolve().parents[1]/'data/events.csv'
rows=list(csv.DictReader(P.open(encoding='utf-8-sig',newline='')))
facts=[
('cj-2017','ChinaJoy 2017','上海市','2017-07-27','2017-07-30','动漫游戏综合展','https://m.thepaper.cn/newsDetail_forward_1745130','央广记者开幕现场报道，列明27至30日展期。'),
('cj-2018','ChinaJoy 2018','上海市','2018-08-03','2018-08-06','动漫游戏综合展','https://shanghai.xinmin.cn/xmsq/2018/08/06/31415237.html','新民晚报记者现场报道，列明8月3日至6日。'),
('cj-2020','ChinaJoy 2020','上海市','2020-07-31','2020-08-03','动漫游戏综合展','https://sh.people.com.cn/n2/2020/0801/c134768-34199480.html','人民网现场报道与入场防疫措施，明确展期。'),
('cj-2021','ChinaJoy 2021','上海市','2021-07-30','2021-08-02','动漫游戏综合展','https://m.thepaper.cn/newsDetail_forward_13852136','记者8月2日报道展会已开展、防疫升级；现场演出取消，不重复计舞台活动。'),
('cj-2024','ChinaJoy 2024','上海市','2024-07-26','2024-07-29','动漫游戏综合展','https://sghexport.shobserver.com/html/baijiahao/2024/07/30/1389479.html','闭幕报道确认7月29日结束；开始日交叉依据中新网记者发布会报道https://www.chinanews.com/cul/2024/06-21/10238274.shtml'),
('cj-2025','ChinaJoy 2025','上海市','2025-08-01','2025-08-04','动漫游戏综合展','https://www.xuhui.gov.cn/xwzx_bmlf/20250805/561295.html','徐汇区政府8月5日事后报道明确8月1日至4日展会。'),
('cicf-2016','中国国际漫画节CICF 2016','广州市','2016-09-30','2016-10-05','综合动漫展','https://paper.people.com.cn/rmrbhwb/html/2016-11/03/content_1723685.htm','人民日报海外版记者事后报道；节内展区及颁奖不再单独加计。'),
('cicf-2017','CICF EXPO 2017','广州市','2017-10-01','2017-10-05','综合动漫展','https://www.cicfexpo.com/index.php?m=content&c=index&a=show&catid=36&id=329','主办方现场战报列明连续五天；转载发布日期10月18日。'),
('cicf-2018','CICF×AGF 2018','广州市','2018-10-01','2018-10-05','综合动漫展','https://www.cicfexpo.com/index.php?m=content&c=index&a=show&catid=36&id=568','主办方展后报告确认五天；日期交叉参展商https://event.goodsmile.info/event-4532/；双展联办按一场合并。'),
('szcaf-2025','第十四届深圳动漫节','深圳市','2025-07-25','2025-07-27','综合动漫展','https://www.szft.gov.cn/xxgk/ztbd/zzzq/gzdt/content/post_12301010.html','福田区文广旅体局7月29日举办后总结确认日期；展内音乐会与独立游戏区不另加活动日。'),
('xmacg-2025','厦门动漫嘉年华','厦门市','2025-12-31','2026-01-03','综合动漫展','https://www.mct.gov.cn/wlbphone/wlbydd/xxfb/zsdw/202601/t20260105_963998.html','主办单位中国动漫集团事后报道，跨年4天；本研究只计2025年12月31日。'),
('west-2023','第十五届中国西部动漫文化节','重庆市','2023-09-28','2023-10-02','综合动漫展','https://www.cqnews.net/1/detail/1157222796657139712/web/content_1157222796657139712.html','重庆日报记者开幕现场报道列明9月28日至10月2日；同节集市、特展等子活动合并。'),
('jl-graphic-2024','第八届图像小说节长春站暨24小时漫画马拉松','长春市','2024-06-08','2024-06-10','同人创作与交流','https://www.jlai.edu.cn/xxgk/lsyg/a2024.htm','主办院校吉林动画学院2024大事记明确6月8日至10日已举办；不与另一长春动漫博览会混同。'),

('ccg-2016','CCG EXPO 2016','上海市','2016-07-07','2016-07-11','综合动漫展','https://www.chinanews.com/cul/2016/07-07/7931581.shtml','中新社现场记者报道7月7日开幕，为期5天；终止日按连续五天计算。'),
('ccg-2017','CCG EXPO 2017','上海市','2017-07-06','2017-07-10','综合动漫展','https://china.cnr.cn/gdgg/20170706/t20170706_523837372.shtml','央广记者现场报道7月6日开幕，公众板块为期五天；不重复计专业论坛。'),
('ccg-2018','CCG EXPO 2018','上海市','2018-07-05','2018-07-09','综合动漫展','https://dzb.whb.cn/images/2018-07/10/2/20710.pdf','文汇报记者闭幕报道确认7月9日结束；参展商官方日期https://www.megahobby.jp/blog/?p=1564'),
('ccg-2019','CCG EXPO 2019','上海市','2019-07-04','2019-07-08','综合动漫展','https://ent.people.com.cn/n1/2019/0709/c1012-31222058.html','7月8日闭幕；7月4日开幕交叉文旅部https://www.mct.gov.cn/whzx/whyw/201907/t20190705_844851.htm'),
('ccg-2020','CCG EXPO 2020','上海市','2020-07-16','2020-07-20','综合动漫展','https://sh.people.com.cn/BIG5/n2/2020/0720/c134768-34170370.html','人民网现场闭幕报道20日结束，为期五天；开始日由连续五天倒推。'),
('ccg-2021','CCG EXPO 2021','上海市','2021-07-15','2021-07-18','综合动漫展','https://www.prnasia.com/story/326013-1.shtml','承办方东方明珠发布开幕消息，明确15日至18日公众展期。'),
('ccg-2023','CCG EXPO 2023','上海市','2023-07-13','2023-07-16','综合动漫展','https://news.xinmin.cn/2023/07/16/32428573.html','新民晚报记者闭幕报道；日期交叉参展商https://event.goodsmile.info/event-6857/'),
('ccg-2024','CCG EXPO 2024','上海市','2024-07-04','2024-07-07','综合动漫展','https://news.xinmin.cn/2024/07/07/32687948.html','记者7月7日闭幕报道明确为期四天；展外联动点不再逐点加计。'),
('qd-dc28-2023','青岛动漫节暨DC28幻梦游戏嘉年华','青岛市','2023-04-30','2023-05-02','综合动漫展','https://news.qingdaonews.com/wap/2023-05/03/content_23439039.htm','联合主办方青岛新闻网5月3日闭幕总结，明确4月30日至5月2日。'),

('cj-2016','ChinaJoy 2016','上海市','2016-07-28','2016-07-31','动漫游戏综合展','https://www.thepaper.cn/newsDetail_forward_1506443','澎湃新闻记者现场报道明确7月28日至31日展期。'),
('ccg-2025','CCG EXPO 2025潮流游戏嘉年华','上海市','2025-07-04','2025-07-06','综合动漫展','https://www.why.com.cn/wx/article/2025/07/06/17517996321245716378.html','青年报记者闭幕报道6日结束、三天展期；仅计场内嘉年华，不将7月6日至8月3日苏河配套活动整段加计。与早期计划7月10日至13日区分。'),
('bml-2016','Bilibili Macro Link 2016','上海市','2016-07-23','2016-07-24','二次元音乐演出','https://m.jiemian.com/article/764033_yidian.html','界面记者现场报道23日首场及24日第二场；内外场作为同一届合并，未拆票种重复累计。'),
('bml-gz-2019','Bilibili Macro Link 2019广州站','广州市','2019-12-07','2019-12-07','二次元音乐演出','https://www.prnasia.com/story/267457-1.shtml','主办方超电文化发布收官报道确认12月7日，非BW广州站。'),
]
ids={r['event_id'] for r in rows}
for eid,name,city,start,end,cat,url,note in facts:
    if eid in ids:continue
    rows.append(dict(event_id=eid,name=name,city=city,start_date=start,end_date=end,activity_days=(date.fromisoformat(end)-date.fromisoformat(start)).days+1,category=cat,status='held',source_url=url,evidence_note=note))
with P.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Curated event records:',len(rows))
