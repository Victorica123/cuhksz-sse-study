"""Create a concise Chinese project introduction for classmates."""
from pathlib import Path
import csv,json
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

R=Path(__file__).resolve().parents[1]
facts=json.loads((R/'artifacts/report_facts.json').read_text(encoding='utf-8'))
with (R/'artifacts/metrics.csv').open(encoding='utf-8-sig',newline='') as f:
    metrics={r['model']:r for r in csv.DictReader(f) if r['experiment']=='transfer' and r['subset']=='all_2023'}

title='北京整租挂牌租金项目介绍'
intro='本项目聚焦北京整租房源，研究房屋属性和城市区位与挂牌租金的关系，并检验模型在不同年份标记样本间的预测能力，为理解住房价格与交通邻近性的关系提供样本证据。'
questions='研究围绕三个问题展开：租金在北京不同区域如何分布；控制面积、装修等房屋属性后，靠近既有地铁是否仍与更高单价相关；用2022年标记样本训练的模型，在2023年标记样本上表现如何。'
data='项目整合三类独立来源：2022与2023年标记的公开整租房源归档、北京行政区边界，以及340个2020年既有地铁站点。原始房源8503条，去除882条同年完全重复记录后保留7621条，其中2022年3437条、2023年4184条。'
method='以单位面积月租为目标，构造面积、装修、朝向、电梯、楼层、行政区和距地铁等特征。采用特征价格回归分析条件关联，以Ridge和XGBoost进行预测对比；2022年使用空间分组验证并排除100米内邻近训练点，2023年进一步区分既见和未见位置，减少重复位置对评价的影响。'
result=f'XGBoost在2023样本上的R²为{facts["XGB_R2"]:.3f}，平均绝对误差为{facts["XGB_MAE"]:.2f}元/㎡/月，RMSE较Ridge降低{facts["relative_RMSE_reduction_pct"]:.2f}%。控制可观测条件后，距既有地铁0.5公里的房源相对1.5公里房源，单价约高{facts["metro_500m_vs_1500m_association_pct"]:.1f}%；这一结果是统计关联。移除地铁特征后预测误差只小幅增加，表明整体区位的信息量更突出。'
limits='项目已产出清洗数据、可复现代码、空间图表、完整报告、四页双栏正文和10分钟展示。2023样本月租最高仅8000元，两年样本价格覆盖不同，且地铁指标采用2020既有网络。结论适用于归档挂牌样本，不能直接解释为地铁建设的因果影响或北京全市年度租金涨跌。'

doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.top_margin=Cm(1.8);sec.bottom_margin=Cm(1.8);sec.left_margin=Cm(2);sec.right_margin=Cm(2)
for name in ['Normal','Title','Subtitle','Heading 1']:
    st=doc.styles[name];st.font.name='Calibri';st.font.color.rgb=RGBColor(0,0,0)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'宋体' if name=='Normal' else '微软雅黑')
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:ascii'),'Calibri')
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:hAnsi'),'Calibri')
    fonts=st.element.get_or_add_rPr().get_or_add_rFonts()
    for key in ['asciiTheme','eastAsiaTheme','hAnsiTheme','cstheme']:fonts.attrib.pop(qn('w:'+key),None)
    for border in st.element.xpath('./w:pPr/w:pBdr'):border.getparent().remove(border)
    for color in st.element.xpath('./w:rPr/w:color'):
        for k in ['themeColor','themeTint','themeShade']:color.attrib.pop(qn('w:'+k),None)
normal=doc.styles['Normal'];normal.font.size=Pt(10.5)
normal.paragraph_format.line_spacing=Pt(16)
normal.paragraph_format.space_after=Pt(5)
normal.paragraph_format.widow_control=True
doc.styles['Title'].font.size=Pt(21);doc.styles['Title'].font.bold=True
doc.styles['Title'].paragraph_format.space_after=Pt(6)
doc.styles['Subtitle'].font.size=Pt(9)
doc.styles['Subtitle'].font.italic=False
doc.styles['Subtitle'].paragraph_format.space_after=Pt(12)
head=doc.styles['Heading 1'];head.font.size=Pt(12);head.font.bold=True
head.paragraph_format.space_before=Pt(9);head.paragraph_format.space_after=Pt(4)
head.paragraph_format.keep_with_next=True
doc.add_paragraph(title,'Title')
doc.add_paragraph('Group43  数据分析课程项目  2026年11月2日','Subtitle')
doc.add_paragraph(intro)
for heading,paragraphs in [('研究问题',[questions]),('数据与方法',[data,method])]:
    doc.add_paragraph(heading,'Heading 1')
    for text in paragraphs:doc.add_paragraph(text)
doc.add_paragraph('主要结果','Heading 1')
table=doc.add_table(rows=1,cols=4)
table.alignment=WD_TABLE_ALIGNMENT.CENTER;table.autofit=False
widths=[5.2,4.6,3.4,3.8]
headers=['模型','RMSE 元/㎡/月','MAE 元/㎡/月','R²']
for i,h in enumerate(headers):table.rows[0].cells[i].text=h
for key,label in [('district_median','行政区中位数基线'),('ridge','Ridge回归'),('xgb','XGBoost')]:
    row=table.add_row().cells;m=metrics[key]
    for cell,text in zip(row,[label,f'{float(m["RMSE"]):.2f}',f'{float(m["MAE"]):.2f}',f'{float(m["R2"]):.3f}']):cell.text=text
for i,col in enumerate(table.columns):col.width=Cm(widths[i])
for ri,row in enumerate(table.rows):
    for ci,cell in enumerate(row.cells):
        cell.width=Cm(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        pr=cell._tc.get_or_add_tcPr()
        shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E9EFF3' if ri==0 else ('F6F8FA' if ri%2==0 else 'FFFFFF'));pr.append(shade)
        borders=OxmlElement('w:tcBorders')
        for edge in ['top','left','bottom','right']:
            el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');borders.append(el)
        pr.append(borders)
        margins=OxmlElement('w:tcMar')
        for edge,value in [('top',70),('bottom',70),('left',95),('right',95)]:
            el=OxmlElement('w:'+edge);el.set(qn('w:w'),str(value));el.set(qn('w:type'),'dxa');margins.append(el)
        pr.append(margins)
        for p in cell.paragraphs:
            p.paragraph_format.space_after=Pt(0);p.paragraph_format.line_spacing=Pt(13)
            p.alignment=WD_ALIGN_PARAGRAPH.LEFT if ci==0 else WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:run.font.size=Pt(9);run.font.bold=ri==0
    no_split=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(no_split)
repeat=OxmlElement('w:tblHeader');table.rows[0]._tr.get_or_add_trPr().append(repeat)
p=doc.add_paragraph('评价对象为同一批4184条2023年标记房源，指标均按单位面积月租计算。')
p.paragraph_format.space_before=Pt(4)
for run in p.runs:run.font.size=Pt(8.5)
doc.add_paragraph(result)
doc.add_paragraph('成果与局限','Heading 1')
doc.add_paragraph(limits)
doc.core_properties.title=title;doc.core_properties.author='Group43';doc.core_properties.subject='北京租房课程项目简要介绍'
doc.core_properties.keywords='北京 整租 挂牌租金 空间分析 地铁 XGBoost'
target=R/'reports/introduction/北京租房项目简要介绍.docx';target.parent.mkdir(parents=True,exist_ok=True);doc.save(target)
print(target)
