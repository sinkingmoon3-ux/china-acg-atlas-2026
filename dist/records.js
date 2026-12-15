'use strict';
const $=id=>document.getElementById(id);let dataset;let page=0;
const text=(tag,value)=>{const n=document.createElement(tag);n.textContent=value??'—';return n;};
const statuses={report_recorded:'行业报告收录 · 未逐日核实',held:'已举办 · 公开证据',held_dates_conflict:'已举办 · 日期冲突（排除计分）',archived_schedule:'参展预告档案 · 未核实举办',listed_unverified:'品牌目录收录 · 营业待核实',official_listed:'官方目录收录'};
function render(){
 const mode=$('view').value,q=$('search').value.trim().toLowerCase();$('head').replaceChildren();$('body').replaceChildren();
 const headers={events:['活动 / 城市','日期 / 活动日','类别 / 状态','证据与来源'],spaces:['空间 / 城市','地址','类别 / 状态','来源与核实说明'],candidates:['活动 / 地区','原文日期','场馆 / 地址','核实状态与来源'],directory:['活动 / 城市','日期 / 目录展期','城市匹配 / 是否入图','证据状态与来源'],coverage_directory:['城市（目录观察）',...dataset.years],coverage:['城市（观察单位）',...dataset.years]};
 const hr=text('tr','');headers[mode].forEach(h=>hr.append(text('th',h)));$('head').append(hr);
 let rows=(mode.startsWith('coverage')?dataset.cities:dataset[mode]).filter(r=>!q||q.split(/\s+/).every(token=>JSON.stringify(r).toLowerCase().includes(token)));
 $('count').textContent=rows.length+' 条';page=Math.min(page,Math.max(0,Math.ceil(rows.length/100)-1));$('page-number').textContent=(page+1)+' / '+Math.max(1,Math.ceil(rows.length/100));$('prev').disabled=page===0;$('next').disabled=(page+1)*100>=rows.length;rows=rows.slice(page*100,(page+1)*100);
 const link=(td,url)=>{try{const u=new URL(url);if(!['http:','https:'].includes(u.protocol))return;const a=text('a','查看原始来源');a.href=u.href;a.target='_blank';a.rel='noopener noreferrer';td.append(document.createElement('br'),a);}catch{}};
 for(const r of rows){const tr=document.createElement('tr');
  if(mode.startsWith('coverage')){tr.append(text('td',r.name+' · '+r.unit));for(const year of dataset.years){const d=(mode==='coverage_directory'?dataset.directory_annual:dataset.annual).find(a=>a.city===r.name&&a.year===year),td=text('td',d?.activity_days===null?'—':d?.activity_days);td.className=d?.activity_days===null?'missing':'observed';tr.append(td);}}
  else{const td1=text('td',r.name+' · '+(r.city||r.region));let td2,td3,td4;
   if(mode==='events'){td2=text('td',r.start_date+' → '+r.end_date+' / '+r.activity_days+'活动日（完整展期）');td3=text('td',r.category+' / '+(statuses[r.status]||r.status));td4=text('td',r.evidence_note);}
   if(mode==='spaces'){td2=text('td',r.address);td3=text('td',r.category+' / '+(statuses[r.status]||r.status));td4=text('td',(r.evidence_note||'')+' 采集/核实日期：'+(r.verified_date||r.retrieved_at||'见来源记录'));}
   if(mode==='directory'){td2=text('td',r.start_date+' → '+r.end_date+' / '+r.activity_days+'目录展期日');td3=text('td',r.city_match_basis+' / '+(r.map_eligible?'入图（未核实举办）':'排除或待对应'));td4=text('td',r.evidence_note);}
   if(mode==='candidates'){td2=text('td',r.date_text);td3=text('td',(r.venue||'')+' '+(r.address||''));td4=text('td',r.evidence_note);}
   link(td4,r.source_url);tr.append(td1,td2,td3,td4);
  }$('body').append(tr);
 }
}
fetch('./data/dataset.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json();}).then(d=>{dataset=d;const params=new URLSearchParams(location.search);if(['events','spaces','directory','candidates','coverage','coverage_directory'].includes(params.get('view')))$('view').value=params.get('view');$('search').value=params.get('q')||'';const held=d.events.filter(e=>['held','confirmed','confirmed_held','report_recorded'].includes(e.status));$('stats').textContent=`${d.cities.length} 个城市观察单位 · ${held.length} 条纳入活动 · ${d.events.length-held.length} 条冲突/排除记录 · ${d.spaces.length} 条空间目录 · ${d.candidates.length} 条参展商档案 · ${d.directory.length} 条全国目录记录`;render();}).catch(e=>{$('stats').textContent='数据读取失败：'+e.message;});
$('view').addEventListener('change',()=>{page=0;render();});$('prev').addEventListener('click',()=>{page--;render();});$('next').addEventListener('click',()=>{page++;render();});$('search').addEventListener('input',()=>{if(dataset){page=0;render();}});
