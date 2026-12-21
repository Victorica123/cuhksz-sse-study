"""Embed a source PDF figure as vector page content in ReportLab output using pypdf."""
from pathlib import Path
from io import BytesIO
from reportlab.platypus import Flowable,Image
from pypdf import PdfReader,PdfWriter,Transformation

class VectorFigure(Flowable):
    def __init__(self,path,max_width,max_height,placements):
        super().__init__();self.path=Path(path);self.placements=placements
        box=PdfReader(self.path).pages[0].mediabox
        self.source_w=float(box.width);self.source_h=float(box.height)
        scale=min(max_width/self.source_w,max_height/self.source_h)
        self.width=self.source_w*scale;self.height=self.source_h*scale;self.hAlign='CENTER'
    def draw(self):
        x,y=self.canv.absolutePosition(0,0)
        self.placements.append({'page':self.canv.getPageNumber()-1,'path':str(self.path),'x':x,'y':y,'scale':self.width/self.source_w})

def figure(path,max_width,max_height,placements):
    path=Path(path);vector=path.with_suffix('.pdf')
    if vector.exists():return VectorFigure(vector,max_width,max_height,placements)
    im=Image(str(path));ratio=min(max_width/im.imageWidth,max_height/im.imageHeight);im.drawWidth=im.imageWidth*ratio;im.drawHeight=im.imageHeight*ratio
    return im

def apply_vectors(pdf,placements):
    if not placements:return
    pdf=Path(pdf);reader=PdfReader(BytesIO(pdf.read_bytes()));cache={}
    for item in placements:
        path=item['path']
        if path not in cache:cache[path]=PdfReader(BytesIO(Path(path).read_bytes()))
        transform=Transformation().scale(item['scale']).translate(item['x'],item['y'])
        reader.pages[item['page']].merge_transformed_page(cache[path].pages[0],transform,over=True,expand=False)
    writer=PdfWriter();writer.append(reader)
    for page in writer.pages:page.compress_content_streams()
    # Old embedded metadata and the explicit figure text/resources remain intact.
    if reader.metadata:writer.add_metadata({str(k):str(v) for k,v in reader.metadata.items() if v is not None})
    temp=pdf.with_suffix('.vector-tmp.pdf')
    with temp.open('wb') as f:writer.write(f)
    temp.replace(pdf)
