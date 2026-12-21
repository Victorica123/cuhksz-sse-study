"""Build evidence-linked reports from persisted experiment tables."""
from pathlib import Path
import json, math, shutil
import numpy as np
import pandas as pd

R=Path(__file__).resolve().parents[1]; A=R/'artifacts'; P=R/'reports'; D=R/'docs'
audit=json.loads((A/'data_audit.json').read_text(encoding='utf-8'))
metrics=pd.read_csv(A/'metrics.csv'); coef=pd.read_csv(A/'coefficients.csv'); diag=pd.read_csv(A/'ols_diagnostics.csv')
vif=pd.read_csv(A/'vif.csv'); cv=pd.read_csv(A/'cv_metrics.csv'); year=pd.read_csv(A/'year_summary.csv')
boot=json.loads((A/'block_bootstrap.json').read_text()); moran=json.loads((A/'residual_moran.json').read_text())
data=pd.read_parquet(R/'data/processed/model_table.parquet')
def write(p,s): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s.strip()+'\n',encoding='utf-8')
def tbl(df):
    z=df.copy()
    for c in z.select_dtypes('float'):
        z[c]=z[c].map(lambda x:f'{x:.2g}' if 'p_value' in c else f'{x:.3f}')
    return '| '+' | '.join(z.columns)+' |\n| '+' | '.join(['---']*len(z.columns))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in z.to_numpy())
main=metrics[(metrics.experiment=='transfer')&(metrics.subset=='all_2023')].set_index('model')
x=main.loc['xgb']; ri=main.loc['ridge']; c=coef[(coef.specification=='pooled')&(coef.term=='log_metro')].iloc[0]
premium=(np.exp(c.coefficient*(np.log1p(.5)-np.log1p(1.5)))-1)*100
ci=sorted((np.exp(np.array([c.ci_lower,c.ci_upper])*(np.log1p(.5)-np.log1p(1.5))))*100-100)
improve=(ri.RMSE-x.RMSE)/ri.RMSE*100
facts={'clean_n':audit['clean_n'],'train_n':audit['year_n']['2022'],'test_n':audit['year_n']['2023'],
       'XGB_RMSE':x.RMSE,'XGB_MAE':x.MAE,'XGB_R2':x.R2,'XGB_MAPE':x.MAPE_pct,'Ridge_RMSE':ri.RMSE,
       'relative_RMSE_reduction_pct':improve,'metro_beta':c.coefficient,'metro_p':c.p_value,
       'metro_CI':[c.ci_lower,c.ci_upper],'metro_500m_vs_1500m_association_pct':premium,'metro_premium_CI':ci}
write(A/'report_facts.json',json.dumps(facts,ensure_ascii=False,indent=2))

write(D/'proposal/选题改进与要求核查.md',f'''
# 北京租房选题改进与课程要求核查

核查日期：2026-11-02。最终题目：**北京整租挂牌租金的空间差异、既有地铁邻近性关联与跨年样本迁移**。

## 1. 选题判断

选题可以成立，而且比原蛋壳单源描述项目更符合 Urban Data Analysis。真正的改进是构造独立空间数据、控制样本口径和验证依赖结构。当前已完成数据、实证、解释、报告和展示初稿。结果描述公开归档房源中的关联与样本迁移，不代表全市成交市场或交通建设的因果收益。

## 2. 原方案需要修正的地方

| 原方案问题 | 本次改进及落实证据 |
| --- | --- |
| 把跨年等同于跨城比较 | 单城符合L1第6页；跨年不能替代跨城，跨城仅为鼓励项 |
| 宣称2023地铁字段是数量 | 原始值17.469到41573.686且含小数，字段名不足以证明单位。两年原列均退出模型，使用同一独立站点表重新计算 |
| 地铁站时点未固定 | 使用作者标注为2020年的340站既有网络，称“既有网络邻近性”；不称完整2022/2023网络 |
| 把文件年份当严格前瞻预测 | 无挂牌日期和采样框。2023月租最大8000元，2022最大70000元。改称跨年标记快照迁移，保留价格支持敏感性 |
| 单价预测可能混入月租/原单价 | 11项输入明确排除全部价格列、ID、原始地铁列及价格派生信息 |
| 随机拆分或只按年份即可保证泛化 | 2022四折2km空间分组并排除距验证点100m内训练点；2023区分既见/未见位置和超过100m样本 |
| 全样本winsorize后评估 | 仅正值/坐标有效性筛查，不按全样本分位数修改目标或面积，完整保留真实尾部 |
| 预设R²≥0.65、p<0.05等“合格线” | 移除结果导向门槛；固定基线和XGB参数，报告所有结果、CI及反例 |
| 所在层/总层数可直接计算 | 数据只有楼层分段和层数，无法恢复实际所在层，使用分段类别与总层数 |
| 朝向/供暖值跨年统一不足 | 对齐south-facing/facing-south、集中供暖/Centralized heating等，避免把编码变化当市场变化 |
| pyproj可直接转GCJ-02 | pyproj只用于WGS84到UTM50N；DataV与火星列按同框匹配，并做坐标假设敏感性 |
| concat不reset_index必然去重错误 | pandas的drop_duplicates按列值去重，reset_index本身不是去重正确性条件。本实现显式定义同年去重键并保存行ID |
| 数据许可一概写ODbL | OSM的ODbL不能套给DataV/Kaggle。分开记载，Kaggle/DataV许可未核定 |
| K-means/POI/SHAP全部堆入主线 | 保留OLS与XGB，SHAP为补充解释；POI口径不明，聚类不帮助核心问题，移出主实验 |

## 3. 按原课件逐项核查

原始依据：上级目录课件/L1-Intro.pdf，PDF文件第4–8页。项目目录内保存相关页文字摘录与源文件SHA256，见课程要求摘录.txt。

| 要求 | 证据 | 判断 |
| --- | --- | --- |
| 城市真实问题，允许单城 | 北京住房空间价格差异与交通邻近性，空间地图/关联模型 | 满足内容要求 |
| 至少两个不同数据源 | 房源归档、DataV区界、独立研究站点表，3类来源 | 满足 |
| 独立采集与来源记录 | 本机既有下载房源压缩包归档，本次重新获取区界与站点；URL/版本/SHA256清单 | 满足记录要求；原始房源发布方真实性仍有核验边界 |
| 足够样本，举例回归>1000 | 原始8503，清洗7621，训练3437，迁移4184；不是全城完整覆盖 | 满足示例规模 |
| 至少一个推断/预测模型 | OLS、Ridge、XGBoost及全局/分区基线 | 满足 |
| 推断需p值与VIF诊断 | 系数、1km聚类SE、CI、VIF、异方差与空间残差诊断落盘 | 满足；不承诺所有VIF<5 |
| 经典ML需特征重要性 | 原始特征置换重要性、512行SHAP解释、地铁与区位消融 | 满足 |
| 展示包含topic/dataset/results/discussion | 11页10分钟正文及逐页讲稿 | 满足原课件10分钟展示要求 |
| 正文4页双栏，模板另发 | 可编译英文4页双栏TeX/PDF，中文完整报告作补充 | 页数满足；待课程正式模板适配 |
| 最多5人，组员应有相称贡献 | 文稿署名Group43，未替组员虚构分工 | 提交前填写真实成员/学号/贡献 |

**结论：已达到可从L1核查的选题、数据规模、多源、建模与分析内容要求。不能据此宣称完成所有最终提交要求。** 原方案记录的Blackboard规格为7+3分钟、3–4页、slides 11/22与report 12/18，但未找到本次可直接读取的公告原件。L1为10+3分钟、4页双栏。用户明确按L1执行：10分钟正文+3分钟问答、4页双栏；当前11页展示和4页正文已按此制作。最终模板、成员信息和许可/AI使用政策由提交者核对；原方案日历日期不作为已核实要求。

## 4. 改进后的研究问题与实际结论

RQ1：样本租金在空间和两份年份标记快照间如何变化？报告分区分布、样本量、面积与价格覆盖，避免把样本差异当市场指数。

RQ2：控制结构属性、行政区和年份后，距既有地铁更近是否与更高单价关联？合并样本地铁系数{c.coefficient:.4f}，95%CI[{c.ci_lower:.4f}, {c.ci_upper:.4f}]；由1.5km到0.5km对应约{premium:.2f}%条件关联，不能解释为建设地铁的收益。

RQ3：空间验证与跨快照迁移下，XGB能否超过简单基线？2023迁移R²={x.R2:.3f}、MAE={x.MAE:.2f}元/㎡/月。剥离地铁的误差变化很小，区位整体的信息量更大。

## 5. 继续提高质量的优先顺序

第一，找回数据发布页和爬取说明，核实2023是否按月租上限筛选。第二，补充有明确坐标系和开通日期的2022/2023官方站点，对既有网络代理做替换敏感性。第三，有房源ID和采集日后再做真正的新房源时间外推。若有额外时间，再考虑跨城复现同一验证协议；不建议先堆聚类或深度学习。
''')

write(P/'dataset/数据集报告.md',f'''
# 北京整租挂牌数据集与质量报告

## 1. 数据范围与来源

原始房源压缩包有2022.csv（3791行）与2023.csv（4712行），GBK编码，各24列含序号。原方案注明Kaggle lumoscheng/beijing-rent-dataset。本次对应下载页/API及备选链接返回404，因此从本机已有bjrent.zip归档；原始文件不改写，SHA256见data/raw/manifest.csv。没有重新爬取链家，也无法独立认证爬虫过程、标签年份或整个市场覆盖。数据全部标为whole rent，仅讨论整租。

第二源DataV北京区界，下载自https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json ，含16区。本次HTTP200取得101117字节。第三源Jiang等研究仓库的2020站点，固定提交e94265994137727ddecf2474c60de739e363959f，340个不同坐标站点。具体URL及MIT声明均归档。

## 2. 清洗与样本流转

| 阶段 | 行数/规则 |
| --- | --- |
| 原始合并 | 8503 |
| 同年完全重复记录 | 删除882，序号和新建row_id不参加去重 |
| 价格、面积、坐标有效性 | 非正值/坐标明显超出区域0条 |
| 最终 | 7621，2022=3437，2023=4184 |
| 位置代理 | 坐标保留5位小数共3247组；不是经过认证的小区或房屋ID |
| 区级匹配 | 7621条全部匹配，覆盖14个有房源区，不代表16区均有充分观测 |

不删除真实高价记录，不全样本winsorize，不填补目标。原单价与月租/面积重算值最大绝对差{audit['source_unit_max_abs_error']:.2g}，符合舍入误差。全部删除记录见rejected_rows.csv，可以追溯源年份和源行号。

## 3. 口径核验

2023地铁原列含连续小数，不能认定为数量。数据中的公交/超市/写字楼/学校字段全部最小为1，空间缓冲区和计数方法不明。上述字段只归档，不进入主模型。2023朝向值为facing-south与non facing-south；2022为south-facing与non south-facing。南向通过正向值白名单识别，避免在non字符串中误匹配south。

供暖对齐中英文两类。装修finishing/unfinished按类别二元处理，不宣称更多等级。楼层为high/middle/low/basement分段，没有所在楼层的精确数值，不能构造相对层高。租赁方式恒定，不作为特征。

## 4. 空间口径与时点

房源包含WGS84和火星坐标列。WGS84用于大圆距离与UTM50N位置分组，距离以米计算。到最近地铁是站点中心的直线距离，不是步行距离、出入口距离或通勤时长。站点原仓库未明确标注datum，数值与已知WGS84地标一致，作为操作性假设保留。使用另一坐标假设的敏感性，不构成datum认证。

区界按GCJ02操作性假设，与房源火星列在同一数字框匹配。直接用WGS84列匹配的区名会改变435条（5.71%）；报告这一不确定性并对预测和推断做联合替代敏感性。pyproj仅用于WGS84/UTM转换，不承担GCJ02转换。

市中心参考点为天安门（GCJ02近似116.3975,39.9087），是明确固定的中心代理，不称CBD。地铁用2020既有网络，在两份快照中一致，因此不含未来新站，但会漏掉2021以后开通站。该指标衡量legacy network proximity，不能称完整历史地铁可达性。

## 5. 样本选择与划分

{tbl(year)}

2023观察月租上限8000元，2022达到70000元；2022有{audit['2022_above_8000_pct']:.2f}%超过8000元，提示价格筛选/样本构成差异，具体原因未核实。禁止直接将两年均值差解释为北京租金降幅。

train_role=development指2022；transfer_test指2023。2022按2km格4折，100m邻近排除只作用于该折训练集；缺失处理和编码仅在训练折拟合。2023的{audit['2023_seen_location_pct']:.2f}%位置代理见于2022，必须分组报告。全部行的cv_fold、block、location与最近训练点距离保留在model_table。

## 6. 字段与复现

完整逐字段说明在data_dictionary.csv。11项主输入：log_area、log_metro、log_center、total_floors、south、finished、elevator、gas、floor_band、heating、district。log_metro=log(1+地铁公里)，log_center同理，目标log_unit=log(月租/面积)。不把价格或目标构成变量月租带入输入。year只用于合并截面回归控制，不用于2022预测2023的特征。

data/processed提供CSV与Parquet等价版本；data/raw保存原始ZIP、解压CSV、区界和站点。code/run_project.py从ZIP重新构建表、模型、预测与图表，无需访问已失效的Kaggle链接。只有显式--download才强制重新下载；网络失败会停止而不会替换为假数据。

## 7. 许可与来源边界

研究仓库MIT声明在data/raw/stations_LICENSE.txt，保留署名。Kaggle原页与DataV许可条款本次未能核定，不能将其称为ODbL或认定公开下载即允许任意传播。当前提交包面向本地课程审阅，公开发布前核实原始数据授权。未包含联系人或电话；坐标可能有楼盘层级精度，不用于识别个人。
'''.replace('覆盖14个有房源区',f'覆盖{data.district.nunique()}个有房源区'))

metro_table=coef[coef.term.eq('log_metro')][['specification','coefficient','cluster_SE','p_value','ci_lower','ci_upper']]
write(P/'project/项目完整报告.md',f'''
# 北京整租挂牌租金的空间差异、既有地铁邻近性关联与跨年样本迁移

Group43 · CIE6006/MCE5918 Data Analytics · 2026-11-02

## 摘要

本项目融合公开房源归档、北京区界与独立研究站点表，分析2022/2023标记整租挂牌样本。8503条原始记录经同年完全记录去重保留7621条。控制结构属性、区位与年份的特征价格回归发现，距2020既有地铁站更远与单位面积月租更低相关。XGBoost在2022四折空间验证中平均RMSE为{cv[cv.model.eq('xgb')].RMSE.mean():.2f}元/㎡/月，在2023迁移样本中RMSE为{x.RMSE:.2f}、R²为{x.R2:.3f}，超过Ridge和地区中位数基线。移除地铁输入的增量损失很小，整体区位特征更有信息。2023价格覆盖、重复位置、坐标假设和残差空间相关限制外推与因果解释。结果是归档样本内关联与回顾性迁移证据。

## 1. 城市问题与研究贡献

租户比较住房时需要同时考虑房屋属性与城市位置。本研究关注交通邻近性是否在控制可观测条件后仍有价格关联，以及模型跨不同年份标记样本是否仍能预测。没有收入数据，不能直接衡量居民住房可负担性；没有通勤轨迹和步行路网，不能推断通勤时间节省。

原P6项目只有单源聚合与可视化。本项目新完成三源融合、跨年类别协调、空间依赖验证、聚类稳健回归和受限样本迁移。没有复用蛋壳合成数据或旧项目的任何数值，也不把OLS、XGB或SHAP称为算法创新。改进贡献是数据与验证设计。

## 2. 数据来源与证据等级

核心ZIP来自本机此前保存的Kaggle下载，2022.csv=3791条，2023.csv=4712条。原方案注明链家来源，但本次发布页和API返回404，没有独立核实采集日期、过滤规则或平台原始页面。本文称“公开房源归档”，不将其视作随机市场样本。独立空间源为DataV北京16区边界和Jiang等2020站点表[1–3]。后者固定仓库提交并保留MIT声明。

三源文件、压缩包、解压CSV、取得方法、字节数及SHA256全部落盘。房源归档内容不改写，清洗排除表保留理由。来源和许可边界见第三方说明，明确区分本地复现和公开发布授权。

用户指定P10目录已有原始CSV和ZIP，与本次使用的归档逐字节一致，现全部保留。该目录另有430条OSM地铁节点，经审计含425条station、2条stop、2条construction、1条subway_entrance，只有390个不同站名；399条没有start_date，合并文件缺少osm3s历史时点元数据。它不能直接当作2022/2023完整已运营站点，作为补充来源留在data/geo与supplied_osm_nodes_audit.csv，不进入历史主模型。此源适用OSM署名及ODbL约束，与DataV许可分开记载。

## 3. 清洗与空间特征

同年重复按实际观测字段识别，源序号和新row_id不参与。删除882条完全重复，其余均通过正月租、正面积和坐标有效性检查。最终2022为3437条，2023为4184条。重算单价为月租/面积，与源单价相符。精确房屋ID和挂牌日期缺失，因此仅用保留5位坐标的位置代理识别依赖，无法确认同一房屋的重复挂牌。

朝向与供暖中英文跨年统一；装修为两类；使用楼层分段和总层数，避免编造实际所在层。原地铁字段、语义不清POI和恒定租赁方式不进入主模型。不按目标分位数删行或截尾。

经纬度距离采用WGS84大圆计算，分组用UTM50N。区界按GCJ02操作性假设与火星列匹配。区界两种坐标假设改变435条区名，已增加敏感性；不能将坐标假设视为独立地理精度认证。站点README未明确datum，其WGS84解释也保留不确定性。

地铁指标是到2020既有站点中心的直线距离，340站保持固定，不包含2021以后扩建；只表示既有网络邻近性。市中心距离以天安门固定参考点计算，不能称到CBD距离。

![图1：公开房源样本的空间分布，颜色按30–180元显示截断，模型使用完整价格。](../figures/spatial_rent.pdf)

## 4. 两份样本的可比性

{tbl(year)}

2023月租最大8000元，2022最大70000元，且2022约22%高于8000元。这是样本支持差异的直接证据，是否源于抓取筛选未知。面积、位置和房型构成也可能不同，不能由均值或年份系数推出全市涨跌幅。

![图2：月租和单价分布显示样本支持差异。左图为可读性仅显示0–30000元，所有观测用于分析。](../figures/sample_shift.pdf)

## 5. 模型与验证协议

推断模型为log(月租/面积)的多元线性回归，解释变量含log面积、log(1+地铁公里)、log(1+中心公里)、装修、朝向、电梯、燃气、楼层分段、总层数、供暖、行政区与年份固定效应。使用1km空间格聚类标准误及t区间，同时报告VIF、残差分布、异方差与Moran诊断[4]。聚类只控制指定组内相关，不能消除所有空间混杂。

预测以相同11项结构/区位输入比较全局中位数、Ridge（alpha=10）和XGB。XGB固定240树、深度3、学习率0.04、min_child_weight=15、L2=10、行采样0.85、列采样0.9、随机种子5918，无测试集调参或早停。训练log目标后直接取exp得到原尺度预测，没有做smearing均值校正，因此更接近条件几何中心，未保证RMSE最优。

2022按固定2km格做4折，训练样本再排除距该折验证点100米以内的记录；编码、填补和缩放均仅从训练折学习[5]。2022空间CV使用年度全部行的折外预测。2023只用于预设模型的回顾性迁移，按既见位置、未见位置和离训练点超过100米的子集报告。文件年标记并非完整采集时序证明，也没有使用2023特征来调参。

目标、月租、原单价、原地铁字段、ID、POI、年份和原始经纬度均不在预测输入中。行政区、中心距离和地铁距离保留位置解释力。协议在训练前由脚本写出；本次在查看原始样本分布后制定，并非经过第三方预注册。

## 6. 推断结果与诊断

{tbl(metro_table)}

合并样本地铁距离系数为{c.coefficient:.4f}，空间聚类95%CI[{c.ci_lower:.4f}, {c.ci_upper:.4f}]，p={c.p_value:.2g}。由于自变量采用log(1+d公里)，不能说“距离近10%租金涨某固定比例”。按两个指定位置比较，1.5km相对0.5km的差异对应近站房源约{premium:.2f}%较高单价的条件关联（CI约{ci[0]:.2f}%–{ci[1]:.2f}%），假设其他变量相同。这个比较不能证明交通投资会使同一住房涨租。

合并回归调整R²={diag.loc[diag.specification.eq('pooled'),'adjusted_R2'].iloc[0]:.3f}。主要数值变量VIF中log_center为4.69、log_metro为1.95，部分行政区虚拟变量VIF达7.18，不能声称全部小于5或为通过门槛删掉必要固定效应。完整VIF表保留。

异方差检验与正态性诊断拒绝简单经典误差假设。位置聚合后的8近邻残差Moran I={moran['I']:.3f}，499次置换p={moran['two_sided_permutation_p']:.3f}，残差仍有空间依赖。回归中的显著p值应在模型假设下阅读。南向系数在两年份表现不同，是样本/混杂警示，不能据此推荐非南向房源。

![图3：不同年份、可比价格区间与坐标替代假设下的地铁系数和聚类区间。](../figures/metro_association.pdf)

## 7. 预测表现

{tbl(cv.groupby('model')[['RMSE','MAE','R2']].mean().reset_index().rename(columns={'RMSE':'mean_fold_RMSE','R2':'mean_fold_R2'}))}

上表为各折指标的算术均值，不是把R²合并后重算；完整折外逐行预测可以独立复算。

{tbl(main.reset_index()[['model','n','RMSE','MAE','R2','MAPE_pct']])}

XGB跨快照RMSE={x.RMSE:.2f}元/㎡/月，相对Ridge降低{improve:.2f}%。按2023的401个2km格做500次配对空间块bootstrap，XGB减Ridge的RMSE差95%区间为[{boot['XGB_minus_Ridge_RMSE_CI95'][0]:.2f}, {boot['XGB_minus_Ridge_RMSE_CI95'][1]:.2f}]元。该区间条件于固定模型和这份样本，不涵盖采样偏差、数据来源与模型重新训练的不确定性。

![图4：四种模型在相同2023样本上的迁移误差。](../figures/transfer_error.pdf)

2023有2452条位于2022见过的位置，1732条位于未见位置；位置不等于房屋身份。XGB未见位置RMSE=17.66、R²=0.729；距任何训练点超过100米的1627条RMSE=17.59、R²=0.732，仍存在可解释预测力。超100米子集没有证明更大尺度的空间独立性，应与2022空间CV一并阅读。

![图5：2023预测与观测，存在系统性偏高；XGB平均偏差为6.81元/㎡/月。](../figures/prediction_scatter.pdf)

## 8. 消融、价格支持和坐标敏感性

{tbl(metrics[metrics.experiment.ne('transfer')][['experiment','model','RMSE','MAE','R2']])}

去掉地铁后RMSE=16.96，完整模型16.85，改善约0.62%；去掉地铁、中心距离和行政区后RMSE=23.30。不能把整体区位预测力都归功于地铁。统计显著性与新增预测信息回答不同问题。

仅用月租不超过8000的2022行训练后，XGB在2023的RMSE降至14.66，显示模型对样本支持敏感。这个条件由已观察的目标定义，是事后诊断；不能称部署前可用规则，也不能把更好分数升为主结果。坐标替代假设下XGB RMSE=16.87；汇总预测稳定不代表每条区名或最近站距离都准确。

## 9. 模型解释与城市含义

![图6：2023后验原始特征置换重要性，以log-MAE增加量衡量，不用于模型选择。](../figures/importance.pdf)

地铁单变量距离梯度与控制模型都呈一定负向关系，但房屋面积和中心位置等因素也很关键。SHAP使用训练好的2022模型解释固定随机512条2023样本，保存逐行值与均值绝对贡献表。SHAP说明预测分解，不能说明因果驱动；相关特征会分摊重要性。

![图7：按距2020站点距离分箱的单价中位数，属于未控制混杂的描述。](../figures/metro_gradient.pdf)

面向租户，可以将模型用作同类房源比较的辅助线索。面向规划，可据结果提出补充研究的问题，例如新站开通前后是否产生不同变化。当前数据不支持地铁建设收益、租户福利、可负担性负担或全市年度租金指数的政策结论。

## 10. 局限与后续优先级

首先，发布页失效使原爬取过程和年份含义不能独立复核，2023价格上限提示选择偏差。其次，没有精确挂牌日期、房源ID、卧室数量和小区品质等变量，年份/地铁系数可能混杂。再次，既有网络代理遗漏新站，站点datum与区界datum仍为操作性假设，直线距离也不代表步行或网络通勤。最后，回归残差仍有关联，分组验证和聚类区间不等于外部有效性或因果识别。

优先补齐原始采集说明、带开通日期和明确坐标系的站点，再收集带ID/日期的新挂牌样本做严格时间留出。跨城可采用相同清洗与验证协议作为扩展；不为凑算法而先增加K-means。

## 11. 复现与交付

在P10_bj_rent_hedonic目录按README命令创建Python3.12环境，安装锁定依赖，运行code/run_project.py、code/validate_project.py、code/write_reports.py、code/render_reports.py。CSV、模型、预测、系数、协议、分折、重要性、SHAP、bootstrap和图表均随包提供。代码不依赖旧深圳项目。英文4页双栏和10分钟展示配套讲稿，最新课程模板/公告与成员信息仍待提交者确认。

## 参考资料

[1] 原方案给定Kaggle归档来源：https://www.kaggle.com/datasets/lumoscheng/beijing-rent-dataset （本次404，从既有下载归档复现）。

[2] DataV北京区级边界：https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json （版本由本次文件哈希确定）。

[3] Jiang, Dong, Wu, Liu. Quantifying navigation complexity in transportation networks. PNAS Nexus 1(3), pgac126, 2022. 数据：https://github.com/Jzjsnow/navi-complexity 。

[4] statsmodels cluster covariance说明：https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html 。

[5] scikit-learn GroupKFold：https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html 。

[6] Chen and Guestrin. XGBoost: A Scalable Tree Boosting System, 2016. https://arxiv.org/abs/1603.02754 。
''')

# Data dictionary covers every exported column, including audit-only values.
desc={
'row_id':('string','source year + original position','row identity, never an input'),
'year':('year','CSV filename label, unverified exact collection date','OLS control / split only'),
'lon':('degrees','source x_84','WGS84 operational coordinates'), 'lat':('degrees','source y_84','WGS84 operational coordinates'),
'lon_gcj':('degrees','source x_火星','GCJ02 operational coordinates'), 'lat_gcj':('degrees','source y_火星','GCJ02 operational coordinates'),
'monthly_rent':('CNY/month','source 价格','target component; excluded from inputs'),
'area':('m2','source 房间面积','positive observed area'),
'unit_rent':('CNY/m2/month','monthly_rent / area','original-scale target'),
'log_unit':('log CNY/m2/month','natural log(unit_rent)','training target'),
'source_unit_rent':('CNY/m2/month','source 单位价格','consistency audit only'),
'source_metro':('unknown','source differently named metro field','not a model input'),
'metro_m':('m','haversine to nearest 2020 station center','legacy network straight-line proxy'),
'center_m':('m','distance in source GCJ frame to Tiananmen reference','city-center proxy'),
'log_area':('log m2','log(area)','input'), 'log_metro':('log km','log(1+metro_m/1000)','input'),
'log_center':('log km','log(1+center_m/1000)','input'),
'total_floors':('count','source 层数','input, not actual occupied floor'),
'south':('0/1','positive category exact match only','input'), 'finished':('0/1','finishing category','input'),
'elevator':('0/1','yes category','input'), 'gas':('0/1','yes category','input'),
'floor_band':('category','source 高层/低层','input'), 'heating':('category','English/Chinese aligned','input'),
'district':('category','point in DataV boundary, source GCJ frame','input; operational datum assumption'),
'district_wgs_direct':('category','alternate datum assignment','sensitivity only'),
'metro_datum_alt_m':('m','alternate coordinate interpretation','sensitivity only'),
'station_2020':('name','nearest author station record','audit only'),
'block_1000':('ID','floor of UTM coordinates /1000','OLS cluster ID'),
'block_2000':('ID','floor of UTM coordinates /2000','CV / bootstrap ID'),
'location':('ID','WGS84 lon,lat rounded 5 decimals','location proxy, not property ID'),
'x_m':('m','EPSG32650 easting','grouping only'), 'y_m':('m','EPSG32650 northing','grouping only'),
'cv_fold':('ID','2022 GroupKFold, 2023=-1','never a feature'),
'train_role':('category','development / transfer_test','split role'),
'seen_2022_location':('bool','rounded location present in 2022','subgroup audit'),
'nearest_2022_m':('m','minimum UTM distance to 2022 point','subgroup audit')}
pd.DataFrame([{'field':f,'dtype':str(data[f].dtype),'unit':desc[f][0],'construction':desc[f][1],'role':desc[f][2]} for f in data]).to_csv(R/'data/processed/data_dictionary.csv',index=False,encoding='utf-8-sig')

write(R/'THIRD_PARTY_NOTICES.md','''
# Third-party sources and reuse boundaries

Rent archive: the supplied proposal identifies Kaggle lumoscheng/beijing-rent-dataset and Lianjia. Current URL returns 404. Existing local download was copied without modification; hash and contents are recorded. No independent certification of scraping, year labels or reuse license is made. Do not describe this as a fresh Lianjia scrape or unrestricted open data.

Boundary: Alibaba DataV, https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json. Retrieved for this project. Attribution is retained; an open redistribution license was not verified. Do not apply OpenStreetMap's ODbL to DataV.

Stations: Zhuojun Jiang, Lei Dong, Lun Wu and Yu Liu, Quantifying navigation complexity in transportation networks, PNAS Nexus (2022). Repository https://github.com/Jzjsnow/navi-complexity, commit e94265994137727ddecf2474c60de739e363959f, data/subway_info/stations_bj.csv (by 2020). Repository MIT text is included at data/raw/stations_LICENSE.txt, copyright (c) 2022 Jzjsnow. No claim is made that these are the complete 2022/2023 stations or independently surveyed coordinates.

Supplementary OSM source: the user-provided 430-node Overpass merge in data/geo is attributed to OpenStreetMap contributors under ODbL 1.0 (https://www.openstreetmap.org/copyright). It mixes station/stop/construction/entrance types and lacks historical metadata; it is not used as contemporaneous 2022/2023 access.

The local bundle supports coursework review and reproducibility. Before publishing raw third-party data, verify the rent and boundary terms with their publishers. Coursework originality, AI assistance and contribution policies must be checked separately; no member contributions are invented.
''')

write(D/'guides/组员阅读与答辩指南.md',f'''
# 组员阅读与答辩指南

## 先读什么

先读README与选题改进与要求核查，了解为什么改题、满足哪些要求和哪些还要核对。再读中文完整报告第4、6–10节。四页英文是课程正文草稿，详细结果以artifacts的CSV/JSON为准。data/raw是原文件，data/processed是建模成品；不需要解压旧项目或连接API才能读取。

## 一句话结果

7621条整租归档样本中，房屋结构和位置可以解释相当一部分单价差异。XGB在2023样本上的R²为0.736，但年份样本不可直接代表市场涨跌，地铁关联也不等于因果溢价。

## 10分钟逐页讲稿

第1页，20秒：题目与研究对象。我们研究北京整租挂牌样本，关注空间价格差异、与既有地铁的关系，以及模型跨样本预测表现。

第2页，55秒：三类来源和清洗。说明8503到7621、重复记录、2020既有站点。房源是此前下载的公开归档，本次没有重新爬链家。

第3页，55秒：样本可比性。2023月租最高只有8000元，2022达到70000元。价格覆盖不同，因此我们用迁移评估而非市场年度预测表述。

第4页，60秒：验证设计。只用2022建模，四折按2km空间格分组，并排除训练中距验证点100米以内记录。2023分既见与未见位置，所有价格信息都退出输入。

第5页，65秒：推断。地铁系数约-0.1455。其他条件相同时0.5km相对1.5km对应约{premium:.1f}%更高单价的关联，CI为{ci[0]:.1f}%到{ci[1]:.1f}%。强调未控制的小区品质等可能混杂。

第6页，70秒：预测。XGB RMSE16.85、MAE12.24、R²0.736，相对Ridge RMSE降{improve:.1f}%。未见位置R²约0.729，并非只有重复位置有效。

第7页，55秒：消融。移除地铁只有小幅变化，移除整体区位明显变差。统计关联显著不代表它能带来很大的新增预测价值。

第8页，60秒：空间残差与推断边界。Moran I=0.174，置换p=0.002。解释部分VIF超过5和聚类标准误的假设。

第9页，60秒：价格支持敏感性。说明目标定义的可比区间仅作事后诊断，不替换主结果。

第10页，60秒：数据溯源与复现。展示原始归档、哈希、逐行预测和重建入口，说明许可与来源边界。

第11页，40秒：结论与边界。地铁/位置关联和预测可以做，但不能据此证明修地铁会涨租或全市租金下降。下一步补采集说明、明确时点站点和带ID的新挂牌。

全11页合计600秒，问答另留3分钟。

## 常见问答

为什么不是“租金决定因素”？模型只能控制已观测条件，严格说是条件关联，不能证明决定性或因果。

为什么不加K-means？OLS与XGB已经满足方法要求，聚类不能解决当前样本选择和预测验证问题。

为什么用2020地铁？这是有版本说明且在两份样本之前的独立站点数据，可以避免未来站点混入，代价是遗漏新线；报告明确它是既有网络代理。

为什么南向系数有时为负？可能有未观测结构、区位、样本选择或编码残差，不据此解释南向导致低租金，分年结果也不一致。

R²=0.736是不是北京全市预测准确率73.6%？不是。R²衡量这份测试样本的方差解释，相对于该样本均值基准，不是准确率，也不是外部市场保证。

原始许可是否完全核实？没有，MIT站点声明有记录；Kaggle与DataV许可本次未核定，公开发布前需补齐。不要把公开下载等同于任意传播。

谁做了哪些部分？提交者根据实际过程填写真实贡献，本文不为五名组员虚构分工。根据课程要求披露工具/AI协助。
''')

write(R/'README.md',r'''
# 北京整租挂牌租金课程项目

研究北京整租挂牌租金的空间差异、既有地铁邻近性关联与跨年样本迁移。8503条原始房源经同年完全记录去重后保留7621条，融合行政区边界与340个2020既有地铁站。XGBoost在2023标记样本上的RMSE为16.85元/㎡/月、MAE为12.24、R²为0.736。

**完整提交包包含源码。** 包内提供Python/JavaScript脚本、依赖清单、LaTeX源文件、原始与清洗数据、保存模型、逐行预测、报告、PPT和讲稿。虚拟环境、Node依赖、缓存、预览、日志与历史构建副本保留在本机，不装入提交包。

## 从这里开始

- [一页项目介绍 Word](reports/introduction/北京租房项目简要介绍.docx)
- [中文完整报告 PDF](reports/project/北京租房_完整项目报告.pdf) / [Markdown](reports/project/项目完整报告.md)
- [四页双栏课程正文](reports/course_paper/北京租房_四页双栏.pdf) / [LaTeX源码](reports/course_paper/main.tex)
- [10分钟展示 PPTX](reports/presentation/Group43_BeijingRent.pptx) / [讲稿与答辩](docs/guides/组员阅读与答辩指南.md)
- [选题改进与课程要求核查](docs/proposal/选题改进与要求核查.md)
- [数据集报告 PDF](reports/dataset/北京租房_数据集报告.pdf) / [Markdown](reports/dataset/数据集报告.md)
- [源码与运行顺序](code/README.md)、[数据说明](data/README.md)、[实验结果索引](artifacts/README.md)
- [目录整理与交付说明](docs/delivery/目录与交付说明.md)

本机完整ZIP位于`output/北京租房项目_完整提交包.zip`，SHA256位于`output/SHA256.txt`。解压后从包内同名项目目录的本README开始。

## 目录分工

```text
P10_bj_rent_hedonic/
  README.md                   项目入口
  THIRD_PARTY_NOTICES.md       来源与许可边界
  code/                       数据处理 建模 评估 报告 展示 核查 打包源码
  data/
    raw/                      原始归档与来源哈希
    geo/                      用户提供的原始地理文件
    processed/                建模表 字段字典 排除记录
  artifacts/                  冻结实验的模型 预测 指标 回归 解释与诊断
  reports/
    introduction/             一页Word介绍
    project/                  中文完整报告与Markdown
    dataset/                  数据集报告与Markdown
    course_paper/             四页双栏PDF LaTeX与论文矢量图
    presentation/             11页PPT 含讲稿备注
    figures/                  完整报告的PDF与PNG图表
  docs/
    proposal/                 改进方案 课程要求摘录
    guides/                   组员阅读与答辩指南
    archive/                  原始方案与数据清单 仅供历史对照
    delivery/                 目录整理记录 交付文件哈希清单
  output/                     当前完整提交ZIP与SHA256
  tmp/                        本机材料 不入包
    archives/                 历史副本与整理前提交包
    builds/                   TeX与PPT构建 独立解压检查
    previews/                 文档与幻灯片预览
    logs/                     运行与编译日志
    scripts/                  制作期间的一次性脚本
    cache/                    图表缓存
```

## 核查与复现

在项目根目录使用Python 3.12。安装依赖后，先检查已有结果；此步骤不训练模型：

```powershell
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe -r code/requirements.lock.txt
.venv/Scripts/python.exe -X utf8 code/validate_project.py
.venv/Scripts/python.exe -X utf8 code/verify_package.py
```

完整重建使用`code/run_project.py`；报告与展示的生成顺序、Windows中文字体、TeX和Node运行条件见[代码说明](code/README.md)。正常分析从已归档原始文件开始，不需要访问失效的Kaggle链接，也不依赖旧深圳项目。目录整理没有重新训练或重画既有报告。

## 结果边界

2023样本观察月租上限8000元，2022为70000元，采集时序和筛选机制未知；58.6%的2023行位于2022出现过的位置代理。评价反映归档样本迁移，不能据此估计全市未来行情。地铁距离基于2020既有网络，统计关联不等于地铁建设的因果收益。数据来源、坐标假设与许可边界见[数据说明](reports/dataset/数据集报告.md)和[第三方说明](THIRD_PARTY_NOTICES.md)。

展示按原课件的10分钟正文加3分钟问答、报告4页双栏制作。提交前填写真实成员、学号与分工，并在课程正式模板发放后适配。
''')

write(R/'code/requirements.txt','''
numpy
pandas
pyarrow
geopandas
shapely
pyproj
scipy
scikit-learn
xgboost
statsmodels
joblib
shap
requests
matplotlib
reportlab
pypdf
pymupdf
''')
print('Reports and evidence facts written',facts)
