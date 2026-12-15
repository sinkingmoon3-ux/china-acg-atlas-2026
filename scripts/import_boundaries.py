"""Read the supplied shapefiles without altering originals; retain provenance."""
import json, struct, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(r'E:\university\Graduate_Project\data\南海shp')
features=[];sources=[]
for path in SOURCE.glob('*.shp'):
    b=path.read_bytes();d=path.with_suffix('.dbf').read_bytes()
    header,length=struct.unpack('<HH',d[8:12]);encoding=path.with_suffix('.cpg').read_text().strip()
    pos=100;index=0
    while pos<len(b):
        _,size=struct.unpack('>2i',b[pos:pos+8]);r=b[pos+8:pos+8+size*2];pos+=8+size*2
        kind=struct.unpack('<i',r[:4])[0]
        if kind not in (3,5): raise ValueError('Unsupported shape type')
        parts,n=struct.unpack('<2i',r[36:44]);starts=list(struct.unpack('<'+'i'*parts,r[44:44+4*parts]))+[n]
        points=list(struct.iter_unpack('<2d',r[44+4*parts:44+4*parts+16*n]))
        rings=[[list(v) for v in points[a:z]] for a,z in zip(starts,starts[1:])]
        name=d[header+index*length+1:header+index*length+81].decode(encoding).strip();index+=1
        features.append(dict(type='Feature',properties=dict(name=name,layer=path.stem),geometry=dict(type='MultiLineString',coordinates=rings)))
    sources.append(dict(file=path.name,sha256=hashlib.sha256(b).hexdigest(),features=index,crs=path.with_suffix('.prj').read_text()))
out=ROOT/'dist/data';out.mkdir(parents=True,exist_ok=True)
(out/'boundaries.json').write_text(json.dumps(dict(type='FeatureCollection',features=features),ensure_ascii=False),encoding='utf-8')
(ROOT/'data/boundary_provenance.json').write_text(json.dumps(dict(sources=sources,source_reported_by_user='https://www.webmap.cn/',version_status='本地文件具体产品版本及审图依据尚未核实；网站入口由用户提供',standard_map_reference='https://bzdt.ch.mnr.gov.cn/'),ensure_ascii=False,indent=2),encoding='utf-8')
print('Imported',len(features),'features; original files unchanged')
