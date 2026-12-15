'use strict';
const $=id=>document.getElementById(id);
const state={data:null,year:2025,layer:'archive',category:'all',basis:'verified',city:null,timer:null};
let geoMap=null,symbolGroup=null,activeMapKey='',tileLayers=[];
const canonicalCity=name=>{const value=String(name||'').trim();return state.cityAliases?.get(value)||value;};
function readKey(){try{return localStorage.getItem('dimension-atlas-tdt-key')||'';}catch{return '';}}
const number=value=>value!==null&&value!==undefined&&value!==''&&Number.isFinite(Number(value))?Number(value):null;
const fmt=value=>number(value)===null?'暂无数据':Number(value).toLocaleString('zh-CN',{maximumFractionDigits:1});
const label={archive:'目录档案展期',activity:'年度活动日',space:'当前线下空间',heat:'十年综合观察指数',coverage:'年度记录覆盖'};
const safeUrl=value=>{try{const u=new URL(value);return ['http:','https:'].includes(u.protocol)?u.href:null;}catch{return null;}};
function el(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;}
function eventDays(e,year){
  if(!['held','confirmed','confirmed_held','report_recorded'].includes(String(e.status||'')))return null;
  const start=String(e.start_date||''),end=String(e.end_date||start);
  const yr=Number(start.slice(0,4));
  if(yr!==year&&Number(end.slice(0,4))!==year)return null;
  const days=number(e.activity_days);if(days===null)return null;
  if(yr===Number(end.slice(0,4)))return days;
  const daily=e.actual_dates||e.open_dates;
  if(Array.isArray(daily))return daily.filter(d=>String(d).startsWith(String(year))).length;
  return null;
}
function filteredEvents(city=null,year=state.year){return (state.data.events||[]).filter(e=>(!city||canonicalCity(e.city)===canonicalCity(city))&&(state.category==='all'||state.category===e.category)&&eventDays(e,year)!==null);}
function filteredSpaces(city=null){return (state.data.spaces||[]).filter(s=>s.count_eligible!==false&&(!city||canonicalCity(s.city)===canonicalCity(city))&&(state.layer!=='space'||state.category==='all'||s.category===state.category)&&!String(s.status||'').match(/closed|关闭|已闭|搬迁旧址|待核实|unknown/i));}
function annualRow(city,year){return state.annualIndex?.get(year+'|'+canonicalCity(city));}
function activityValue(city,year){
  if(state.category==='all'){const r=annualRow(city,year);if(r&&number(r.activity_days)!==null)return number(r.activity_days);}
  const events=filteredEvents(city,year);return events.length?events.reduce((sum,e)=>sum+(eventDays(e,year)||0),0):null;
}
function cityNames(){const names=new Set((state.data.cities||[]).map(c=>c.name));for(const collection of ['annual','events','spaces'])for(const row of state.data[collection]||[])if(row.city)names.add(canonicalCity(row.city));return [...names].sort((a,b)=>a.localeCompare(b,'zh-CN'));}
function cityRows(){return cityNames().map(city=>{
  const r=annualRow(city,state.year),events=filteredEvents(city),spaces=filteredSpaces(city);
  let value=null;
  if(state.layer==='activity')value=activityValue(city,state.year);if(state.layer==='archive')value=directoryValue(city,state.year);
  if(state.layer==='space')value=spaces.length?spaces.length:null;
  if(state.layer==='heat'&&state.category==='all')value=number((state.basis==='directory'?state.data.directory_overview:state.data.overview)?.find(o=>o.city===city)?.heat_score);
  if(state.layer==='coverage')value=events.length?events.length:null;
  return {city,value,annual:r,events,spaces};
}).sort((a,b)=>(b.value??-Infinity)-(a.value??-Infinity)||a.city.localeCompare(b.city,'zh-CN'));}
function scaleMaximum(rows){if(state.layer==='archive')return Math.max(0,...state.data.directory_annual.map(r=>number(r.activity_days)||0));if(state.layer==='activity')return Math.max(0,...state.data.annual.map(r=>number(r.activity_days)||0));if(state.layer==='heat')return 100;return Math.max(0,...rows.filter(r=>r.value!==null).map(r=>r.value));}
function stop(){if(state.timer){clearInterval(state.timer);state.timer=null;}$('play').textContent='播放变化';$('play').setAttribute('aria-pressed','false');}
function setYear(year){state.year=Number(year);$('year').value=state.year;render();}
function chooseCity(city){state.city=city;render();}
function renderCategories(){const sel=$('category');sel.replaceChildren(el('option','','全部类别'));sel.firstChild.value='all';let values=[];if(state.layer==='activity'||state.layer==='coverage')values=(state.data.events||[]).map(e=>e.category);if(state.layer==='archive')values=state.data.directory.map(e=>e.category);if(state.layer==='space')values=(state.data.spaces||[]).map(e=>e.category);for(const cat of [...new Set(values.filter(Boolean))].sort()){const o=el('option','',({goods_store:'谷店',goods_store_and_cafe:'谷店与主题咖啡',theme_cafe:'主题咖啡店'}[cat]||cat));o.value=cat;sel.append(o);}state.category='all';sel.value='all';sel.disabled=state.layer==='heat';}
function render(){
  if(!state.data)return;
  const current=['space','heat'].includes(state.layer);$('basis-wrap').hidden=state.layer!=='heat';$('year').disabled=current;$('play').disabled=current;
  $('year-label').textContent=state.layer==='heat'?'十年＋当前':current?'当前':state.year;
  $('layer-subtitle').textContent=label[state.layer];
  for(const b of document.querySelectorAll('[data-layer]')){b.classList.toggle('active',b.dataset.layer===state.layer);b.setAttribute('aria-pressed',String(b.dataset.layer===state.layer));}
  const rows=cityRows(),known=rows.filter(r=>r.value!==null),events=filteredEvents(),spaces=filteredSpaces();
  $('metric-a-label').textContent={archive:'目录记录展期日',activity:'已记录活动日',space:'目录收录空间',heat:'可计算综合分的城市',coverage:'有日期的活动记录'}[state.layer];
  $('metric-a').textContent=state.layer==='heat'?known.length:fmt(known.length?known.reduce((s,r)=>s+r.value,0):null);
  $('metric-a-note').textContent=state.layer==='archive'?'历史目录计划展期，非核实举办量':state.layer==='heat'?'十年活动与当前空间的共同观察集合':state.layer==='space'?'当前快照，非历史店铺数':'按当前筛选的已知记录累计';
  $('metric-b').textContent=known.length;
  $('metric-c-label').textContent=state.layer==='space'?'空间来源记录':state.layer==='heat'?'十年活动记录':'活动记录';
  $('metric-c').textContent=state.layer==='space'?spaces.length:state.layer==='heat'?(state.basis==='directory'?state.data.directory.filter(e=>e.map_eligible).length:state.data.events.filter(e=>['held','report_recorded','confirmed','confirmed_held'].includes(e.status)).length):events.length;
  $('metric-c-note').textContent=state.layer==='heat'?'当前空间不回填历史年度':'每条记录可追溯来源';
  $('rank-title').textContent=label[state.layer]+' · 城市记录';
  $('rank-caption').textContent=state.layer==='heat'?'仅在两项均有记录的城市内计算，非完整城市排名':state.layer==='coverage'?'记录条数表示资料覆盖，不代表真实活动总量':'同一计量口径下的已知记录，点击查看来源';
  $('rank-count').textContent=known.length+' 城市';
  $('map-title').textContent={archive:'目录活动分布',activity:'城市活动分布',space:'当前二次元空间',heat:'城市综合热度',coverage:'城市记录覆盖'}[state.layer];
  $('map-caption').textContent={archive:'比例圆面积表达目录展期日，可能含取消和改期记录',activity:'比例圆面积表达活动日总量',space:'按目录记录显示，营业状态见详情',heat:'十年已知活动日70%＋当前目录空间30%；跨时段观察',coverage:'比例圆表达可用记录数，非总体覆盖率'}[state.layer];
  $('metric-c').textContent=state.layer==='archive'?directoryEvents(null,state.year).length:$('metric-c').textContent;const missingAnnualSpaces=state.layer==='heat'&&!known.length;
  $('notice').textContent=missingAnnualSpaces?'当年线下空间历史资料尚不足，暂不计算年度综合热度。请切换“历史活动”查看活动日动画，或查看“当前空间”。':state.layer==='archive'?'此图显示第三方目录的历史计划展期，不等于实际举办日。已排除识别出的线上条目、城市不明确、超长展期及完全重复记录；取消和改期仍可能遗漏。来源逐年覆盖不同，不能据此断言真实热度升降。':state.layer==='heat'?'此指数将2016—2025活动记录与当前门店目录组合，活动口径由右侧选项决定；不表示任何一年的浓度。活动与空间覆盖不完整，不能当作全国真实排名。':state.layer==='space'?'当前空间为采集时点快照。展示官方目录记录，部分营业状态待核实，非全国全部门店。':state.layer==='coverage'?'本视图展示已整理的活动记录条数。来源未检索到、未覆盖与真实零活动需要分别核查。':'正在展示 '+state.year+' 年已整理的公开活动记录。资料缺失不补零，城市记录量差异可能包含来源覆盖差异。';
  $('notice').classList.remove('error');
  renderRanking(rows);renderMap(rows);
  if(!state.city&&known.length)state.city=known[0].city;
  renderDetail();
}
function renderRanking(rows){
  const box=$('ranking');box.replaceChildren();
  const known=rows.filter(r=>r.value!==null);$('rank-empty').hidden=known.length>0;
  const max=scaleMaximum(rows);
  rows.filter(r=>!$('city-search')?.value||r.city.includes($('city-search').value.trim())).forEach((r,i)=>{const b=el('button','rank-row'+(state.city===r.city?' selected':''));b.type='button';b.setAttribute('aria-label',r.city+'，'+(r.value===null?'暂无数据':fmt(r.value)));b.append(el('span','rank-index',r.value===null?'—':String(i+1)),el('span','rank-city',r.city));if(r.value!==null){const track=el('span','bar-track'),bar=el('span','bar');bar.style.width=(max>0?100*r.value/max:0)+'%';track.append(bar);const val=el('span','rank-value',fmt(r.value));val.append(el('small','',['activity','archive'].includes(state.layer)?' 日':state.layer==='space'?' 处':state.layer==='coverage'?' 条':' 分'));b.append(track,val);}else b.append(el('span','rank-missing',state.layer==='heat'?'年度数据不足':'暂无记录'));b.addEventListener('click',()=>chooseCity(r.city));box.append(b);});
}
function renderMap(rows){
  const key=readKey();
  if(key){renderTileMap(rows,key);return;}
  renderNationalMap(rows);
}

function renderNationalMap(rows){
  if(geoMap){geoMap.remove();geoMap=null;symbolGroup=null;activeMapKey='';tileLayers=[];}
  $('map-canvas').hidden=true;
  const image=$('basemap'),svg=$('map-symbols'),meta=state.basemap;
  svg.replaceChildren();
  if(!meta){
    $('map').classList.remove('map-raster');
    image.hidden=true;
    $('map-empty').hidden=false;
    $('map-status').textContent='底图暂不可用';
    $('map-source').textContent='标准底图数据未载入';
    return;
  }
  $('map').classList.add('map-raster');
  $('map-empty').hidden=true;
  image.hidden=false;
  $('map-status').textContent='标准地图';
  const source=el('a','',`${meta.source} · ${meta.review_number}`);
  source.href=meta.source_url;source.target='_blank';source.rel='noopener noreferrer';
  const original=el('a','','查看无专题符号的底图');
  original.href=meta.image;original.target='_blank';original.rel='noopener noreferrer';
  $('map-source').replaceChildren(source,document.createTextNode(' · '),original,document.createTextNode(' · 城市代表点近似定位'));
  if(image.getAttribute('src')!==meta.image){
    image.onerror=()=>{
      image.hidden=true;$('map-empty').hidden=false;$('map-status').textContent='底图加载失败';
      svg.replaceChildren();
    };
    image.src=meta.image;
  }
  svg.setAttribute('viewBox',`0 0 ${meta.width} ${meta.height}`);
  const max=scaleMaximum(rows);
  renderMapLegend(max);
  const positions=new Map(state.data.cities.map(city=>[city.name,city]));
  const plotted=rows.filter(row=>row.value>0).sort((a,b)=>b.value-a.value);
  for(const row of plotted){
    const city=positions.get(row.city);
    if(!city||number(city.lon)===null||number(city.lat)===null)continue;
    const [x,y]=meta.city_pixel_anchors?.[city.name]??projectNationalCity(city.lon,city.lat,meta.projection);
    if(!Number.isFinite(x)||!Number.isFinite(y)||x<0||x>meta.width||y<0||y>meta.height)continue;
    // Keep the official South China Sea inset and printed credits unobstructed.
    if((x>1400&&y>800)||(x<490&&y>965)||(x>1200&&x<1360&&y>885))continue;
    const ns='http://www.w3.org/2000/svg';
    const circle=document.createElementNS(ns,'circle');
    circle.setAttribute('cx',x);
    circle.setAttribute('cy',y);
    circle.setAttribute('r',Math.sqrt(row.value/max)*44);
    circle.setAttribute('tabindex','0');
    circle.setAttribute('role','button');
    circle.setAttribute('aria-label',row.city+' '+fmt(row.value)+mapUnit());
    if(state.city===row.city)circle.classList.add('selected');
    const title=document.createElementNS(ns,'title');
    title.textContent=row.city+'：'+fmt(row.value)+mapUnit();
    circle.append(title);
    circle.addEventListener('click',()=>chooseCity(row.city));
    circle.addEventListener('keydown',event=>{
      if(event.key==='Enter'||event.key===' '){event.preventDefault();chooseCity(row.city);}
    });
    svg.append(circle);
  }
}

function mapUnit(){
  return state.layer==='space'?'处':state.layer==='heat'?'分':state.layer==='coverage'?'条':'日';
}

function renderMapLegend(max){
  const legend=$('map-legend');
  legend.replaceChildren();
  legend.hidden=!(max>0);
  if(legend.hidden)return;
  legend.append(el('span','','比例圆面积'),el('span','map-legend-dot-small'),el('span','',fmt(max/4)+mapUnit()),el('span','map-legend-dot-large'),el('span','',fmt(max)+mapUnit()));
}
function renderTileMap(rows,key){
  $('map').classList.remove('map-raster');$('basemap').hidden=true;$('map-symbols').replaceChildren();
  if(!window.L){$('map-empty').hidden=false;$('map-status').textContent='地图库未载入';$('key-status').textContent='Leaflet未成功加载，请检查网络后刷新。';return;}
  $('map-empty').hidden=true;$('map-canvas').hidden=false;
  if(!geoMap){geoMap=L.map('map-canvas',{center:[35,106],zoom:4,minZoom:3,maxZoom:18,zoomControl:true,attributionControl:true});symbolGroup=L.layerGroup().addTo(geoMap);}
  if(activeMapKey!==key){tileLayers.forEach(layer=>geoMap.removeLayer(layer));tileLayers=[];activeMapKey=key;let errorShown=false;for(const layer of ['vec','cva']){const url='https://t{s}.tianditu.gov.cn/'+layer+'_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER='+layer+'&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&tk='+encodeURIComponent(key);const tile=L.tileLayer(url,{subdomains:['0','1','2','3','4','5','6','7'],maxZoom:18,attribution:'<a href="https://www.tianditu.gov.cn/" target="_blank" rel="noopener noreferrer">天地图</a>'});tile.on('tileerror',()=>{if(!errorShown){errorShown=true;$('map-status').textContent='底图加载异常';$('key-status').textContent='部分瓦片加载失败，请核对Key类型、来源域名限制和网络。';}});tile.addTo(geoMap);tileLayers.push(tile);}}
  $('map-status').textContent='天地图';$('map-source').textContent='底图：天地图 · '+'全国底图服务，审图号以授权产品实际标注为准';
  symbolGroup.clearLayers();const max=scaleMaximum(rows);renderMapLegend(max);
  for(const row of rows){if(row.value===null||row.value<=0)continue;const city=(state.data.cities||[]).find(c=>canonicalCity(c.name)===canonicalCity(row.city));if(!city||number(city.lon)===null||number(city.lat)===null)continue;const lat=Number(city.lat),lon=Number(city.lon);if(lat<-90||lat>90||lon<-180||lon>180)continue;const circle=L.circleMarker([lat,lon],{radius:Math.sqrt(row.value/max)*30,color:state.city===row.city?'#ffffff':'#d9d2fa',weight:state.city===row.city?2.5:1,fillColor:'#a59bd8',fillOpacity:.65});const content=document.createElement('span');content.textContent=row.city+' · '+fmt(row.value)+(state.layer==='activity'?' 活动日':state.layer==='space'?' 处':'');circle.bindTooltip(content);circle.on('click',()=>chooseCity(row.city));circle.addTo(symbolGroup);}
  requestAnimationFrame(()=>geoMap.invalidateSize());
}
function renderDetail(){
  if(!state.city)return;
  const city=state.city,r=annualRow(city,state.year),days=state.layer==='archive'?directoryValue(city,state.year):activityValue(city,state.year),spaces=filteredSpaces(city),overview=(state.basis==='directory'?state.data.directory_overview:state.data.overview)?.find(o=>o.city===city),isHeat=state.layer==='heat';
  $('city-name').textContent=city;$('city-note').textContent=isHeat?'十年活动＋当前空间 · 跨时段观察':state.layer==='space'?'当前空间 · 以各条核实日期为准':state.year+' 年 · '+(state.layer==='archive'?'目录展期，未核实举办':r?.coverage_status==='partial_records'?'已找到公开记录，覆盖不完整':'暂无已核实记录');
  const sum=$('city-summary');sum.replaceChildren();for(const [k,v] of [[state.layer==='archive'?'目录展期日':isHeat?'十年活动日':'当年活动日',isHeat?overview?.activity_days:days],['目录空间',spaces.length||null],[state.layer==='archive'?'目录展期分':isHeat?'十年活动分':'当年活动分',state.layer==='archive'?(days===null?null:100*days/scaleMaximum([])):isHeat?overview?.activity_score:r?.activity_score],[isHeat?'综合观察分':'年度综合分',isHeat?overview?.heat_score:r?.heat_score]]){const item=el('div','summary-item');item.append(el('span','',k),el('strong','',fmt(v)));sum.append(item);}
  $('spark-title').textContent=(state.layer==='archive'||isHeat&&state.basis==='directory')?'十年目录展期日':'十年活动日';const spark=$('spark');spark.replaceChildren();const years=state.data.years||[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],values=years.map(y=>(state.layer==='archive'||isHeat&&state.basis==='directory')?directoryValue(city,Number(y)):activityValue(city,Number(y))),max=Math.max(0,...values.filter(v=>v!==null));years.forEach((year,i)=>{const b=el('button','spark-item'+(Number(year)===state.year?' current':''));b.type='button';b.title=year+'：'+fmt(values[i]);b.setAttribute('aria-label',b.title);const span=el('span',values[i]===null?'spark-missing':'spark-bar');if(values[i]!==null)span.style.height=(max>0?100*values[i]/max:0)+'%';b.append(span);b.addEventListener('click',()=>{stop();setYear(year);});spark.append(b);});
  const box=$('records');box.replaceChildren();const isSpace=state.layer==='space';$('records-title').textContent=isSpace?'当前空间来源':state.layer==='archive'?'当年目录档案':isHeat?'十年活动记录':'当年活动记录';const records=isSpace?spaces:state.layer==='archive'?directoryEvents(city,state.year):isHeat&&state.basis==='directory'?state.data.directory.filter(e=>e.map_eligible&&e.city===city):isHeat?state.data.events.filter(e=>e.city===city&&['held','confirmed','confirmed_held','report_recorded'].includes(e.status)):filteredEvents(city);if(!records.length){box.append(el('p','muted',isSpace?'暂无满足筛选条件的空间记录。':'当年暂无满足筛选条件的活动记录。'));return;}
  records.slice(0,20).forEach(record=>{const div=el('article','record');div.append(el('h4','',record.name||'未命名记录'));if(isSpace){div.append(el('p','',record.address||'地址未提供'),el('p','',`${categoryLabel(record.category)} · 目录检索日期 ${record.verified_date||'未提供'}`));}else{div.append(el('p','',`${record.start_date||'日期未知'} — ${record.end_date||record.start_date||'日期未知'}`),el('p','',`${categoryLabel(record.category)} · ${fmt(state.layer==='archive'?directoryDays(record,state.year):isHeat&&state.basis==='directory'?state.data.years.reduce((n,y)=>n+directoryDays(record,y),0):isHeat?record.actual_dates?.filter(d=>Number(d.slice(0,4))>=2016&&Number(d.slice(0,4))<=2025).length:eventDays(record,state.year))} ${state.layer==='archive'||isHeat&&state.basis==='directory'?'目录展期日':'活动日'}`));}div.append(el('p','',(record.evidence_note||record.status||'核实说明待补充')+(record.city_match_basis?' '+record.city_match_basis:'')));const url=safeUrl(record.source_url);if(url){const a=el('a','','查看原始来源');a.href=url;a.target='_blank';a.rel='noopener noreferrer';div.append(a);}box.append(div);});
  if(records.length>20){const p=el('p','muted',`显示前20条，共${records.length}条。`),a=el('a','','在完整档案中查询');const mode=isSpace?'spaces':state.layer==='archive'||isHeat&&state.basis==='directory'?'directory':'events';a.href='./records.html?view='+mode+'&q='+encodeURIComponent(city+(isHeat||isSpace?'':' '+state.year));p.append(document.createElement('br'),a);box.append(p);}
}
document.querySelectorAll('[data-layer]').forEach(b=>b.addEventListener('click',()=>{stop();state.layer=b.dataset.layer;renderCategories();render();}));
$('year').addEventListener('input',e=>{stop();setYear(e.target.value);});
$('category').addEventListener('change',e=>{state.category=e.target.value;render();});
$('play').addEventListener('click',()=>{if(state.timer){stop();return;}if(state.year>=2025)setYear(2016);$('play').textContent='暂停播放';$('play').setAttribute('aria-pressed','true');state.timer=setInterval(()=>{if(state.year>=2025){stop();return;}setYear(state.year+1);},1300);});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
$('save-key').addEventListener('click',()=>{const key=$('tdt-key').value.trim();if(!key){$('key-status').textContent='请填写你自己的浏览器端应用Key。';return;}try{localStorage.setItem('dimension-atlas-tdt-key',key);$('key-status').textContent='已保存在当前浏览器。';render();}catch{$('key-status').textContent='浏览器未允许本地保存，请检查隐私设置。';}});
$('clear-key').addEventListener('click',()=>{try{localStorage.removeItem('dimension-atlas-tdt-key');}catch{}$('tdt-key').value='';$('key-status').textContent='已清除。';render();});
$('tdt-key').value=readKey();
const nationalBasemap=fetch('./data/national-basemap.json').then(response=>response.ok?response.json():null).catch(()=>null);
fetch('./data/dataset.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}).then(async data=>{state.data=data;state.basemap=await nationalBasemap;document.querySelectorAll('[data-layer]').forEach(b=>b.disabled=false);$('category').disabled=false;state.cityAliases=new Map(data.cities.flatMap(c=>[[c.name,c.name],[c.name.replace(/市$/,''),c.name]]));state.annualIndex=new Map(data.annual.map(r=>[r.year+'|'+r.city,r]));state.directoryIndex=new Map(data.directory_annual.map(r=>[r.year+'|'+r.city,r]));if(!Array.isArray(data.annual)||!Array.isArray(data.cities))throw new Error('数据结构缺少annual或cities');const years=data.years||[];if(years.length){$('year').min=Math.min(...years);$('year').max=Math.max(...years);state.year=Math.max(...years);$('year').value=state.year;}$('dataset-meta').textContent=`数据版本：${data.meta?.version||data.meta?.generated_at||'未标明'}；活动窗口：2016—2025；当前空间目录检索日期见记录。${data.meta?.coverage_note||''}`;$('audit-summary').textContent=`城市目录 ${data.cities.length} 个观察单位 · 活动 ${data.events.length} 条 · 空间 ${data.spaces.length} 条 · 待核实历史档案 ${(data.candidates||[]).length} 条 · 全国目录 ${data.directory.length} 条。全国覆盖仍不完整，完整档案表同时展示缺失与日期冲突。`;renderCategories();render();}).catch(error=>{$('notice').textContent='数据尚未载入：'+error.message+'。请通过HTTP服务访问，并检查 data/dataset.json 是否已生成。';$('notice').classList.add('error');$('rank-empty').hidden=false;$('play').disabled=true;console.error('Dataset load failed:',error);});

$('city-search').addEventListener('input',()=>renderRanking(cityRows()));

$('basis').addEventListener('change',e=>{state.basis=e.target.value;render();});

function directoryDays(e,year){const start=Math.max(Date.parse(e.start_date+'T00:00:00Z'),Date.UTC(year,0,1)),end=Math.min(Date.parse(e.end_date+'T00:00:00Z'),Date.UTC(year,11,31));return end>=start?Math.round((end-start)/86400000)+1:0;}
function directoryEvents(city,year){return state.data.directory.filter(e=>e.map_eligible&&(!city||e.city===city)&&(state.category==='all'||e.category===state.category)&&directoryDays(e,year)>0);}

function directoryValue(city,year){if(state.category==='all')return number(state.directoryIndex?.get(year+'|'+city)?.activity_days);const rows=directoryEvents(city,year);return rows.length?rows.reduce((n,e)=>n+directoryDays(e,year),0):null;}

function categoryLabel(value){return ({goods_store:'谷店',goods_store_and_cafe:'谷店与主题咖啡',theme_cafe:'主题咖啡店'})[value]||value||'类别待核';}
