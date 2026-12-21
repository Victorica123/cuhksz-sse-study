"""Scientific integrity checks, independent from model fitting."""
from pathlib import Path
import hashlib,json,re,zipfile
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
import joblib

R=Path(__file__).resolve().parents[1]; A=R/'artifacts'
d=pd.read_parquet(R/'data/processed/model_table.parquet')
audit=json.loads((A/'data_audit.json').read_text(encoding='utf-8')); protocol=json.loads((A/'protocol.json').read_text(encoding='utf-8'))
checks=[]
def check(name,ok,detail=''):
    checks.append({'check':name,'passed':bool(ok),'detail':detail})
tr=d[d.year.eq(2022)]; te=d[d.year.eq(2023)]
check('sample conservation',audit['raw_n']==len(d)+audit['duplicates_removed']+audit['invalid_removed'])
check('one row identity',d.row_id.is_unique)
check('price arithmetic',np.allclose(d.unit_rent,d.monthly_rent/d.area,rtol=0,atol=1e-10))
check('log arithmetic',np.allclose(d.log_unit,np.log(d.unit_rent)))
check('no target leakage',not set(protocol['features'])&{'unit_rent','source_unit_rent','monthly_rent','log_unit','year','row_id','source_metro'})
check('finite observed inputs',np.isfinite(d.select_dtypes('number')).all().all())
check('training adequate sample',len(tr)>1000 and len(te)>1000)
check('no unmatched districts',not d.district.eq('unmatched').any())
check('only 2022 in CV',te.cv_fold.eq(-1).all() and set(tr.cv_fold)==set(range(4)))
check('locations never cross CV folds',tr.groupby('location').cv_fold.nunique().max()==1)
check('blocks never cross CV folds',tr.groupby('block_2000').cv_fold.nunique().max()==1)
for fold in range(4):
    va=tr[tr.cv_fold.eq(fold)]; fit=tr[tr.cv_fold.ne(fold)]
    dist=cKDTree(va[['x_m','y_m']]).query(fit[['x_m','y_m']])[0]; fit=fit[dist>100]
    check(f'fold {fold} 100m buffer',float(cKDTree(va[['x_m','y_m']]).query(fit[['x_m','y_m']])[0].min())>100)
    recorded=pd.read_csv(A/'cv_metrics.csv'); recorded=recorded[recorded.fold.eq(fold)]
    check(f'fold {fold} sample counts',recorded.n_train.eq(len(fit)).all() and recorded.n.eq(len(va)).all())
pred=pd.read_csv(A/'transfer_predictions.csv'); m=pd.read_csv(A/'metrics.csv')
check('test row identity',pred.row_id.to_list()==te.row_id.to_list())
for model in ['median','ridge','xgb','district_median']:
    z=m[(m.experiment=='transfer')&m.model.eq(model)&m.subset.eq('all_2023')].iloc[0]
    p=pred[model]; y=pred.unit_rent
    for metric,actual in [('RMSE',np.sqrt(mean_squared_error(y,p))),('MAE',mean_absolute_error(y,p)),('R2',r2_score(y,p))]:
        check(f'{model} {metric} recomputation',np.isclose(z[metric],actual,atol=1e-9))
    if model!='district_median':
        pipe=joblib.load(A/f'{model}_2022.joblib')
        check(f'{model} serialized feature names',list(pipe.feature_names_in_)==protocol['features'])
        check(f'{model} serialized prediction',np.allclose(np.exp(pipe.predict(te[protocol['features']])),p,rtol=1e-6))
for model in ['median','ridge','xgb']:
    oof=pd.read_csv(A/'oof_predictions.csv'); oof=oof[oof.model.eq(model)]
    check(f'{model} complete unique OOF',len(oof)==len(tr) and oof.row_id.is_unique and set(oof.row_id)==set(tr.row_id))
check('2023 price support disclosed',te.monthly_rent.max()==8000 and tr.monthly_rent.gt(8000).any())
check('location overlap disclosed',int(te.seen_2022_location.sum())==2452)
check('dictionary coverage',set(pd.read_csv(R/'data/processed/data_dictionary.csv').field)==set(d.columns))
csv=pd.read_csv(R/'data/processed/model_table.csv')
check('CSV-Parquet row consistency',list(csv.row_id)==list(d.row_id) and np.allclose(csv.unit_rent,d.unit_rent))
for rec in pd.read_csv(R/'data/raw/manifest.csv').to_dict('records'):
    p=R/rec['file']; check('source SHA256 '+p.name,hashlib.sha256(p.read_bytes()).hexdigest()==rec['sha256'])
import pymupdf
for name in ['project/北京租房_完整项目报告.pdf','dataset/北京租房_数据集报告.pdf','course_paper/北京租房_四页双栏.pdf']:
    p=R/'reports'/name
    check('PDF exists '+name,p.exists())
    if p.exists():
        reader=pymupdf.open(p)
        check('PDF nonempty text '+name,all(len(page.get_text().strip())>40 for page in reader))
        if '双栏' in name: check('course paper exactly four pages',len(reader)==4)
deck=R/'reports/presentation/Group43_BeijingRent.pptx'
check('PPTX exists',deck.exists())
if deck.exists():
    with zipfile.ZipFile(deck) as z:
        slides=[n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)]
        notes=[n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml',n)]
        charts=[n for n in z.namelist() if re.fullmatch(r'ppt/(?:slides/)?charts/chart\d+\.xml',n)]
        check('11 main slides, 10 minutes',len(slides)==11)
        check('all slides have notes',len(notes)==11)
        check('native editable evidence charts',len(charts)>=5)
        # Native chart values are source-derived, editable evidence, not screenshots.
        from xml.etree import ElementTree as ET
        vals=[]
        for name in charts:
            root=ET.fromstring(z.read(name))
            vals.append([float(n.text) for n in root.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/chart}val//{http://schemas.openxmlformats.org/drawingml/2006/chart}v')])
        expected=[[70000,8000],[-.170344,-.126516,-.1455,-.129883],
                  [34.492371,24.456033,19.458097,16.853299],[16.853299,16.959138,23.304485],
                  [16.853299,14.662622,16.867113]]
        check('native chart source values',all(any(len(v)==len(e) and np.allclose(v,e,atol=1e-6) for v in vals) for e in expected))
documents=[R/'README.md',R/'code/README.md',R/'data/README.md',R/'artifacts/README.md',*R.glob('docs/**/*.md'),*R.glob('reports/**/*.md')]
for f in documents:
    if 'archive' in f.relative_to(R).parts: continue
    content=re.sub(r'```.*?```','',f.read_text(encoding='utf-8'),flags=re.S)
    content=re.sub(r'`[^`]+`','',content)
    for link in re.findall(r'\]\(([^)]+)\)',content):
        if not link.startswith(('https:','http:','#')): check('link '+link,(f.parent/link).exists())
report={'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'checks':checks}
(A/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=False))
for c in checks:
    if not c['passed']: print('FAILED:',c['check'])
if report['failed']: raise SystemExit(1)
