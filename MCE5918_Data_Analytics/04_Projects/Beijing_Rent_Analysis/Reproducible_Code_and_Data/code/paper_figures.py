"""Publication column-sized vector figures, with readable final-size labels."""
from pathlib import Path
import pandas as pd,geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R=Path(__file__).resolve().parents[1]; out=R/'reports/course_paper/images';out.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':7.5,'axes.titlesize':8,'axes.labelsize':7.5,
 'xtick.labelsize':7,'ytick.labelsize':7,'axes.spines.top':False,'axes.spines.right':False,'savefig.bbox':'tight'})
d=pd.read_parquet(R/'data/processed/model_table.parquet')
fig,ax=plt.subplots(figsize=(3.2,2.35)); gpd.read_file(R/'data/raw/district_gcj02.json').boundary.plot(ax=ax,color='#aebbc2',linewidth=.35)
pts=ax.scatter(d.lon_gcj,d.lat_gcj,c=d.unit_rent,cmap='viridis',vmin=30,vmax=180,s=.65)
ax.set(xlim=(115.7,117.2),ylim=(39.5,40.5),xticks=[116,116.5,117],yticks=[39.6,40,40.4],xlabel='Longitude (GCJ-02 assumption)',ylabel='Latitude')
fig.colorbar(pts,ax=ax,label='CNY / m2 / month',pad=.025,fraction=.05); fig.savefig(out/'map.pdf');plt.close(fig)
m=pd.read_csv(R/'artifacts/metrics.csv');m=m[m.experiment.eq('transfer')&m.subset.eq('all_2023')].set_index('model')
fig,ax=plt.subplots(figsize=(3.2,2.1)); ax.bar(['Median','District','Ridge','XGB'],m.loc[['median','district_median','ridge','xgb'],'RMSE'],color=['#aab5bd','#798c64','#438b9e','#c77c4a'])
ax.set(ylabel='RMSE (CNY / m2 / month)');fig.tight_layout(pad=.4);fig.savefig(out/'transfer.pdf');plt.close(fig)
imp=pd.read_csv(R/'artifacts/permutation_importance.csv').head(8).iloc[::-1]
labels={'log_center':'Center distance','log_area':'Area','district':'District','log_metro':'Metro distance',
        'finished':'Finish','total_floors':'Total floors','elevator':'Elevator','floor_band':'Floor band'}
fig,ax=plt.subplots(figsize=(3.2,2.15));ax.barh(imp.feature.map(lambda x:labels.get(x,x)),imp.increase_log_MAE,color='#438b9e')
ax.set(xlabel='Increase in transfer log MAE');fig.tight_layout(pad=.4);fig.savefig(out/'importance.pdf');plt.close(fig)
print(out)
