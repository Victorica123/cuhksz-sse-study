"""Render Chinese Markdown reports using embedded fonts and vector figures."""
from pathlib import Path
from html import escape
import re
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak,KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from pdf_vector_figure import figure,apply_vectors

R=Path(__file__).resolve().parents[1]; P=R/'reports'
pdfmetrics.registerFont(TTFont('CN','C:/Windows/Fonts/simhei.ttf'))
pdfmetrics.registerFontFamily('CN',normal='CN',bold='CN',italic='CN',boldItalic='CN')
W,H=A4; BW=W-88
ST={k:ParagraphStyle(k,fontName='CN',fontSize=size,leading=lead,spaceAfter=after,spaceBefore=before,
      wordWrap='CJK',textColor=colors.HexColor(color),keepWithNext=k in ['h','title']) for k,size,lead,after,before,color in [
      ('body',10,15,6,0,'#243c4a'),('h',15,22,9,15,'#145b74'),('cell',8.1,12,0,0,'#243c4a'),
      ('head',8.5,12,0,0,'#ffffff'),('title',28,40,20,0,'#123e54'),('subtitle',13,22,12,0,'#526879'),('caption',9,13,12,0,'#526879'),('ref',8.2,11,3,0,'#526879')]}
def inline(s):
    s=escape(s); s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s); s=re.sub(r'`([^`]+)`',r'\1',s)
    return s.replace('²','^2').replace('㎡','m2').replace('–','-').replace('—','-')
def para(s,k='body'): return Paragraph(inline(s),ST[k])
def footer(c,doc):
    c.saveState(); c.setFont('CN',8); c.setFillColor(colors.HexColor('#526879'))
    c.drawString(44,H-26,'北京整租挂牌租金 / Group43 / 2026-11-02')
    c.drawString(44,23,'公开归档样本的关联与回顾性迁移分析'); c.drawRightString(W-44,23,str(doc.page)); c.restoreState()
def render(source,target,title,subtitle):
    placements=[]; story=[Spacer(1,50),para(title,'title'),para(subtitle,'subtitle'),Spacer(1,18),
            para('7621 条整租归档记录 · 3 类数据来源 · 空间分组验证'),
            para('报告区分统计关联、样本迁移与城市总体结论。数据许可、采样机制和历史地铁代理的边界均保留。'),
            Spacer(1,25),para('CIE6006 / MCE5918 Data Analytics','subtitle'),para('Group43 · 2026年11月2日'),PageBreak()]
    lines=source.read_text(encoding='utf-8').splitlines(); i=next(j for j,l in enumerate(lines) if l.startswith('## '))
    while i<len(lines):
        s=lines[i].strip()
        if not s: i+=1; continue
        if s.startswith('## '): story.append(para(s[3:],'h')); i+=1; continue
        if s.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                vals=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch('[: -]+',v) for v in vals): rows.append(vals)
                i+=1
            n=len(rows[0]); widths=[BW/n]*n
            # Scientific metrics: leave more room for text labels than numbers.
            if n==6: widths=[BW*.25]+[BW*.15]*5
            if n==5: widths=[BW*.34,BW*.21,BW*.15,BW*.15,BW*.15]
            if n==2: widths=[BW*.31,BW*.69]
            t=Table([[para(v,'head' if j==0 else 'cell') for v in row] for j,row in enumerate(rows)],colWidths=widths,repeatRows=1)
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#145b74')),('VALIGN',(0,0),(-1,-1),'TOP'),
              ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#eef4f7'),colors.white]),('LEFTPADDING',(0,0),(-1,-1),5),
              ('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
            story.extend([t,Spacer(1,9)]); continue
        m=re.match(r'!\[(.*?)\]\((.*?)\)',s)
        if m:
            story.append(KeepTogether([figure(source.parent/m.group(2),BW,295,placements),para(m.group(1),'caption')]))
        elif re.match(r'^\[\d+\]',s) and re.search(r'https?://\S+',s):
            url=re.search(r'https?://\S+',s).group().rstrip('。')
            label=re.sub(r'：\s*。','：',s.replace(url,'')).rstrip(' 。')
            story.append(Paragraph(inline(label)+' <link href="'+escape(url,quote=True)+'" color="#145b74">来源链接</link>',ST['ref']))
        else: story.append(para(s))
        i+=1
    SimpleDocTemplate(str(target),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=48,bottomMargin=42,
                       title=title,author='Group43').build(story,onFirstPage=footer,onLaterPages=footer)
    apply_vectors(target,placements); print(target)

if __name__=='__main__':
    render(P/'project/项目完整报告.md',P/'project/北京租房_完整项目报告.pdf','北京整租挂牌租金\n空间差异与跨年样本迁移','完整项目报告与实证补充')
    render(P/'dataset/数据集报告.md',P/'dataset/北京租房_数据集报告.pdf','北京整租挂牌数据集','来源、清洗、字段、划分与质量边界')
