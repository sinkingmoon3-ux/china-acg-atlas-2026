# 中国城市二次元浓度地图

现代地图学课程项目。活动窗口为2016—2025，城市统计层级为地级行政区与直辖市。活动按实际举办日累计，综合方向为活动70%＋当前空间30%。

## 在线作品

- [全国图集](https://china-acg-atlas-2026.sinkingmoon3.chatgpt.site/) · [长三角专题](https://china-acg-atlas-2026.sinkingmoon3.chatgpt.site/yangtze) · [上海专题](https://china-acg-atlas-2026.sinkingmoon3.chatgpt.site/shanghai)
- 全国采用带审图号的标准地图原图，长三角与上海采用百度地图及其底图内置边界。
- 全国活动档案、区域店铺线索和原始出处保存在 `data/`，下文记录统计定义、抽检方法及 AI 协作过程。[课程要求](https://github.com/Jianghao/ucasmap/blob/gh-pages/docs/assignment-2026.md) · [制图自查清单](https://github.com/Jianghao/ucasmap/blob/gh-pages/docs/checklist-10.md)

## 当前数据边界

这是可追溯公开记录的交互图集，不是全国完整活动统计。全国目录中的无记录城市保留为缺失，不补零。当前空间不能回填历史年份；没有逐年空间存量证据的年份不计算年度综合分。年度活动动画展示真实活动日记录，并保留缺失标记。

全国默认底图采用自然资源部2023年版标准地图发布的《中国地图（1:740 万）》原图，底图审图号 **GS(2023)2767号**。原图未裁切、改绘或重着色。城市比例圆单独叠加，位置由图上地标校准后的近似投影计算，仅用于全国城市级展示。场馆定位在长三角专题查阅。[标准地图原始服务](https://www.chinanews.com/gn/2023/08-28/10068281.shtml)

## 运行

构建与本地浏览只需Python 3；重新采集参展商档案需要requests。

```sh
python scripts/build_dataset.py
python scripts/build_shanghai.py
python scripts/build_yangtze.py
python scripts/build_report.py
python scripts/check_data.py
python scripts/check_yangtze.py
node scripts/check_yangtze_ui.cjs
node scripts/check_national_basemap.cjs
python -m http.server 8765 --directory dist
```

访问 http://localhost:8765 。数据在data目录独立保存；构建后复制至dist/data，页面不调用收费模型API。年度分值比较采用全时段固定参考尺度，不逐年重新拉满100分。

## 后续接入

dist/records.html 是全部数据档案，包含活动、空间、待核实档案和城市×年份覆盖矩阵。dist/data/annual.csv 可下载复算。参展商预告及“已结束”标签不能证明实际举办，archive_candidates.csv 不纳入已举办活动日；来源抓取失败写入collection_log.json。缓存原文只保存在被Git忽略的.cache/目录，不作为网页或数据包发布。

scripts/collect_archives.py 使用参展商公开站点地图，低并发采集最小事实。scripts/add_verified_records.py 保存人工核实的事实与证据，重复运行不重复添加。跨年按实际日期拆分，非连续展期可在events.csv新增actual_dates字段，以分号分隔ISO日期。

综合页为“2016—2025已知活动日＋当前空间目录”的跨时段观察指数；仅在两项均有观测的共同城市集合内分别线性归一化后按70/30合成。它不是逐年综合浓度，也不能解释为全国完整排名。纯活动页保持固定全时段城市年最大值尺度。所有这些分值均基于来源样本，而非活动普查。

解释时应考虑全国活动覆盖、逐年空间存量和历史行政区对应的缺口。全国底图及校准来源记载于 `dist/data/national-basemap.json`。

## 课程资料

https://github.com/Jianghao/ucasmap/blob/gh-pages/docs/assignment-2026.md

## AI协作日志

真实纠偏记录：①发现课程要求绝对总量用比例符号，改为圆面积表达，未使用总量面域填色；②当前空间不能用于历史综合分，年度综合值保留缺失，另给跨时段观察指数；③CCG 2025早期计划与实际展期不同，按青年报记者闭幕报道改为7月4—6日三天，仅计场内展，不把整段配套活动累计；④CICAF 2025来源日期冲突，保留记录并排除计分；⑤厦门跨年活动共四天，仅将12月31日计入2025年。


## 本轮扩充（2026-12-03）

公开HTML目录435页采集无失败，保留4,536条2016—2025记录。清洗后3,327条用于目录图，涉及99城市；其余线上、城市不明、取消延期或异常记录留在原表。举办证据与行业报告另有53条，其中50条计分、3条日期冲突排除。63条参展商档案不自动计为举办。48条空间目录中47条参评，一条疑似同址记录排除。

`python scripts/collect_directory.py` 重新采集目录；`python scripts/review_directory.py` 按当前规则重做城市匹配；`python scripts/build_dataset.py` 构建；`python scripts/check_data.py` 核验；`python scripts/build_report.py` 生成人可读审计和243字课程简介。采集用requests，报告表格提取另需PyMuPDF。原网站robots允许公开页面、禁止/api/；本项目仅采集HTML，源接口403后未绕过。

目录图和综合页可切换目录口径；目录类别根据标题暂分，保留其他/待核。详细说明见dist/report.html。源代码与数据压缩包可下载，不含网页缓存、完整PDF或访问凭证。

GeoNames坐标数据来源 https://download.geonames.org/export/dump/cities15000.zip ，须按GeoNames授权与署名要求使用；行政目录来自modood/Administrative-divisions-of-China。Leaflet 1.9.4已保存到dist/vendor/leaflet，保留其LICENSE。原报告、品牌页面、第三方目录与用户底图的权利不因本项目而转移，不对第三方数据统一声明原创许可证。


## 上海专题（2026-12-04）

入口dist/shanghai.html。全部682条上海目录记录接入月份矩阵、类型统计、地址索引和分页明细。显式合并13类常见场馆别名，其他原地址单列，当前共423个地址/场馆组。OpenStreetMap/Nominatim地理编码保留在data/shanghai_geocodes.json，生成脚本scripts/build_shanghai.py拒绝医院、道路、体育中心等不合适的结果，仅接受7个场馆代表点，覆盖57条记录；其余不使用猜测坐标。该段记录最初的定位批次；历史场馆搬迁和厅室位置仍待复核。新专题已做数据及JS语法检查，本轮没有可用浏览器工具，尚未进行浏览器视觉实测。

上海专题改为店／演／展分类图钉（非比例圆），接入4条上海品牌店铺、补充1条BML举办证据；3条店铺匹配商场代表点，1条待定位。历史活动仍使用场馆代表点，同址事件保留列表，不虚构位移。新增演出与商场坐标保留OSM来源，当前店铺不回填历史年份。

## 长三角专题（2026-12-04）

公开入口：[长三角次元现场](https://china-acg-atlas-2026.sinkingmoon3.chatgpt.site/yangtze.html?v=yrd1)。范围按沪苏浙皖全域，含上海及江苏13、浙江11、安徽16个地级市，共41单元。范围依据：[长江三角洲区域一体化发展规划纲要](https://www.ndrc.gov.cn/xwdt/ztzl/cjsjyth1/ghzc/202007/t20200728_1234708.html)。页面默认展示全域，按店／演／展固定图钉表示场馆与商场，可筛省市、活动年份、场景、证据和店铺类型，支持2016—2025逐年播放、月份展期日矩阵、来源明细及CSV/JSON下载。

区域数据共1,337条活动档案：包含原目录1,300条，补充举办资料、行业报告和历史档期按同城同系列同日期合并。新增补查安庆、铜陵、衢州、丽水、黄山、淮南、池州的公开票务或报道，7条最小事实保存于data/yrd_additional_events.json。其他补充演出包括BML2017三日系列与MIKU WITH YOU2019上海站；事前档期不会升级为举办证据。取消、延期、日期冲突记录保留明细，默认不标点、不累计活动日。当前39城有活动或店铺记录；亳州、舟山的此次检索结果不足以补入符合窗口的可靠记录，保留缺资料，不补零。

从[万代官方一番赏销售名单](https://wechat.bandainamcotoyshobbysh.com/H5/store.php?id=367)新增443条区域销售网点线索。只提取公开名称、地址、来源及位置事实，不公开接口无关字段。与原21条品牌目录按同品牌同商场、或审核后的同街道门牌合并14对，保留来源和楼层差异；去重后450条，其中谷子／动漫店线索36、潮玩集合店71、综合零售343。默认仅显示前两类107条，综合零售需切换范围。名单不证明专营二次元、即时营业或有货。店铺检索快照属于2026，不能代表2016—2025年度存量。

256条活动、67条店铺匹配到独立OSM场馆／商场代表点，保留OSM对象链接。场馆不是门店、厅室或舞台精确坐标；未匹配的记录仍能查询。候选检索按Nominatim规则单进程限速，原结果缓存于data/yrd_geocodes*.json，审核结果与显式别名见scripts/build_yangtze.py。错误的同名道路、站点、其他城市学校等全部拒绝。杭州国际博览中心与白马湖分开；上海百联ZX造趣场和百联又一城分开。

发布方自带定位未声明坐标系，交叉核对发现部分同商场位置相差数公里。本项目未盲目转换或认证为WGS84：正式lat/lon为空；原值放在raw_lat/raw_lon，只有开启“包含发布方待核参考位置”才显示斜纹图钉。独立匹配的OSM点才使用正式lat/lon。未定位场馆不使用城市中心点替代。

复现与检查：运行`python scripts/build_yangtze.py`、`python scripts/check_yangtze.py`、`node scripts/check_yangtze_ui.cjs`。数据合同与DOM/Leaflet适配器交互冒烟检查覆盖41城、店铺不随历史年份变化、待核位置开关、未定位城市不造点、逐年播放及跨月活动筛选。新页面已过JS语法及上述检查；本轮无浏览器控制工具，尚未完成真实浏览器视觉与底图瓦片连通性实测。

## 提交版（2026-12-15）

- [全国图集](https://china-acg-atlas-2026.sinkingmoon3.chatgpt.site/)保留 2016—2025 年资料及同尺度动画，[长三角专题](https://china-acg-atlas-2026.sinkingmoon3.chatgpt.site/yangtze)展示沪苏浙皖 41 个地级单元的场馆与店铺。
- 本轮补入 12 条活动档案和 3 条店铺记录。亳州、舟山新增历史档期，南京、上海、苏州、台州新增演出或漫展档案。现有 **1,349 条活动档案、453 条店铺或销售网点线索**，41 个地级单元在完整档案中至少有一类记录。262 条活动与 71 条店铺可匹配场馆或商场代表点，其中少数异常档案仍按规则不显示图钉。
- 默认店铺筛选展示 110 条谷子／动漫店和潮玩集合店线索，综合零售可单独加入。补充门店按报道时点保留观察日期。展期跨年按实际列出的日期归入相应年份。
- 补充数据及逐条证据在 `data/yrd_20261215_sources.json`。全国底图逐像素保留标准地图原件，19 个控制点的拟合均方根误差 3.73 像素，3 个独立检查点最大误差 21.50 像素（原图 1680 × 1192）。城市符号只用于全国尺度观察。

## 上海与长三角专题底图

两个专题共用百度地图 JSAPI 4.0。带来源的场馆坐标在数据文件中保留 WGS84，浏览时通过百度官方批量接口转换为 BD-09。坐标系未知的发布方参考点不会叠加到百度底图。已匹配地点还可从图钉或记录打开高德地图。

公开源码包里的 `dist/data/regional-map-config.json` 保留空值。部署时可配置专用的浏览器端 AK，启用 JavaScript API 和坐标转换服务，并在 Referer 白名单加入发布域名。也可在专题内输入 AK，仅保存到当前浏览器。百度服务不可用时，页面仅保留无底图的点位预览与档案。定位数据仍保留实际来源及原署名。

### 全国底图核验

[自然资源部供图发布说明](https://www.chinanews.com/gn/2023/08-28/10068281.shtml) · [完整地图来源页（第3页，GS(2023)2767号）](https://rdlink.upephk.com/marketing/www/corrigenda/downloads/pri/gs/ags/map_P5.pdf#page=3)。底图包含台北注记、东海岛屿及南海附图，台湾与大陆采用统一底色。页面提供无专题符号的原图入口。

首屏使用压缩传输和紧凑 JSON，全国标准底图提前加载。活动、场馆与店铺记录的统计口径和数据字段保留。
