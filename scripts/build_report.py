"""Publish a reproducible data audit and course project explanation from the actual build."""
import json,html
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'dist/data/dataset.json').read_text(encoding='utf8'))
yrd=json.loads((ROOT/'dist/data/yangtze.json').read_text(encoding='utf8'))
yrd_meta=yrd['meta']
regional_cities=sum(c['event_records']+c['store_records']>0 for c in yrd['cities'])
dirrows=[r for r in d['directory'] if r['map_eligible']]
diag=d['meta']['directory_diagnostics']
held=[e for e in d['events'] if e['status'] in ('held','confirmed','confirmed_held','report_recorded')]
excluded=[e for e in d['events'] if e not in held]
cities={r['city'] for r in dirrows}
years=Counter(r['start_date'][:4] for r in dirrows)
summary='本项目以2016—2025年中国城市线下二次元活动与当前空间目录为观察对象，构建可查询、可追溯的互联网地图。活动按展期日累计，城市采用地级行政区和直辖市，当前空间按品牌目录记录整理。地图使用比例圆表达总量，提供逐年播放、类别筛选、城市详情与来源下载。综合观察指数将活动与空间分别线性归一化，以70%和30%加权。为控制资料偏差，实际举办证据、行业报告与未核实目录分开展示，缺失不补零，当前店铺不回填历史年度。项目同时开放覆盖矩阵和计算脚本，帮助读者区分可见记录的变化与真实文化氛围变化。'
rows=''.join(f'<tr><td>{y}</td><td>{years[str(y)]}</td><td>{sum(r["activity_days"] or 0 for r in d["directory_annual"] if r["year"]==y)}</td><td>{sum(r["activity_days"] is not None for r in d["directory_annual"] if r["year"]==y)}</td></tr>' for y in d['years'])
top=sorted([r for r in d['directory_overview'] if r['activity_days']],key=lambda r:-r['activity_days'])[:8]
ranking='、'.join(html.escape(r['city']) for r in top)
exclusions='；'.join(f'{html.escape(e["name"])}：{html.escape(e["evidence_note"])}' for e in excluded)
out=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>次元足迹 · 项目说明与数据审计</title><link rel="stylesheet" href="./styles.css?v=20261203-2"><style>main{{max-width:1100px}}.method{{margin:22px 0}}td,th{{text-align:left;padding:8px 20px;border-bottom:1px solid #334155}}.scroll{{overflow:auto}}code{{color:#cbbcff}}li{{margin:10px 0}}</style></head><body><header><a class="brand" href="./">次元足迹 · 返回地图</a><a href="./records.html">全部数据档案</a></header><main><section class="intro"><div><p class="eyebrow">PROJECT NOTE · 2026-12-15</p><h1>地图、指数与证据。</h1><p class="lead">这是公开记录的观察图集。界面和数据处理流程已实现，数据覆盖与证据不足仍在图中显式保留。</p></div></section>
<section class="card method"><h2>项目简介</h2><p>{summary}</p></section>
<section class="card method"><h2>这一版实际整理了什么？</h2><ul><li>全国城市目录 {len(d['cities'])} 个观察单位；港澳台补充单位和省直辖县级单位的可比性仍待完善。</li><li>历史活动目录 {len(d['directory']):,} 条，来自435个公开HTML列表页；采集日志记录成功与失败。</li><li>目录入图 {len(dirrows):,} 条，涉及 {len(cities)} 个城市；线上{diag['exclusions'].get('online',0)}条、城市不明{diag['exclusions'].get('city_unmatched',0)}条、取消或延期{diag['exclusions'].get('cancelled_or_postponed',0)}条等保留原始记录但排除入图。</li><li>举办证据和行业报告活动 {len(d['events'])} 条，其中{len(held)}条计入已知活动日，{len(excluded)}条日期口径冲突排除；参展商待核实档案{len(d['candidates'])}条。</li><li>当前空间目录 {len(d['spaces'])} 条，其中{sum(s['count_eligible'] for s in d['spaces'])}条参评，一条疑似同址重复暂排除。空间主要来自两类品牌官方目录，不是所有独立门店的普查。</li></ul></section>
<section class="card method"><h2>长三角场地专题</h2><p>区域专题共收录 {yrd_meta['event_records']:,} 条活动档案与 {yrd_meta['shop_records']} 条店铺和销售网点线索，{regional_cities} 个地级单元至少有一类资料。其中 {yrd_meta['located_events']} 条活动和 {yrd_meta['located_stores']} 条店铺线索可按场馆或商场代表点定位。看图时可切换漫展、演出与店铺，查看每条资料的原始网页。</p><p>2026-12-15 补查纳入 {yrd_meta['new_event_sources']} 条活动档案和 {yrd_meta['new_store_sources']} 条店铺线索。亳州和舟山的档期按来源可查，未据此推断活动已经举办。部分门店为较早的报道观察，精确日期见各条来源。<a href="./yangtze.html">打开长三角场地专题</a></p></section>
<section class="card method"><h2>目录年度覆盖</h2><p>下表是来源样本的统计。较早年份资料较少，年份之间的差异同时受平台覆盖、档案保存与实际活动影响，不能将增长倍数直接解释为真实热度变化。</p><div class="scroll"><table><thead><tr><th>年份</th><th>入图目录记录</th><th>目录展期日</th><th>有记录城市</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="card method"><h2>指数计算与地图表达</h2><p>活动分 A=100×D/Dmax，空间分 S=100×P/Pmax，综合观察分 H=0.7A+0.3S。D为2016—2025累计记录日，P为当前目录空间数；Dmax和Pmax只在两项均有记录的共同城市集合内计算。综合页允许切换举办证据和目录展期两种活动口径。指数表达的是该资料版本内的观察强度，不能当作人口浓度或完整全国排名。</p><p>逐年活动分采用所有城市年中的固定最大日数，圆面积与数量成比例，十年动画不逐年重新拉满圆大小。分类图使用标题规则暂分类，并保留未核类别。资料缺失为null，只有经过核查的真实零值才应记为0。</p><p>当前门店没有逐年开闭记录，因此年度综合分仍为空值。综合页是“十年活动×当前空间”的跨时段观察，不能替代逐年真实二次元浓度。</p></section>
<section class="card method"><h2>可以支持的观察与不能支持的结论</h2><p>在这一版目录记录中，累计展期较多的城市包括{ranking}。这说明它们在当前来源样本中更活跃、也更可见；活动目录集中于同人和ONLY圈层，不能据此替代全体二次元文化。人口总量、场馆容量、实际参加人数与完整商业空间覆盖均未纳入。</p><p>早年记录稀疏与近年平台收录增长可能共同塑造动画。不能仅凭该动画断言某年疫情造成真实活动减少、某城市居民更喜欢动漫，或不同城市文化氛围存在同等大小的差距。</p></section>
<section class="card method"><h2>来源核验与真实纠偏</h2><ol><li>课程要求总量用比例符号表达，因此以圆面积表示活动日，没有把总量直接画成分区填色。</li><li>CCG 2025早期计划与实际举办日期不同，依据青年报记者闭幕报道改为7月4—6日三天。</li><li>发现原目录CN筛选混入海外条目，另做城市匹配；地址中的“南京西路”“广州路”不当作南京、广州行政城市。</li><li>当前空间不能回填历史，年度综合值留空；跨年厦门活动只将2025年12月31日纳入窗口。</li><li>冲突记录排除：{exclusions}</li></ol></section>
<section class="card method"><h2>底图与可复现性</h2><p>全国底图采用自然资源部2023年版标准地图《中国地图（1:740 万）》原图，底图审图号 GS(2023)2767号。比例圆独立叠加，坐标为近似校准的 GeoNames 城市代表点。<a href="https://www.chinanews.com/gn/2023/08-28/10068281.shtml">查看标准地图来源</a>。区域图用场馆或商场代表点及 OSM 底图。</p><p>数据CSV、年度统计、采集日志与源代码均可下载。原始网页缓存与完整行业报告不对外分发。历史空间的逐年存量和活动普查资料仍有缺口，页面保留缺失与证据类别。</p><p><a href="./source-code.zip" download>下载源代码与数据包</a> · <a href="./data/dataset.json" download>下载完整JSON</a> · <a href="./data/directory_collection_log.json">目录采集日志</a> · <a href="./data/sources_events.md">详细来源说明</a></p></section></main><footer>SinkingMoon · 现代地图学互联网地图实践</footer></body></html>'''
(ROOT/'dist/report.html').write_text(out,encoding='utf8')
print('Report built from actual dataset; abstract characters:',len(summary))
