"""Build the concise course proposal and one-page result template from Markdown."""
from pathlib import Path
from html import escape as html_escape
from xml.sax.saxutils import escape
import hashlib
import json
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
W, H = A4
M = 48
WIDTH = W - 2 * M
INK, ACCENT = colors.HexColor('#202124'), colors.HexColor('#253b52')
BLACK = colors.black
PALE, LINE = colors.HexColor('#f2f5f8'), colors.HexColor('#d9d9d9')
MUTED = colors.HexColor('#60656b')


def parse(source):
    lines = source.splitlines()
    result, i = [], 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
        elif s == '<!-- page-break -->':
            result.append(('page', '')); i += 1
        elif s.startswith('```'):
            value = []; i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                value.append(lines[i]); i += 1
            result.append(('code', '\n'.join(value))); i += 1
        elif s.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row = [v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', v) for v in row):
                    rows.append(row)
                i += 1
            result.append(('table', rows))
        elif s.startswith('#'):
            h, value = s.split(' ', 1)
            result.append(('h' + str(len(h)), value)); i += 1
        elif s.startswith('- ') or re.match(r'^\d+\. ', s):
            result.append(('li', s)); i += 1
        else:
            value = [s]; i += 1
            while i < len(lines) and lines[i].strip():
                value.append(lines[i].strip()); i += 1
            result.append(('p', ' '.join(value)))
    return result


def inline(text, pdf=True):
    text = escape(text) if pdf else html_escape(text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
    if pdf:
        text = re.sub(r'`([^`]+)`', r'<font color="#202124">\1</font>', text)
        text = re.sub(r'\[([^]]+)\]\((https://[^)]+)\)', r'<link href="\2" color="#253b52"><u>\1</u></link>', text)
    else:
        text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
        text = re.sub(r'\[([^]]+)\]\((https://[^)]+)\)', r'<a href="\2">\1</a>', text)
    return text


def para(value, kind='p', header=False, align=TA_LEFT):
    settings = dict(fontName='ZH', fontSize=11, leading=18, textColor=INK,
                    wordWrap='CJK', splitLongWords=True, alignment=align)
    if kind == 'h1':
        settings.update(fontName='ZH-Bold', fontSize=21, leading=29, textColor=BLACK)
    elif kind == 'h2':
        settings.update(fontName='ZH-Bold', fontSize=16, leading=24, textColor=BLACK)
    elif kind == 'h3':
        settings.update(fontName='ZH-Bold', fontSize=11.6, leading=19, textColor=BLACK)
    elif kind == 'form_heading':
        settings.update(fontName='ZH-Bold', fontSize=13.5, leading=21, textColor=BLACK)
    elif kind == 'code':
        settings.update(fontSize=10, leading=17)
        value = '<br/>'.join(escape(s.strip()) for s in value.splitlines())
    elif kind == 'meta':
        settings.update(fontSize=9.1, leading=14, textColor=BLACK)
    elif kind == 'reference':
        settings.update(fontSize=9, leading=14.5, textColor=MUTED)
    elif kind == 'cell':
        settings.update(fontName='ZH-Bold' if header else 'ZH', fontSize=9.4, leading=15,
                        textColor=colors.white if header else INK)
    return Paragraph(value if kind == 'code' else inline(value), ParagraphStyle(kind, **settings))


def make_table(rows):
    n = len(rows[0])
    fractions = {2: [.36, .64], 3: [.32, .34, .34], 4: [.25, .17, .18, .40],
                 5: [.14, .20, .23, .23, .20], 6: [.22, .14, .14, .18, .18, .14]}[n]
    if rows[0][0] == '版本':
        fractions = [.25, .17, .18, .40]
    elif rows[0][0] == '成员':
        fractions = [.17, .38, .45]
    elif rows[0][0] == '阶段':
        fractions = [.17, .49, .34]
    def alignment(col):
        numeric = n == 6 and col > 0
        numeric |= rows[0][0] == '版本' and col in (1, 2)
        numeric |= rows[0][0] == '隐藏层宽度H'
        return TA_CENTER if numeric else TA_LEFT
    t = Table([[para(cell, 'cell', i == 0, alignment(j)) for j, cell in enumerate(row)] for i, row in enumerate(rows)],
              colWidths=[WIDTH * f for f in fractions], hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ACCENT),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('GRID', (0, 0), (-1, -1), .45, LINE),
    ]))
    return t


def draw_workflow(c, y, value):
    names = [part.strip() for part in value.split('→')]
    width = WIDTH / len(names)
    for i, name in enumerate(names):
        cx = M + width * (i + .5)
        c.setFillColor(BLACK); c.setFont('ZH-Bold', 10)
        c.drawCentredString(cx, y-16, name)
        c.setFont('ZH', 8.5); c.setFillColor(MUTED)
        c.drawCentredString(cx, y-33, ['A 模型训练', 'B 量化评估', 'C 板端部署'][i])
        if i < len(names)-1:
            x = M + width * (i+1)
            c.setStrokeColor(ACCENT); c.setLineWidth(.7)
            c.line(x-9, y-13, x+9, y-13)
            c.line(x+9, y-13, x+5, y-10)
            c.line(x+9, y-13, x+5, y-16)
    return y-49


def build_pdf(blocks, destination, total):
    destination.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(destination), pagesize=A4, pageCompression=1)
    c.setTitle('CIE6053 MNIST模型轻量化与STM32部署')
    c.setAuthor('CIE6053 Course Project')
    pages, current = [], []
    for kind, value in blocks:
        if kind == 'page':
            pages.append(current); current = []
        else:
            current.append((kind, value))
    pages.append(current)
    assert len(pages) == total
    bounds = []
    for number, page in enumerate(pages, 1):
        y = H-48
        for kind, value in page:
            if kind == 'h3':
                y -= 5
            if kind == 'h2':
                key = f'chapter-{number}'
                c.bookmarkPage(key); c.addOutlineEntry(value, key, level=0)
            if kind == 'table':
                obj = make_table(value)
            elif kind == 'code':
                y = draw_workflow(c, y, value)
                continue
            else:
                style = 'meta' if kind == 'p' and value.startswith('CIE6053') else kind
                if kind == 'p' and value.startswith('资料依据：'):
                    style = 'reference'
                if total == 1 and kind == 'h2':
                    style = 'form_heading'
                obj = para(value, style)
            _, height = obj.wrap(WIDTH, H)
            if y-height < 55:
                raise ValueError(f'Page {number} overflow by {55-(y-height):.1f}pt at {str(value)[:80]}')
            obj.drawOn(c, M, y-height)
            after = {'h1': 8, 'h2': 13, 'h3': 6, 'table': 11}.get(kind, 9)
            y -= height + (9 if total == 1 and kind == 'h2' else after)
        bounds.append(round(y, 2))
        c.setFont('ZH', 8); c.setFillColor(BLACK)
        c.drawString(M, 27, 'CIE6053  课程项目方案' if total == 4 else 'CIE6053  结果摘要填写页')
        c.setFont('Helvetica', 8)
        c.drawRightString(W-M, 27, f'{number:02d} / {total:02d}')
        c.showPage()
    c.save()
    return bounds


def build_html(blocks, destination):
    result, links, number = [], [], 0
    for kind, value in blocks:
        if kind == 'page': result.append('<hr>')
        elif kind == 'code': result.append('<pre>'+html_escape(value)+'</pre>')
        elif kind == 'table':
            rows = []
            for i, row in enumerate(value):
                tag = 'th' if i == 0 else 'td'
                rows.append('<tr>'+''.join(f'<{tag}>{inline(cell,False)}</{tag}>' for cell in row)+'</tr>')
            result.append('<div class="table"><table>'+''.join(rows)+'</table></div>')
        elif kind == 'h2':
            number += 1
            links.append(f'<a href="#s{number}">{html_escape(value)}</a>')
            result.append(f'<h2 id="s{number}">{html_escape(value)}</h2>')
        else:
            tag = 'p' if kind == 'li' else kind
            result.append(f'<{tag}>{inline(value,False)}</{tag}>')
    css = '''*{box-sizing:border-box}body{margin:0;background:#f4f5f7;color:#202124;font:17px/1.9 "Microsoft YaHei",sans-serif}main{max-width:960px;margin:30px auto;padding:48px 60px;background:white}h1,h2,h3{color:#000}h1{font-size:31px;line-height:1.5;margin:25px 0 8px}h2{font-size:25px;scroll-margin-top:20px;margin:28px 0 14px}h3{font-size:19px;margin:24px 0 9px}p{margin:12px 0}table{width:100%;border-collapse:collapse;font-size:14px;line-height:1.8;margin:16px 0}td,th{padding:12px 13px;border:1px solid #d9d9d9;vertical-align:middle;text-align:left}th{background:#253b52;color:white}tr:nth-child(odd) td{background:#f2f5f8}.table{overflow:auto}code{font-size:.9em;overflow-wrap:anywhere;color:#202124}pre{margin:20px 0;white-space:pre-wrap;font:16px/1.9 "Microsoft YaHei",sans-serif}a{color:#253b52;text-underline-offset:4px}nav{display:flex;flex-wrap:wrap;gap:7px 20px;font-size:13px;margin-bottom:24px}hr{border:0;height:20px;margin:20px 0}@media(max-width:700px){main{margin:0;padding:22px 18px}body{font-size:16px}td,th{font-size:12px;padding:8px}h1{font-size:25px}}'''
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CIE6053 MNIST项目方案</title><style>'+css+'</style><main><nav>'+''.join(links)+'</nav>'+''.join(result)+'</main></html>', encoding='utf-8')


def main():
    for name, filename in [('ZH', 'msyh.ttc'), ('ZH-Bold', 'msyhbd.ttc')]:
        pdfmetrics.registerFont(TTFont(name, f'C:/Windows/Fonts/{filename}', subfontIndex=0))
    pdfmetrics.registerFontFamily('ZH', normal='ZH', bold='ZH-Bold')
    proposal = ROOT/'CIE6053_Project_Proposal.md'
    source = proposal.read_text('utf-8')
    theory = [{'hidden': h, 'parameters': 784*h+h+10*h+10, 'macs_per_image': 784*h+10*h} for h in (128, 32)]
    for row in theory:
        for key in ('parameters', 'macs_per_image'):
            assert f'{row[key]:,}' in source
    rows = []
    for name, stem, total in [('CIE6053_Project_Proposal.md', 'CIE6053_MNIST_Project_Proposal', 4),
                               ('CIE6053_Result_Template.md', 'CIE6053_MNIST_Result_Template', 1)]:
        path = ROOT/name
        blocks = parse(path.read_text('utf-8'))
        pdf_path = ROOT/'output/pdf'/f'{stem}.pdf'
        bottom = build_pdf(blocks, pdf_path, total)
        build_html(blocks, ROOT/'output/html'/f'{stem}.html')
        rows.append({'document':name,'pages':total,'body_bottom_y':bottom,
                     'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    audit = {'date':'2026-11-10','kind':'planning documents, no trained-model or device measurements',
             'theoretical_costs':theory,'documents':rows}
    (ROOT/'output/document_check.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(audit,ensure_ascii=True))


if __name__ == '__main__':
    main()
