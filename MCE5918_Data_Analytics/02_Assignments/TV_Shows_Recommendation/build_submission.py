"""Export the executed notebook and the short report, then package the three files."""
from pathlib import Path
from io import BytesIO
from html import escape
import base64
import json
import sys
import zipfile
import nbformat
import matplotlib
matplotlib.use('Agg')
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Preformatted, Image, Spacer, PageBreak, Table, TableStyle, KeepTogether
from nbconvert import HTMLExporter

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent
WORK = ROOT/'student'
OUT = ROOT/'submission'/'226010036_assignment'
OUT.mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont('Body','C:/Windows/Fonts/calibri.ttf'))
pdfmetrics.registerFont(TTFont('Bold','C:/Windows/Fonts/calibrib.ttf'))
pdfmetrics.registerFont(TTFont('Mono','C:/Windows/Fonts/consola.ttf'))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold')
styles={
 'title':ParagraphStyle('title',fontName='Bold',fontSize=17,leading=21,spaceAfter=12),
 'head':ParagraphStyle('head',fontName='Bold',fontSize=12,leading=16,spaceBefore=9,spaceAfter=6),
 'body':ParagraphStyle('body',fontName='Body',fontSize=10.5,leading=14,spaceAfter=7),
 'small':ParagraphStyle('small',fontName='Body',fontSize=9.5,leading=12,spaceAfter=6),
 'code':ParagraphStyle('code',fontName='Mono',fontSize=7.7,leading=10,backColor=colors.HexColor('#f3f3f3'),borderPadding=5,spaceBefore=5,spaceAfter=8),
 'output':ParagraphStyle('output',fontName='Mono',fontSize=8,leading=10.5,spaceAfter=8),
}
def p(s,kind='body'):return Paragraph(s,styles[kind])
def image_flow(buf,max_width=490,max_height=340,dpi=None):
 im=PILImage.open(buf);w,h=im.size
 scale=min(max_width/w,max_height/h,1 if dpi is None else 72/dpi)
 buf.seek(0)
 return Image(buf,width=w*scale,height=h*scale)
def equation(latex):
 buf=BytesIO()
 math_to_image('$'+latex+'$',buf,prop=FontProperties(size=12),dpi=300,format='png')
 buf.seek(0);f=image_flow(buf,dpi=300);f.hAlign='LEFT';f.spaceBefore=3;f.spaceAfter=8
 return f
def footer(c,doc):
 c.setFont('Body',8)
 c.drawString(45,23,'MCE5918 | Luo Xi | 226010036')
 c.drawRightString(A4[0]-45,23,str(doc.page))
def doc(path,story,title):
 SimpleDocTemplate(str(path),pagesize=A4,rightMargin=45,leftMargin=45,
                   topMargin=40,bottomMargin=40,title=title,author='Luo Xi').build(
                       story,onFirstPage=footer,onLaterPages=footer)

def export_notebook():
 nb=nbformat.read(WORK/'TVShowsRecommendation.ipynb',as_version=4)
 code_cells=[c for c in nb.cells if c.cell_type=='code']
 assert all(c.execution_count is not None for c in code_cells)
 assert not any(o.output_type=='error' for c in code_cells for o in c.outputs)
 story=[p('TV Shows Recommendation - Executed Notebook','title')]
 for cell in nb.cells:
  if cell.cell_type=='markdown':
   for line in cell.source.splitlines():
    if not line:continue
    kind='head' if line.startswith('#') else 'body'
    story.append(p(escape(line.lstrip('# ')),kind))
  else:
   story.append(p(f'In [{cell.execution_count}]','small'))
   story.append(Preformatted(cell.source,styles['code'],maxLineLength=100))
   for out in cell.outputs:
    if out.output_type=='stream':
     story.append(Preformatted(out.text.rstrip(),styles['output'],maxLineLength=100))
    elif out.output_type in ('display_data','execute_result'):
     if 'image/png' in out.data:
      story.append(image_flow(BytesIO(base64.b64decode(out.data['image/png']))))
      story.append(Spacer(1,8))
     elif 'text/plain' in out.data:
      story.append(Preformatted(out.data['text/plain'],styles['output'],maxLineLength=100))
 doc(OUT/'inline_submission.pdf',story,'MCE5918 executed notebook')
 html,_=HTMLExporter().from_notebook_node(nb)
 (WORK/'TVShowsRecommendation.html').write_text(html,encoding='utf-8')
 print('Exported every code cell and output from',len(code_cells),'executed cells.')

def report():
 results=json.loads((WORK/'results.json').read_text(encoding='utf-8'))
 story=[p('Assignment Report','title'),p('Name: Luo Xi &nbsp;&nbsp; ID: 226010036 &nbsp;&nbsp; Course: MCE5918'),
 p('Part 1: Cosine Similarity Matrix Derivation','head'),
 p('Let R be an m by n binary user-item matrix. The user degree is '
   'p<sub>i</sub>=Σ<sub>j</sub>R<sub>ij</sub> and the item degree is '
   'q<sub>j</sub>=Σ<sub>i</sub>R<sub>ij</sub>. I use P=diag(p) of size m by m '
   'and Q=diag(q) of size n by n. The m by n size printed for P in the template '
   'is a typo: a user-degree diagonal matrix must be m by m.'),
 p('<b>Item similarity.</b> The dot product of columns i and j is '
   '(R<super>T</super>R)<sub>ij</sub>. Since entries are binary, R<sub>ui</sub>²=R<sub>ui</sub>, '
   'so the norm of column i is √q<sub>i</sub>. Therefore'),
 equation(r'(S_I)_{ij}=\frac{\sum_u R_{ui}R_{uj}}{\sqrt{q_i}\sqrt{q_j}}'
          r'=\left(Q^{-1/2}R^TRQ^{-1/2}\right)_{ij}'),
 equation(r'S_I=Q^{-1/2}R^TRQ^{-1/2}\quad(n\times n).'),
 p('<b>User similarity.</b> Similarly, (RR<super>T</super>)<sub>ij</sub> counts '
   'the shows shared by users i and j. The norm of row i is √p<sub>i</sub>. Hence'),
 equation(r'(S_U)_{ij}=\frac{\sum_s R_{is}R_{js}}{\sqrt{p_i}\sqrt{p_j}}'
          r'=\left(P^{-1/2}RR^TP^{-1/2}\right)_{ij}'),
 equation(r'S_U=P^{-1/2}RR^TP^{-1/2}\quad(m\times m).'),
 p('<b>Why the normalization matters.</b> Multiplication by P<super>-1/2</super> '
   'normalizes each user row; multiplication by Q<super>-1/2</super> normalizes '
   'each item column. This prevents the raw number of shared watches from being '
   'the similarity by itself. These degree formulas rely on binary R; general '
   'ratings require squared L2 norms instead of simple sums.'),
 p('<b>Verification.</b> By Cauchy-Schwarz the normalized dot products lie in [0,1] '
   'because R is nonnegative. Both matrices are symmetric, and nonzero vectors '
   'have self-similarity 1. Two users with rows (1,1,0) and (1,0,1) share one show '
   'and both have norm √2, giving similarity 1/2. The notebook checks this example '
   'and the corresponding item matrix. For a zero-degree vector I set its inverse '
   'norm and similarities to zero; the cosine of a zero vector is otherwise undefined.'),
 PageBreak(),
 p('Part 2: Collaborative Filtering Matrix Derivation','head'),
 p('<b>User-user.</b> The score for item s is a sum over users: '
   'r<sub>us</sub>=Σ<sub>x</sub>(S<sub>U</sub>)<sub>ux</sub>R<sub>xs</sub>. '
   'This is exactly entry (u,s) of S<sub>U</sub>R, so'),
 equation(r'\Gamma_U=S_U R=P^{-1/2}RR^TP^{-1/2}R\quad(m\times n).'),
 p('<b>Item-item.</b> Here r<sub>us</sub>=Σ<sub>x</sub>R<sub>ux</sub>'
   '(S<sub>I</sub>)<sub>xs</sub>, the (u,s) entry of RS<sub>I</sub>. Therefore'),
 equation(r'\Gamma_I=RS_I=RQ^{-1/2}R^TRQ^{-1/2}\quad(m\times n).'),
 p('The second expression agrees with the hint. The two formulas place degree '
   'normalization differently, so they need not produce the same ranking. '
   'The assignment asks for sums, so I do not divide by a sum of similarities '
   'or restrict the calculation to a fixed number of neighbors.'),
 p('Results for Alex (user index 499)','head'),
 p('I set Alex\'s first 100 entries to zero before preprocessing and rank only '
   'show indices 0-99. The supplied data has 9,985 users, 563 shows and 758,878 '
   'watched entries (density 13.4994%). Alex has 98 observed watched shows.'),
 ]
 for key,title in [('user_user','User-user CF'),('item_item','Item-item CF')]:
  story.append(p(title,'head'))
  rows=[['Rank','Index','Show','Score']]
  for rank,(idx,score,name) in enumerate(results[key],1):
   rows.append([str(rank),str(idx),p(escape(name),'small'),f'{score:.6f}'])
  table=Table(rows,colWidths=[35,38,310,77],hAlign='LEFT')
  table.setStyle(TableStyle([('FONTNAME',(0,0),(-1,0),'Bold'),('FONTNAME',(0,1),(-1,-1),'Body'),
     ('FONTSIZE',(0,0),(-1,-1),9.5),('VALIGN',(0,0),(-1,-1),'TOP'),
     ('LINEBELOW',(0,0),(-1,0),.5,colors.black),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
  story.append(table)
 story += [p('The highest candidate scores are 908.480053 and 31.364702, '
   'which pass the required &gt;900 and &gt;31 checks. Four shows occur in both '
   'Top-5 lists. Two and a Half Men is unique to user-user, while Access Hollywood '
   'is unique to item-item. The two middle shows also exchange positions.'),
 PageBreak(),
 p('Part 3: Implementation and Analysis','head'),
 p('<b>Implementation.</b> I used the starter classes and NumPy matrix products. '
   'similarity_computation.py builds P and Q and computes normalized dot products. '
   'tv_recommendation.py multiplies similarities by the interaction matrix and '
   'sorts the first 100 candidates by decreasing score, breaking ties by smaller '
   'index. evaluation_metrics.py compares the Top-5 sets, draws the scores on '
   'separate scales, and performs the two required threshold checks.'),
 p('<b>Memory.</b> P and Q are stored as SciPy sparse diagonal matrices. '
   'The full user similarity matrix has 99,700,225 entries, about 798 MB in float64. '
   'For Alex I calculate just row 499 of that matrix, then multiply it by R. '
   'This is an exact row of the same formula, not an approximation. The full-matrix '
   'method is also implemented and checked on a small matrix. The item similarity '
   'matrix has only 563 by 563 entries (about 2.54 MB), so I compute it directly. '
   'R itself is a manageable dense float64 array, about 45 MB.'),
 p('<b>Numerical details.</b> Calculations use floating-point values. Inverse square '
   'roots are evaluated only for positive degrees. The actual supplied dataset '
   'has no zero-degree users or items, but the notebook also checks a zero row. '
   'Alex\'s hidden values stay zero throughout similarity computation. Including '
   'Alex\'s self-similarity does not add to a hidden-item score because Alex\'s '
   'entry for that item is zero.'),
 p('<b>What the formulas explain.</b> User-user CF asks which other users have '
   'similar viewing patterns and adds their contributions. Item-item CF starts '
   'from Alex\'s observed shows and accumulates item similarities. The difference '
   'in normalization explains the slightly different rankings. Both methods '
   'recommend FOX 28 News at 10pm first, indicating agreement for this user. '
   'However, the much larger user-user raw score does not mean that it is more '
   'accurate: one method sums over users and the other over watched items.'),
 p('<b>Evaluation limitation.</b> Alex\'s first 100 entries are already all zero '
   'in the supplied file. I cannot recover their original labels. Therefore I '
   'report the requested recommendations, Top-5 overlap and sanity checks '
   'without claiming precision, recall or prediction accuracy. A fair quality '
   'comparison would require a separately labeled holdout. The threshold checks '
   'confirm the expected score scale, rather than recommendation accuracy.'),
 p('Part 4: Extra Credit (optional)','head'),
 p('I did not add an alternative recommender. I focused on the two required '
   'cosine methods, their derivations, and reproducible outputs. Computing a '
   'selected user row saves memory while keeping the required formula unchanged.'),
 p('Files and reproduction','head'),
 p('The notebook contains all executed outputs. To reproduce it, install '
   'requirements.txt, open TVShowsRecommendation.ipynb from the student folder '
   'and run all cells with the provided data directory. The submission package '
   'contains inline_submission.pdf, code_submission.zip, and '
   '226010036_report.pdf.','small')]
 doc(OUT/'226010036_report.pdf',story,'MCE5918 assignment report - 226010036')

def package():
 code_files=['similarity_computation.py','tv_recommendation.py','evaluation_metrics.py',
             'TVShowsRecommendation.ipynb','requirements.txt']
 with zipfile.ZipFile(OUT/'code_submission.zip','w',zipfile.ZIP_DEFLATED) as z:
  for name in code_files:z.write(WORK/name,name)
 with zipfile.ZipFile(ROOT/'submission'/'226010036_assignment.zip','w',zipfile.ZIP_DEFLATED) as z:
  for file in sorted(OUT.iterdir()):z.write(file,OUT.name+'/'+file.name)
 print('Submission:',ROOT/'submission'/'226010036_assignment.zip')

if __name__=='__main__':
 export_notebook();report();package()
