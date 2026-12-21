import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';

const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const SKILL=process.env.PRESENTATION_SKILL_DIR || 'C:/Users/123/.codex/plugins/cache/openai-primary-runtime/presentations/26.1026.10807/skills/presentations';
const PYTHON=process.env.PRESENTATION_PYTHON || 'C:/Users/123/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe';
process.env.RUNTIME_NODE_MODULES ||= 'C:/Users/123/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
const tmp=path.join(ROOT,'tmp/builds/slides'); await fs.mkdir(tmp,{recursive:true});
process.chdir(tmp);
const out=path.join(ROOT,'reports/presentation'); await fs.mkdir(out,{recursive:true});
const f=JSON.parse(await fs.readFile(path.join(ROOT,'artifacts/report_facts.json'),'utf8'));
const font='Microsoft YaHei';
const p=Presentation.create({slideSize:{width:1280,height:720}});
p.theme.defaultFont=font;
const ink='#163b50',teal='#297e91',orange='#c87942',muted='#526a7a',paper='#f8fafb';

function text(s,t,x,y,w,h,size=30,color=ink,bold=false){
 const sh=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 sh.text=t; sh.text.style={typeface:font,fontSize:size,color,bold}; return sh;
}
function slide(title,notes){
 const s=p.slides.add();s.background.fill=paper;
 text(s,title,65,45,1150,100,43,ink,true);
 text(s,`Group43    北京整租挂牌租金    ${p.slides.items.length}`,65,672,1120,28,17,muted);
 s.speakerNotes.text=notes; return s;
}
function lines(s,arr,x=70,y=190,w=1120,gap=88,size=29){arr.forEach((t,i)=>text(s,t,x,y+i*gap,w,70,size));}
function chart(s,categories,values,{x=80,y=190,w=730,h=415,title='RMSE（元/㎡/月）',color=teal,horizontal=false,decimals='0.00'}={}){
 const c=s.charts.add('bar',{position:{left:x,top:y,width:w,height:h},categories,
  series:[{name:title,values,fill:color}],hasLegend:false,
  barOptions:{direction:horizontal?'bar':'column',grouping:'clustered',gapWidth:80},
  dataLabels:{showValue:true,position:'outEnd',numberFormatCode:decimals,numberFormatSourceLinked:false,textStyle:{fontSize:22,fill:ink}},
  xAxis:{textStyle:{fontSize:22,fill:ink},majorGridlines:null},
  yAxis:{title:{text:title,textStyle:{fontSize:20,fill:muted}},numberFormatCode:decimals,
    textStyle:{fontSize:20,fill:ink},majorGridlines:{fill:'#dfe7eb',width:1}},
  chartFill:'none',chartLine:{fill:'none',width:0},plotAreaFill:'none',plotAreaLine:{fill:'none',width:0}});
 applyPresentationChartFont(c,{fontFamily:font}); return c;
}

let s=slide('北京整租挂牌租金', '20秒。研究北京整租挂牌样本的空间差异、既有地铁邻近性关联与跨年样本迁移。结论限于公开归档样本。课程：CIE6006/MCE5918；日期2026-11-02。');
text(s,'空间差异、既有地铁邻近性关联\n与跨年样本迁移',70,225,1090,180,47,ink,true);
text(s,'2022 / 2023 年份标记归档    10 分钟课程展示',74,475,1090,55,27,muted);

s=slide('多源数据与7621条有效记录','55秒。房源来自此前下载的Kaggle归档，当前链接404，未重新爬取链家。8503条原始记录去除882条同年完全重复，2022=3437，2023=4184。地铁源为Jiang等2020站点表，340站，固定版本，不是完整2022/2023网络。来源：https://www.kaggle.com/datasets/lumoscheng/beijing-rent-dataset ; https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json ; https://github.com/Jzjsnow/navi-complexity 。图据artifacts与reports/figures/spatial_rent.pdf。');
lines(s,['房源归档：8503条原始记录','同年完全重复：删除882条','独立区界 + 340个既有站点','直线距离代理，保留时点限制'],65,190,545,95,27);
const im=await fs.readFile(path.join(ROOT,'reports/figures/spatial_rent.png'));
s.images.add({blob:im.buffer.slice(im.byteOffset,im.byteOffset+im.byteLength),contentType:'image/png',alt:'北京整租挂牌样本空间分布，非全城覆盖',fit:'contain',position:{left:630,top:165,width:590,height:440}});

s=slide('两份样本的价格覆盖不同','55秒。2023月租最高8000元，2022最高70000元，2022约22%超过8000。源采样机制未核实。因此均值变化不能解释为北京市场租金跌幅。文件名年份不能证实严格前瞻预测。来源：data/raw/rent.zip，artifacts/year_summary.csv。');
chart(s,['2022','2023'],[70000,8000],{title:'观察到的最高月租（元）',color:orange,decimals:'0'});
lines(s,['2022：22%记录高于8000元','2023：最高月租仅8000元','采用跨样本迁移评估'],850,220,350,110,26);

s=slide('空间验证与跨样本迁移','60秒。2022按固定2km格四折，排除训练中距验证点100m内记录。所有预处理只在训练折拟合。2023只评价，无调参。位置代理用经纬度5位小数，58.6%的2023行见于2022。因此报告未见位置和距训练位置超过100米的子集。11项输入均不含月租、原单价、价格派生字段、ID或年份。来源：artifacts/protocol.json、data/processed/model_table.parquet。分组方法：https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html 。');
lines(s,['2022年：2公里空间格四折，增加100米邻近排除','训练折内拟合编码、填补与缩放','2023年：固定模型迁移，区分既见与未见位置','11项结构与区位特征，排除全部价格信息','中位数、Ridge与XGBoost使用预设参数'],70,170,1130,83,30);

s=slide('距既有地铁更远与较低单价相关',`65秒。模型控制面积、装修、朝向、电梯、燃气、楼层、供暖、区与年份。地铁变量是log(1+公里)，合并系数-0.1455，1km空间聚类95%CI[-0.1768,-0.1142]。比较0.5与1.5公里，前者对应约${f.metro_500m_vs_1500m_association_pct.toFixed(1)}%较高单价的关联，CI约6.0%至9.5%。不能解释为建地铁导致涨租。来源：artifacts/coefficients.csv；聚类标准误：https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html 。`);
chart(s,['2022','2023','合并','可比价格'],[-.170344,-.126516,-.1455,-.129883],{title:'地铁距离变换项系数',w:740,decimals:'0.000'});
text(s,'0.5公里 vs 1.5公里',850,210,350,75,28,muted);
text(s,'约7.7%',850,300,350,90,57,teal,true);
text(s,'较高单价的条件关联\n95%区间：6.0%至9.5%\n不作交通建设因果解释',850,410,350,175,26);

s=slide('XGBoost在2023样本上超过基线','70秒。相同4184条记录，XGB RMSE16.853、MAE12.235、R²0.7359，Ridge RMSE19.458，分区中位数24.456，全局34.492。相对Ridge RMSE降低13.39%。未见位置1732条，R²0.729，RMSE17.66。来源：artifacts/metrics.csv；XGBoost算法：https://arxiv.org/abs/1603.02754 。');
chart(s,['全局中位数','分区中位数','Ridge','XGBoost'],[34.492371,24.456033,19.458097,16.853299]);
text(s,'R² = 0.736',860,210,340,70,40,teal,true);
text(s,'MAE = 12.24',860,315,340,60,32);
text(s,'未见位置 R² = 0.729',860,425,340,75,28);
text(s,'误差单位：元/㎡/月',860,545,340,60,23,muted);

s=slide('区位整体的预测信息更强','55秒。去掉地铁RMSE16.959，比完整模型16.853略差，加入地铁只改善约0.62%。同时去掉地铁、中心距离和行政区后RMSE23.304。统计显著不等于新增预测信息大，相关特征可相互替代。消融同训练/测试行、同XGB参数。来源：artifacts/metrics.csv。');
chart(s,['完整特征','移除地铁','仅结构特征'],[16.853299,16.959138,23.304485],{w:760});
lines(s,['地铁增量改善约0.62%','整体区位信息更充分','分别解读关联与预测增益'],870,240,330,110,26);

s=slide('空间残差与推断边界','约60秒。合并回归adjusted R²0.752，但残差8近邻Moran I0.174，499次置换p0.002；存在异方差及非正态，故使用空间聚类协方差。部分区虚拟变量VIF最大7.18，不伪称全部小于5。聚类并不能控制所有跨格相关或未观测小区品质，因此p值按模型假设解读。来源：artifacts/ols_diagnostics.csv、vif.csv、residual_moran.json。');
lines(s,['合并回归调整R²：0.752','8近邻残差 Moran I：0.174，置换p=0.002','部分区虚拟变量 VIF：最高7.18','空间聚类区间仍依赖误差与组间假设'],70,190,1120,105,32);

s=slide('可比价格区间敏感性','约60秒。将2022训练限制为月租<=8000，XGB在同一2023样本RMSE14.663，Ridge15.274。该限制按已观察目标定义，只是价格支持诊断，不能作为部署前规则，也不是替换主结果的理由。坐标替代敏感性RMSE16.867；435条区名会变，整体分数接近不能认证个体位置准确。来源：artifacts/metrics.csv、data_audit.json。');
chart(s,['主实验','2022月租≤8000','坐标替代'],[16.853299,14.662622,16.867113],{w:760});
lines(s,['同一2023测试样本','价格限制按目标定义','只作事后敏感性诊断'],870,230,330,110,28);

s=slide('数据溯源与复现','约60秒。三类原始源、固定站点commit和SHA256均保留，源ZIP不改写。流程可离线从归档重建清洗表与全部结果，环境锁定。原Kaggle来源当前404，数据采集及授权仍待进一步核验。报告四页双栏正文、中文补充和逐页讲稿齐全。最终成员信息与课程公告/模板仍需核对。来源：https://github.com/Jzjsnow/navi-complexity ，本地data/raw/manifest.csv、README.md、THIRD_PARTY_NOTICES.md。');
lines(s,['原始ZIP、版本和SHA256清单保留','逐行划分、预测、系数、SHAP与敏感性落盘','从归档离线复现，无需旧深圳项目','公开发布前核实原始数据许可','提交前核对最新课程模板与成员信息'],70,175,1120,87,30);

s=slide('结论与后续工作','40秒。可以得到样本内区位关联和可复现的迁移预测。不能据此推断北京总体年涨跌、租户福利或交通投资收益。优先找回采样说明，再使用明确开通日期及坐标系的历史地铁站，最后收集带ID/挂牌日期的真实新样本。全11页正文合计10分钟，问答另留3分钟。');
lines(s,['房屋结构与区位可以解释样本内价格差异','既有地铁邻近性有关联，新增预测信息较小','采样机制、重复位置与空间残差限制外推','优先补采集说明、历史站点和带日期的新挂牌'],70,195,1120,110,32);


for(let i=0;i<p.slides.items.length;i++){
 const blob=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(tmp,`slide-${i+1}.png`),new Uint8Array(await blob.arrayBuffer()));
}
const candidate=path.join(tmp,'candidate.pptx');await(await PresentationFile.exportPptx(p)).save(candidate);
const result=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:path.join(out,'Group43_BeijingRent.pptx'),
 pythonExecutable:PYTHON,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
 explicitTotalSlideCount:11,requiredNativeChartOwnerSlides:[3,5,6,7,9],requiredNativeTableOwnerSlides:[],
 fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,materializeLiteralChartWorkbooks:true,
 receiptPath:path.join(tmp,`validation-${Date.now()}.json`)});
console.log(JSON.stringify(result));
