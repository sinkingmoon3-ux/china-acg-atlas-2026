// Runtime/filter smoke test with a minimal DOM and Leaflet adapter. No browser or layout assertions.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'..');
class Element {
 constructor(tag){this.tagName=tag;this.children=[];this.value='';this.style={};this.checked=false;this.attributes={};this.classList={add(){}};this._text='';}
 set textContent(v){this._text=String(v);this.children=[];} get textContent(){return this._text+this.children.map(x=>x.textContent).join('');}
 append(...xs){this.children.push(...xs);} replaceChildren(...xs){this._text='';this.children=xs;} get firstChild(){return this.children[0];} get options(){return this.children;}
 setAttribute(k,v){this.attributes[k]=v;} scrollIntoView(){}
 addEventListener(){}
}
const html=fs.readFileSync(path.join(root,'dist/yangtze.html'),'utf8');
const nodes=new Map([...html.matchAll(/id="([^"]+)"/g)].map(x=>[x[1],new Element('div')]));
for(const id of ['province','city','kind','year','evidence'])nodes.get(id).value='all';nodes.get('retail').value='core';
let tick,markerPositions=[];const fakeMap={getZoom:()=>7,on(){return this;},fitBounds(){return this;},setView(){return this;}};
const chain={addTo(){return this;},bindPopup(){return this;},bindTooltip(){return this;}};
const context=vm.createContext({console,Date,Map,Set,Number,String,Math,URL,URLSearchParams,window:{matchMedia:()=>({matches:true})},document:{getElementById:id=>{assert(nodes.has(id),'missing DOM element '+id);return nodes.get(id);},createElement:tag=>new Element(tag)},fetch:async url=>({ok:true,json:async()=>url.includes('regional-map-config')?{}:JSON.parse(fs.readFileSync(path.join(root,'dist/data/yangtze.json'),'utf8'))}),L:{map:()=>fakeMap,tileLayer:()=>{throw Error('The preview must not request third-party tiles');},control:{scale:()=>chain},layerGroup:()=>({addTo(){return this;},clearLayers(){markerPositions=[];}}),divIcon:x=>x,marker:(p)=>{assert(p.every(Number.isFinite),'invalid pin');markerPositions.push(p);return Object.create(chain);}},setInterval:fn=>{tick=fn;return 1;},clearInterval:()=>{tick=null;}});
vm.runInContext(fs.readFileSync(path.join(root,'dist/regional-map.js'),'utf8'),context);
vm.runInContext(fs.readFileSync(path.join(root,'dist/yangtze.js'),'utf8'),context);
setImmediate(()=>{
 assert.equal(nodes.get('cities').children.length,41);
 const snapshot=vm.runInContext('data',context);
 assert(nodes.get('metrics').textContent.includes(snapshot.meta.event_records.toLocaleString()));
 const reviewedPins=markerPositions.length;assert(reviewedPins>70);
 nodes.get('kind').value='shop';nodes.get('kind').onchange();
 assert.equal(vm.runInContext('filtered().events.length',context),0);
 const currentShops=vm.runInContext('filtered().shops.length',context);assert.equal(currentShops,snapshot.shops.filter(shop=>shop.retail_type!=='general_retail').length);
 nodes.get('year').value='2016';nodes.get('year').onchange();assert.equal(vm.runInContext('filtered().shops.length',context),currentShops,'current shops must not be backfilled by year');
 nodes.get('retail').value='all';nodes.get('retail').onchange();assert.equal(vm.runInContext('filtered().shops.length',context),snapshot.meta.shop_records);
 const independentPins=markerPositions.length;nodes.get('uncertain').checked=true;nodes.get('uncertain').onchange();assert(markerPositions.length>independentPins+250,'uncertain points must be optional and separate');
 nodes.get('reset').onclick();nodes.get('province').value='浙江省';nodes.get('province').onchange();assert.equal(nodes.get('cities').children.length,11);assert.equal(nodes.get('city').children.length,12);
 nodes.get('city').value='衢州市';nodes.get('city').onchange();assert.equal(vm.runInContext('filtered().events.length',context),1);assert(markerPositions.length===0,'unlocated venue must not use city centroid');
 nodes.get('reset').onclick();nodes.get('play').onclick();assert.equal(nodes.get('year').value,2016);tick();assert.equal(nodes.get('year').value,2017);nodes.get('play').onclick();assert.equal(tick,null);
 vm.runInContext("data.events.push({event_id:'synthetic-month-boundary',city:'上海市',province:'上海市',name:'test',address:'',start_date:'2025-04-30',end_date:'2025-05-01',activity_days:2,kind:'expo',map_eligible:true}); selectedMonth='2025-05';",context);nodes.get('year').value='2025';assert(vm.runInContext("filtered().events.some(e=>e.event_id==='synthetic-month-boundary')",context),'month filter must include overlapping event');
 vm.runInContext("data.events.push({event_id:'synthetic-year-boundary',city:'上海市',province:'上海市',name:'test',address:'',start_date:'2024-12-31',end_date:'2025-01-02',activity_days:2,actual_dates:['2024-12-31','2025-01-02'],kind:'expo',map_eligible:true}); selectedMonth=null;",context);assert(vm.runInContext("filtered().events.some(e=>e.event_id==='synthetic-year-boundary')",context),'year filter must include overlapping event');
 assert.equal(vm.runInContext("activityDates(data.events.at(-1)).join(',')",context),'2024-12-31,2025-01-02');
 console.log(JSON.stringify({runtime:'passed',cityUnits:41,defaultPins:reviewedPins,defaultShopRecords:currentShops,optionalProviderPins:'passed',unlocatedCityPins:'passed',annualPlayback:'passed',monthBoundary:'passed'}));
});
