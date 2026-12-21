"""Audit the user's existing P10 source collection without treating it as historical."""
from pathlib import Path
import json,hashlib,zipfile
import pandas as pd
from sklearn.neighbors import BallTree
import numpy as np

R=Path(__file__).resolve().parents[1]
osm=json.loads((R/'data/geo/beijing_metro_stations.json').read_text(encoding='utf-8-sig'))
rows=[]
for n in osm['elements']:
    tags=n.get('tags',{})
    rows.append({'osm_id':n['id'],'name':tags.get('name',''),'lat':n.get('lat'),'lon':n.get('lon'),
       'railway':tags.get('railway',''),'public_transport':tags.get('public_transport',''),
       'start_date':tags.get('start_date',''),'opening_date':tags.get('opening_date',''),
       'construction':tags.get('construction',''),'proposed':tags.get('proposed','')})
t=pd.DataFrame(rows); t.to_csv(R/'artifacts/supplied_osm_nodes_audit.csv',index=False,encoding='utf-8-sig')
summary={'source':'user-provided data/geo/beijing_metro_stations.json','generator':osm.get('generator'),
   'n_nodes':len(t),'railway_counts':t.railway.value_counts().to_dict(),
   'public_transport_counts':t.public_transport.value_counts().to_dict(),
   'n_distinct_names':int(t.name.nunique()),'missing_start_date':int(t.start_date.eq('').sum()),
   'missing_opening_date':int(t.opening_date.eq('').sum()),
   'osm3s_metadata_present':'osm3s' in osm,
   'decision':'Supplementary current node collection only. No dated historical snapshot; stop positions and station objects mixed. Not substituted into 2022/2023 inference.'}
rent=R/'data/raw/beijing-rent-dataset.zip'; copied=R/'data/raw/rent.zip'
summary['rent_archive_identical']=rent.read_bytes()==copied.read_bytes()
with zipfile.ZipFile(rent) as z:
    for name in ['2022.csv','2023.csv']:
        summary[f'{name}_matches_archive']=(R/'data/raw'/name).read_bytes()==z.read(name)
(R/'artifacts/supplied_source_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
urls={'rent.zip':'https://www.kaggle.com/api/v1/datasets/download/lumoscheng/beijing-rent-dataset',
 'beijing-rent-dataset.zip':'https://www.kaggle.com/api/v1/datasets/download/lumoscheng/beijing-rent-dataset',
 'district_gcj02.json':'https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json',
 'beijing_districts_16.json':'https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json',
 'beijing_metro_stations.json':'https://overpass-api.de/api/interpreter (merged user download; exact snapshot metadata absent)'}
manifest=[]
for folder in ['data/raw','data/geo']:
    for p in (R/folder).rglob('*'):
        if not p.is_file() or p.name=='manifest.csv':continue
        url=urls.get(p.name,'extracted from archived rent ZIP' if p.name in ['2022.csv','2023.csv'] else 'https://github.com/Jzjsnow/navi-complexity/tree/e94265994137727ddecf2474c60de739e363959f')
        manifest.append({'file':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'url':url})
pd.DataFrame(manifest).to_csv(R/'data/raw/manifest.csv',index=False)
print(json.dumps(summary,ensure_ascii=False,indent=2))
