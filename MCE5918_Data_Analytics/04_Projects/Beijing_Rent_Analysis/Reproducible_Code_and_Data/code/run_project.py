"""Reproduce Beijing rent data construction, grouped evaluation and inference.

Run from any directory: python code/run_project.py [--download]
No API key, no synthetic rent observations, no target winsorization.
"""
from pathlib import Path
import argparse, hashlib, json, platform, zipfile, warnings
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.spatial import cKDTree
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.linear_model import Ridge
from sklearn.dummy import DummyRegressor
from sklearn.inspection import permutation_importance
from sklearn.neighbors import BallTree
from xgboost import XGBRegressor
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.diagnostic import het_breuschpagan
import joblib, requests
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW, DATA, ART, FIG = [ROOT/p for p in ['data/raw','data/processed','artifacts','reports/figures']]
for p in [RAW,DATA,ART,FIG]: p.mkdir(parents=True, exist_ok=True)
SEED = 5918
COMMIT = 'e94265994137727ddecf2474c60de739e363959f'
SOURCES = {
 'rent.zip': 'https://www.kaggle.com/api/v1/datasets/download/lumoscheng/beijing-rent-dataset',
 'district_gcj02.json': 'https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json',
 'stations_2020.csv': f'https://raw.githubusercontent.com/Jzjsnow/navi-complexity/{COMMIT}/data/subway_info/stations_bj.csv',
 'stations_LICENSE.txt': f'https://raw.githubusercontent.com/Jzjsnow/navi-complexity/{COMMIT}/LICENSE',
 'stations_README.md': f'https://raw.githubusercontent.com/Jzjsnow/navi-complexity/{COMMIT}/README.md',
}
NUM = ['log_area','log_metro','log_center','total_floors','south','finished','elevator','gas']
CAT = ['floor_band','heating','district']
FEATURES = NUM + CAT

def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')

def download(force=False):
    for name,url in SOURCES.items():
        p=RAW/name
        if p.exists() and not force: continue
        r=requests.get(url,timeout=60); r.raise_for_status()
        if not r.content: raise ValueError(f'Empty response: {url}')
        p.write_bytes(r.content)

def score(y,p):
    return dict(n=len(y), RMSE=float(np.sqrt(mean_squared_error(y,p))), MAE=float(mean_absolute_error(y,p)),
                R2=float(r2_score(y,p)), MAPE_pct=float(np.mean(np.abs((y-p)/y))*100), bias=float(np.mean(p-y)))

def prepare():
    with zipfile.ZipFile(RAW/'rent.zip') as z:
        frames=[]
        for year in [2022,2023]:
            with z.open(f'{year}.csv') as f: d=pd.read_csv(f,encoding='gbk')
            d['source_row']=d['Unnamed: 0']; d=d.drop(columns='Unnamed: 0')
            d['year']=year
            d['row_id']=[f'{year}_{i:05d}' for i in range(len(d))]
            d=d.rename(columns={'地铁出入口距离':'source_metro','地铁站出入口':'source_metro'})
            frames.append(d)
    d=pd.concat(frames,ignore_index=True)
    input_n=len(d)
    # Identity is unknown. This removes identical observed records only, within year.
    subset=[c for c in d if c not in ['source_row','row_id']]
    dup=d.duplicated(subset=subset)
    rejected=d[dup].copy(); rejected['reason']='identical_record_within_year'
    d=d[~dup].copy()
    d=d.rename(columns={'价格':'monthly_rent','房间面积':'area','单位价格':'source_unit_rent','x_84':'lon','y_84':'lat',
                       'x_火星':'lon_gcj','y_火星':'lat_gcj','层数':'total_floors','高层/低层':'floor_band'})
    valid=(d.monthly_rent.gt(0)&d.area.gt(0)&d.lon.between(115,118)&d.lat.between(39,42))
    bad=d[~valid].copy(); bad['reason']='invalid_positive_value_or_coordinates'
    pd.concat([rejected,bad],ignore_index=True).to_csv(DATA/'rejected_rows.csv',index=False,encoding='utf-8-sig')
    d=d[valid].copy()
    d['unit_rent']=d.monthly_rent/d.area
    d['log_unit']=np.log(d.unit_rent)
    d['south']=d['朝向'].isin(['south-facing','facing-south']).astype(int)
    d['finished']=d['装修'].eq('finishing').astype(int)
    d['elevator']=d['是否yes电梯'].eq('yes').astype(int)
    d['gas']=d['是否yes燃气'].eq('yes').astype(int)
    d['heating']=d['供暖类型'].replace({'集中供暖':'central','Centralized heating':'central',
                                         '自采暖':'individual','Individual heating':'individual'})
    # DataV is operationally treated as GCJ-02. Join in the same numeric frame.
    districts=gpd.read_file(RAW/'district_gcj02.json')
    geo=gpd.GeoDataFrame(d,geometry=gpd.points_from_xy(d.lon_gcj,d.lat_gcj),crs=districts.crs)
    j=gpd.sjoin(geo,districts[['name','geometry']],how='left',predicate='intersects')
    if j.row_id.duplicated().any(): raise ValueError('Ambiguous district match')
    d['district']=j['name'].fillna('unmatched').to_numpy()
    alt=gpd.sjoin(gpd.GeoDataFrame(d,geometry=gpd.points_from_xy(d.lon,d.lat),crs=districts.crs),
                   districts[['name','geometry']],how='left',predicate='intersects')
    if alt.row_id.duplicated().any(): raise ValueError('Ambiguous alternate district match')
    d['district_wgs_direct']=alt['name'].fillna('unmatched').to_numpy()
    # WGS-84 -> UTM50N only. pyproj is NOT a GCJ-02 converter.
    xy=gpd.GeoSeries(gpd.points_from_xy(d.lon,d.lat),crs=4326).to_crs(32650)
    d['x_m']=xy.x.to_numpy(); d['y_m']=xy.y.to_numpy()
    for size in [1000,2000]:
        d[f'block_{size}']=(np.floor(d.x_m/size).astype(int).astype(str)+'_'+np.floor(d.y_m/size).astype(int).astype(str))
    d['location']=d.lon.round(5).astype(str)+'_'+d.lat.round(5).astype(str)
    stations=pd.read_csv(RAW/'stations_2020.csv').drop_duplicates(['lat','lng'])
    # Published coordinates match geographic WGS-84 landmarks; datum not explicit in README.
    tree=BallTree(np.deg2rad(stations[['lat','lng']].to_numpy()),metric='haversine')
    dis,idx=tree.query(np.deg2rad(d[['lat','lon']].to_numpy()),k=1)
    d['metro_m']=dis[:,0]*6371008.8
    d['station_2020']=stations.iloc[idx[:,0]].stationname.to_numpy()
    dis2,_=tree.query(np.deg2rad(d[['lat_gcj','lon_gcj']].to_numpy()),k=1)
    d['metro_datum_alt_m']=dis2[:,0]*6371008.8
    center=np.deg2rad([39.9087,116.3975]) # Tiananmen reference in GCJ-02, not CBD
    pts=np.deg2rad(d[['lat_gcj','lon_gcj']].to_numpy())
    h=np.sin((pts[:,0]-center[0])/2)**2+np.cos(pts[:,0])*np.cos(center[0])*np.sin((pts[:,1]-center[1])/2)**2
    d['center_m']=2*6371008.8*np.arcsin(np.sqrt(h))
    d['log_area']=np.log(d.area)
    d['log_metro']=np.log1p(d.metro_m/1000)
    d['log_center']=np.log1p(d.center_m/1000)
    d['train_role']=np.where(d.year.eq(2022),'development','transfer_test')
    # Deterministic 4-fold spatial partition; no coordinate location appears in two folds.
    d['cv_fold']=-1
    train=d[d.year.eq(2022)]
    for fold,(_,va) in enumerate(GroupKFold(4).split(train,groups=train.block_2000)):
        d.loc[train.index[va],'cv_fold']=fold
    trainloc=set(train.location)
    d['seen_2022_location']=d.location.isin(trainloc)
    trtree=cKDTree(train[['x_m','y_m']])
    d['nearest_2022_m']=trtree.query(d[['x_m','y_m']])[0]
    clean=[*FEATURES,'row_id','year','lon','lat','lon_gcj','lat_gcj','monthly_rent','area','unit_rent','log_unit',
           'source_unit_rent','source_metro','metro_m','center_m','station_2020','block_1000','block_2000','location',
           'x_m','y_m','cv_fold','train_role','seen_2022_location','nearest_2022_m','district_wgs_direct','metro_datum_alt_m']
    d[clean].to_parquet(DATA/'model_table.parquet',index=False)
    d[clean].to_csv(DATA/'model_table.csv',index=False,encoding='utf-8-sig')
    stations.to_csv(DATA/'stations_2020.csv',index=False)
    audit={'raw_n':input_n,'duplicates_removed':int(dup.sum()),'invalid_removed':int((~valid).sum()),'clean_n':len(d),
           'year_n':{str(k):int(v) for k,v in d.groupby('year').size().items()},'unique_locations':int(d.location.nunique()),
           'unmatched_district':int(d.district.eq('unmatched').sum()),'station_n':len(stations),
           'district_datum_disagreement_n':int(d.district.ne(d.district_wgs_direct).sum()),
           'source_unit_max_abs_error':float((d.unit_rent-d.source_unit_rent).abs().max()),
           'year2023_rent_max':float(d[d.year.eq(2023)].monthly_rent.max()),
           '2022_above_8000_pct':float(train.monthly_rent.gt(8000).mean()*100),
           '2023_seen_location_pct':float(d[d.year.eq(2023)].seen_2022_location.mean()*100),
           'missing_features':{k:int(v) for k,v in d[FEATURES].isna().sum().items()}}
    dump(ART/'data_audit.json',audit)
    manifest=[]
    for folder in [RAW,ROOT/'data/geo']:
        for p in folder.rglob('*'):
            if p.is_file() and p.name!='manifest.csv':
                url=SOURCES.get(p.name, 'https://overpass-api.de/api/interpreter (user merged download, historical date unverified)' if p.name=='beijing_metro_stations.json' else 'original user archive; see docs and supplied_source_audit.json')
                manifest.append({'file':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'url':url})
    pd.DataFrame(manifest).to_csv(RAW/'manifest.csv',index=False)
    return d, districts

def pipeline(kind, features=FEATURES, params=None):
    num=[x for x in NUM if x in features]; cat=[x for x in CAT if x in features]
    pre=ColumnTransformer([('num',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),num),
                           ('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cat)])
    if kind=='ridge': model=Ridge(alpha=10)
    elif kind=='median': model=DummyRegressor(strategy='median')
    else: model=XGBRegressor(n_estimators=240,max_depth=3,learning_rate=.04,min_child_weight=15,
                 subsample=.85,colsample_bytree=.9,reg_lambda=10,random_state=SEED,n_jobs=4,**(params or {}))
    return make_pipeline(pre,model)

def train_models(d):
    tr=d[d.year.eq(2022)].copy(); te=d[d.year.eq(2023)].copy()
    protocol={'seed':SEED,'training_year':2022,'transfer_year':2023,'cv':'4 folds by fixed 2km UTM50 blocks, 100m exclusion buffer',
              'run_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'model_table_sha256':hashlib.sha256((DATA/'model_table.parquet').read_bytes()).hexdigest(),
              'target':'log(monthly_rent/area)','features':FEATURES,'candidate_models':['median','ridge','xgb'],
              'xgb':'fixed 240 trees, depth 3, eta .04, min_child_weight 15, L2 10',
              'selection':'No test-driven model or parameter selection; all prespecified models reported',
              'price_processing':'positive-value checks only; no quantile trimming or winsorization',
              'metro':'fixed 2020 legacy network proxy, not complete contemporaneous network',
              'inference':'observational association, 1km spatial cluster covariance; no causal identification'}
    dump(ART/'protocol.json',protocol) # Written before any fit/evaluation.
    cv=[]; oof=[]
    for kind in ['median','ridge','xgb']:
        for fold in range(4):
            va=tr[tr.cv_fold.eq(fold)]; fit=tr[tr.cv_fold.ne(fold)]
            dist=cKDTree(va[['x_m','y_m']]).query(fit[['x_m','y_m']])[0]
            fit=fit[dist>100].copy()
            m=pipeline(kind); m.fit(fit[FEATURES],fit.log_unit)
            pred=np.exp(m.predict(va[FEATURES]))
            cv.append({'model':kind,'fold':fold,'n_train':len(fit),**score(va.unit_rent,pred)})
            oof.append(pd.DataFrame({'row_id':va.row_id,'model':kind,'fold':fold,'actual':va.unit_rent,'prediction':pred}))
    pd.DataFrame(cv).to_csv(ART/'cv_metrics.csv',index=False)
    pd.concat(oof).to_csv(ART/'oof_predictions.csv',index=False)
    results=[]; predictions=te[['row_id','year','unit_rent','monthly_rent','area','district','location','seen_2022_location','nearest_2022_m']].copy()
    models={}
    for kind in ['median','ridge','xgb']:
        m=pipeline(kind); m.fit(tr[FEATURES],tr.log_unit); pred=np.exp(m.predict(te[FEATURES]))
        models[kind]=m; predictions[kind]=pred
        joblib.dump(m,ART/f'{kind}_2022.joblib')
        for name,mask in [('all_2023',np.ones(len(te),dtype=bool)),('seen_location',te.seen_2022_location),
                          ('unseen_location',~te.seen_2022_location),('over_100m_from_2022',te.nearest_2022_m.gt(100))]:
            if np.sum(mask)>1: results.append({'experiment':'transfer','model':kind,'subset':name,**score(te.unit_rent[mask],pred[np.asarray(mask)])})
    # District-specific median is an interpretable geographically informed baseline.
    med=tr.groupby('district').unit_rent.median(); pred=te.district.map(med).fillna(tr.unit_rent.median()).to_numpy()
    predictions['district_median']=pred
    results.append({'experiment':'transfer','model':'district_median','subset':'all_2023',**score(te.unit_rent,pred)})
    # Same target rows and fixed model settings for ablation. No held-out tuning.
    for name,features in [('xgb_no_metro',[f for f in FEATURES if f!='log_metro']),
                          ('xgb_structure_only',[f for f in FEATURES if f not in ['log_metro','log_center','district']])]:
        m=pipeline('xgb',features); m.fit(tr[features],tr.log_unit); pred=np.exp(m.predict(te[features])); predictions[name]=pred
        results.append({'experiment':'ablation','model':name,'subset':'all_2023',**score(te.unit_rent,pred)})
    # 2023 price coverage is <=8000; common observed price support is a sensitivity only.
    # This condition uses the observed target and is NOT a deployable filtering rule.
    common_tr=tr[tr.monthly_rent.le(8000)]
    for kind in ['median','ridge','xgb']:
        m=pipeline(kind); m.fit(common_tr[FEATURES],common_tr.log_unit)
        results.append({'experiment':'price_support_sensitivity','model':kind,'subset':'all_2023',**score(te.unit_rent,np.exp(m.predict(te[FEATURES])) )})
    # Alternative datum assumption sensitivity, applied consistently to train and test.
    alt_tr=tr.copy(); alt_te=te.copy()
    for z in [alt_tr,alt_te]: z['log_metro']=np.log1p(z.metro_datum_alt_m/1000); z['district']=z.district_wgs_direct
    m=pipeline('xgb'); m.fit(alt_tr[FEATURES],alt_tr.log_unit)
    results.append({'experiment':'datum_sensitivity','model':'xgb','subset':'all_2023',**score(te.unit_rent,np.exp(m.predict(alt_te[FEATURES])) )})
    predictions.to_csv(ART/'transfer_predictions.csv',index=False)
    metrics=pd.DataFrame(results); metrics.to_csv(ART/'metrics.csv',index=False)
    dump(ART/'metrics.json',metrics.to_dict(orient='records'))
    perm=permutation_importance(models['xgb'],te[FEATURES],te.log_unit,scoring='neg_mean_absolute_error',n_repeats=5,random_state=SEED,n_jobs=1)
    pd.DataFrame({'feature':FEATURES,'increase_log_MAE':perm.importances_mean,'std':perm.importances_std}).sort_values('increase_log_MAE',ascending=False).to_csv(ART/'permutation_importance.csv',index=False)
    import shap
    sam=te.sample(min(512,len(te)),random_state=SEED)
    x=models['xgb'][0].transform(sam[FEATURES]); explainer=shap.TreeExplainer(models['xgb'][-1]); vals=explainer.shap_values(x)
    names=models['xgb'][0].get_feature_names_out()
    pd.DataFrame({'feature':names,'mean_abs_SHAP_log_rent':np.abs(vals).mean(axis=0)}).sort_values('mean_abs_SHAP_log_rent',ascending=False).to_csv(ART/'shap_importance.csv',index=False)
    np.savez_compressed(ART/'shap_sample.npz',values=vals,row_id=sam.row_id.to_numpy(dtype=str),features=names)
    # Paired 2km spatial-block bootstrap for XGB versus ridge RMSE difference on 2023.
    rng=np.random.default_rng(SEED); groups=te.block_2000.to_numpy(); unique=np.unique(groups)
    e1=(predictions.xgb.to_numpy()-te.unit_rent.to_numpy())**2; e2=(predictions.ridge.to_numpy()-te.unit_rent.to_numpy())**2
    agg=pd.DataFrame({'group':groups,'e1':e1,'e2':e2}).groupby('group').agg(n=('e1','size'),s1=('e1','sum'),s2=('e2','sum'))
    ix=rng.integers(0,len(agg),(500,len(agg))); a=agg.to_numpy(); diff=np.sqrt(a[ix,1].sum(1)/a[ix,0].sum(1))-np.sqrt(a[ix,2].sum(1)/a[ix,0].sum(1))
    dump(ART/'block_bootstrap.json',{'replicates':500,'block_m':2000,'groups':len(agg),'XGB_minus_Ridge_RMSE_CI95':np.quantile(diff,[.025,.975]).tolist()})
    return metrics,predictions

FORMULA='log_unit ~ log_area + log_metro + log_center + finished + south + elevator + gas + total_floors + C(floor_band) + C(heating) + C(district) + C(year)'

def inference(d):
    rows=[]; diag=[]
    alternate=d.copy()
    alternate['log_metro']=np.log1p(alternate.metro_datum_alt_m/1000)
    alternate['district']=alternate.district_wgs_direct
    for name,z in [('pooled',d),('2022',d[d.year.eq(2022)]),('2023',d[d.year.eq(2023)]),('common_price_support',d[d.monthly_rent.le(8000)]),('datum_alternative',alternate)]:
        model=smf.ols(FORMULA,z).fit(cov_type='cluster',cov_kwds={'groups':z.block_1000},use_t=True)
        ci=model.conf_int()
        for term in model.params.index:
            rows.append({'specification':name,'term':term,'coefficient':model.params[term],'cluster_SE':model.bse[term],
                         'p_value':model.pvalues[term],'ci_lower':ci.loc[term,0],'ci_upper':ci.loc[term,1]})
        x=model.model.exog
        diag.append({'specification':name,'n':int(model.nobs),'clusters_1km':z.block_1000.nunique(),'R2':model.rsquared,'adjusted_R2':model.rsquared_adj,
                     'rank':int(np.linalg.matrix_rank(x)),'columns':x.shape[1], 'BP_p_value_exploratory':het_breuschpagan(model.resid,x)[1],
                     'jarque_bera_p_value_exploratory':stats.jarque_bera(model.resid).pvalue})
        if name=='pooled':
            (ART/'ols_summary.txt').write_text(model.summary().as_text(),encoding='utf-8')
            pd.DataFrame({'term':model.model.exog_names,'VIF':[variance_inflation_factor(x,i) for i in range(x.shape[1])]}).to_csv(ART/'vif.csv',index=False)
            loc=z.assign(residual=model.resid.to_numpy()).groupby('location').agg(x=('x_m','first'),y=('y_m','first'),residual=('residual','mean'))
            knn=cKDTree(loc[['x','y']]).query(loc[['x','y']],k=9)[1][:,1:]
            u=loc.residual.to_numpy(); u=u-u.mean()
            def moran(v): return float(np.sum(v[:,None]*v[knn])/8/np.sum(v*v))
            obs=moran(u); rng=np.random.default_rng(SEED); null=np.array([moran(rng.permutation(u)) for _ in range(499)])
            dump(ART/'residual_moran.json',{'n_unique_locations':len(loc),'k':8,'I':obs,'permutations':499,
                 'two_sided_permutation_p':float((1+np.sum(np.abs(null-null.mean())>=abs(obs-null.mean())))/500),
                 'interpretation':'Residual spatial dependence diagnostic; cluster SE do not establish causal identification'})
    coef=pd.DataFrame(rows); coef.to_csv(ART/'coefficients.csv',index=False)
    pd.DataFrame(diag).to_csv(ART/'ols_diagnostics.csv',index=False)
    return coef

def figures(d,districts,metrics,preds,coef):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
    def save(name):
        plt.savefig(FIG/f'{name}.pdf'); plt.savefig(FIG/f'{name}.png',dpi=200); plt.close()
    fig,ax=plt.subplots(figsize=(9,6))
    districts.boundary.plot(ax=ax,color='#b3bdc6',linewidth=.5)
    s=ax.scatter(d.lon_gcj,d.lat_gcj,c=d.unit_rent,cmap='viridis',vmin=30,vmax=180,s=3,alpha=.6,rasterized=False)
    ax.set(xlim=(115.7,117.2),ylim=(39.5,40.5),xlabel='Longitude (operational GCJ-02)',ylabel='Latitude',title='Observed whole-unit rental listings, 2022 and 2023')
    plt.colorbar(s,ax=ax,label='CNY / square metre / month (colour clipped only)'); save('spatial_rent')
    fig,axs=plt.subplots(1,2,figsize=(10,4))
    for year,color in [(2022,'#28698b'),(2023,'#cc7c46')]:
        z=d[d.year.eq(year)]
        axs[0].hist(z.monthly_rent,bins=np.arange(0,30001,1000),density=True,histtype='step',color=color,label=str(year),linewidth=2)
        axs[1].hist(z.unit_rent,bins=np.arange(0,351,10),density=True,histtype='step',color=color,label=str(year),linewidth=2)
    axs[0].set(xlabel='Monthly rent (CNY)',ylabel='Density',title='2023 observed maximum = CNY 8,000')
    axs[1].set(xlabel='Unit rent (CNY / m2 / month)',ylabel='Density',title='Different sample composition'); axs[0].legend(); axs[1].legend(); save('sample_shift')
    district=d.groupby(['district','year']).unit_rent.agg(['size','median','mean']).reset_index(); district.to_csv(ART/'district_summary.csv',index=False,encoding='utf-8-sig')
    year=d.groupby('year').agg(n=('row_id','size'),median_unit=('unit_rent','median'),mean_unit=('unit_rent','mean'),median_monthly=('monthly_rent','median'),max_monthly=('monthly_rent','max'),median_area=('area','median'))
    year.to_csv(ART/'year_summary.csv')
    fig,ax=plt.subplots(figsize=(8,4))
    m=metrics[(metrics.experiment=='transfer')&(metrics.subset=='all_2023')]
    ax.bar(m.model,m.RMSE,color=['#aab5bd','#438b9e','#c77c4a','#798c64']); ax.set(ylabel='RMSE (CNY / m2 / month)',title='2022 fit, 2023 cross-snapshot transfer'); save('transfer_error')
    fig,ax=plt.subplots(figsize=(6,5)); ax.hexbin(preds.unit_rent,preds.xgb,gridsize=38,cmap='Blues',mincnt=1)
    ax.plot([0,350],[0,350],color='#cc7c46'); ax.set(xlabel='Observed unit rent',ylabel='XGBoost prediction',xlim=(0,350),ylim=(0,350),title='2023 transfer predictions'); save('prediction_scatter')
    imp=pd.read_csv(ART/'permutation_importance.csv').head(8).iloc[::-1]
    fig,ax=plt.subplots(figsize=(7,4)); ax.barh(imp.feature,imp.increase_log_MAE,color='#438b9e'); ax.set(xlabel='Increase in 2023 log MAE after permutation',title='Post-hoc predictive importance'); save('importance')
    fig,ax=plt.subplots(figsize=(8,4))
    z=coef[coef.term.eq('log_metro')].copy(); x=np.arange(len(z)); ax.errorbar(x,z.coefficient,yerr=[z.coefficient-z.ci_lower,z.ci_upper-z.coefficient],fmt='o',color='#28698b',capsize=5)
    ax.axhline(0,color='gray',linewidth=.8); ax.set(xticks=x,xticklabels=z.specification,title='Legacy metro proximity association',ylabel='Coefficient of log(1 + distance in km)'); save('metro_association')
    bins=[0,.5,1,2,5,10,100]; a=d.assign(metro_bin=pd.cut(d.metro_m/1000,bins,right=False))
    out=a.groupby(['year','metro_bin'],observed=True).unit_rent.agg(['size','median','mean']).reset_index(); out.to_csv(ART/'metro_bins.csv',index=False)
    fig,ax=plt.subplots(figsize=(8,4))
    for year,color in [(2022,'#28698b'),(2023,'#cc7c46')]:
        z=out[out.year.eq(year)]; ax.plot(z.metro_bin.astype(str),z['median'],marker='o',label=str(year),color=color)
    ax.set(xlabel='Distance to nearest 2020 station (km)',ylabel='Median unit rent',title='Descriptive gradient, without causal adjustment'); ax.legend(); save('metro_gradient')

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--download',action='store_true'); args=ap.parse_args()
    download(force=args.download)
    d,dist=prepare(); print('Prepared',len(d),'rows',flush=True)
    metrics,preds=train_models(d); print(metrics.to_string(index=False),flush=True)
    coef=inference(d); figures(d,dist,metrics,preds,coef)
    versions={m:__import__(m).__version__ for m in ['numpy','pandas','geopandas','scipy','sklearn','xgboost','statsmodels','shap','matplotlib','joblib','pyarrow']}
    dump(ART/'run_environment.json',{'python':platform.python_version(),'packages':versions,'completed_utc':datetime.now(timezone.utc).isoformat()})
    print('Complete:',ROOT,flush=True)

if __name__=='__main__': main()
