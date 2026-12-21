from pathlib import Path
import json
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted, Image, PageBreak, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from xml.sax.saxutils import escape

root=Path(__file__).resolve().parent
results=json.loads((root/'results.json').read_text())
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyHW',fontName='Times-Roman',fontSize=11.5,leading=15,spaceAfter=7))
styles.add(ParagraphStyle(name='HeadHW',fontName='Times-Bold',fontSize=14,leading=18,spaceBefore=8,spaceAfter=7))
styles.add(ParagraphStyle(name='CodeHW',fontName='Courier',fontSize=10.5,leading=13,spaceAfter=7))
styles.add(ParagraphStyle(name='TitleHW',fontName='Times-Bold',fontSize=18,leading=22,alignment=TA_CENTER,spaceAfter=12))
story=[]
def p(t):story.append(Paragraph(t,styles['BodyHW']))
def h(t):story.append(Paragraph(t,styles['HeadHW']))
def code(t):story.append(KeepTogether(Preformatted(t,styles['CodeHW'])))
def table(rows,widths):
    data=[[Paragraph(str(x),styles['BodyHW']) for x in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9eff5')),('GRID',(0,0),(-1,-1),.5,colors.HexColor('#bfc8d1')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));story.append(t);story.append(Spacer(1,8))
story.append(Paragraph('MCE 5901 Homework 4',styles['TitleHW']))
h('Problem 1  Decision tree')
p('Let (N, Y) denote the number of No and Yes observations. For a node, H = -p(N) log2 p(N) - p(Y) log2 p(Y). The weighted split impurity is the sum of nH over the two children; the gain is parent nH minus that sum. Repeated rows are counted separately.')
p('<b>Root:</b> (N, Y) = (7, 4), so p(N)=7/11 and p(Y)=4/11. H = -(7/11)log2(7/11) -(4/11)log2(4/11) = 0.945660. Parent impurity is 11H = 10.402263.')
table([['Candidate','Child counts (N, Y); entropies','Weighted impurity','Gain'],['X1 Weekend','No: (3,0), H=0; Yes: (4,4), H=1','3(0)+8(1)=8.000000','2.402263'],['X2 Weather','Rainy: (4,1), H=0.721928; Sunny: (3,3), H=1','5(0.721928)+6(1)=9.609640','0.792623'],['X3 Company','No: (3,1), H=0.811278; Yes: (4,3), H=0.985228','4(0.811278)+7(0.985228)=10.141709','0.260554']],[95,225,120,80])
p('Choose X1, the unique lowest-cost split. Weekend=No is pure: predict No. For Weekend=Yes, the node has (4,4), H=1, and parent impurity 8. X1 is constant and therefore is not a valid split.')
table([['Candidate','Child counts (N, Y); entropies','Weighted impurity','Gain'],['X2 Weather','Rainy: (3,1), H=0.811278; Sunny: (1,3), H=0.811278','6.490225','1.509775'],['X3 Company','No: (2,1), H=0.918296; Yes: (2,3), H=0.970951','7.609640','0.390360']],[95,225,120,80])
p('Choose X2. Both resulting nodes have H=0.811278 and parent impurity 4H=3.245112. At each node only X3 is a valid candidate.')
table([['Node','X3 child counts (N, Y); entropies','Weighted impurity','Gain'],['Rainy','No: (1,0), H=0; Yes: (2,1), H=0.918296','2.754888','0.490225'],['Sunny','No: (1,1), H=1; Yes: (0,2), H=0','2.000000','1.245112']],[95,225,120,80])
p('Choose X3 at both nodes. The impure leaves have identical predictor values among all their observations, so no nonempty split is available. The Sunny/Company=No leaf is tied; we choose No. There are no ties between competing split costs.')
code('Weekend?\n  No  -> (3,0) predict No\n  Yes -> Weather?\n           Rainy -> Company?\n             No  -> (1,0) predict No\n             Yes -> (2,1) predict No\n           Sunny -> Company?\n             No  -> (1,1) tie; choose No\n             Yes -> (0,2) predict Yes')
h('Problem 2  Neural networks')
p('<b>(a)</b> The architecture is 4 inputs -> 6 ReLU units -> 3 ReLU units -> 1 sigmoid output. Every unit in each layer connects to every unit in the next layer, and each hidden and output unit has its own bias.')
code('[4 input units] => [6 ReLU units] => [3 ReLU units] => [1 sigmoid]\n                 fully connected at each arrow, biases in all layers')
p('<b>(b)</b> For a column vector x in R^4, define z1 = W1 x + b1, h1 = ReLU(z1), z2 = W2 h1 + b2, h2 = ReLU(z2), and f(x) = sigmoid(W3 h2 + b3). The dimensions are W1: 6 x 4, b1: 6 x 1; W2: 3 x 6, b2: 3 x 1; W3: 1 x 3, b3: 1 x 1.')
p('Layer 1 has 6 x 4 + 6 = 30 parameters; layer 2 has 3 x 6 + 3 = 21; the output has 1 x 3 + 1 = 4. The total is <b>55 trainable parameters</b>.')
p('<b>(c)</b> The average binary cross-entropy is L = -(1/n) sum_i [y_i log f(x_i) + (1-y_i) log(1-f(x_i))].')
p('<b>(d)</b> The input volume is 28 x 28 x 1. With no padding and stride 1, each convolutional feature map has side length (28-3)/1+1 = 26, so the convolutional output is 26 x 26 x 4. The 2 x 2 max pool with stride 2 yields 13 x 13 x 4. The four filters have 4(3 x 3 x 1 + 1) = <b>40</b> parameters; max pooling has none, for a total of <b>40</b>.')
p('<b>(e)</b> The output-size equation is 28 = (28 + 2P - 3)/1 + 1, giving P=1. Add one row or column on each of the four sides. The convolutional output is 28 x 28 x 4.')
p('<b>(f)</b> Flatten input and output volumes and represent the convolution by a matrix multiplication plus a bias vector. Local connectivity sets to zero all matrix entries outside each output unit\'s 3 x 3 input receptive field. Weight sharing constrains the nine nonzero coefficients to be identical at every spatial position of the same output channel. Each filter has its own nine weights and one bias, and that bias is shared across all locations in that filter\'s feature map.')
h('Problem 3  MNIST classification')
p(f"<b>(a)-(b)</b> The standard MNIST split contains 60,000 training and 10,000 test images. A stratified split with random_state=2 gives 50,000 training and 10,000 validation images. NumPy and PyTorch use seed 2. Images are converted to float, divided by 255, and flattened to 784 entries; labels are integer class indices of type torch.long. The training loader shuffles, while validation and test loaders do not. With batch size 256, the first batch has input shape (256, 784) and label shape (256,).")
p('<b>(c)-(d)</b> The fully connected model is 784 -> 128 -> 10, with ReLU after the hidden layer and raw logits at the output. CrossEntropyLoss consumes the logits directly. Predictions use argmax. Each configuration is trained for at most five epochs, with its highest-validation-accuracy checkpoint retained. SGD uses momentum 0.9; Adam and AdamW use their PyTorch default betas.')
rows=[['Optimizer','Learning rate','Weight decay','Best epoch','Best val. accuracy']]
for r in results['runs']:
 c=r['config']; b=r['best']; rows.append([c['name'],str(c['lr']),str(c['weight_decay']),str(b['epoch']),f"{100*b['val_accuracy']:.2f}%"])
table(rows,[95,95,95,85,150])
p('The learning curves below show sample-weighted training and validation losses and accuracies for the selected model. Training uses model.train(); evaluation uses model.eval() and no_grad().')
story.append(Image(str(root/'learning_curves.png'),width=7.0*inch,height=2.8*inch))
c=results['selected']
p(f"<b>(e)</b> The selected model is {c['name']} with learning rate {c['lr']}, weight decay {c['weight_decay']}, batch size {results['batch_size']}, and {results['selected_epochs']} training epochs. A newly initialized model was trained on all 60,000 original training images for that duration, then evaluated once on the untouched 10,000-image test set. Test accuracy: <b>{100*results['test_accuracy']:.2f}%</b>. Mean test cross-entropy loss: <b>{results['test_loss']:.4f}</b>.")
p('The comparison selects the optimizer and training duration from validation accuracy. The final test result measures the selected procedure on data that did not participate in that selection.')
doc=SimpleDocTemplate(str(root/'Homework4_Solutions.pdf'),pagesize=(612,792),leftMargin=46,rightMargin=46,topMargin=45,bottomMargin=45)
doc.build(story)

src=(root/'mnist_hw4.py').read_text(encoding='utf-8')
markers=['train_data = MNIST','class Net','configs=[','runs=[]','winner=max','fig,ax=']
chunks=[]; position=0
for marker in markers:
    index=src.index(marker,position); chunks.append(src[position:index]);position=index
chunks.append(src[position:])
heads=['Setup','Load and preprocess MNIST','Define the network and training functions','Set hyperparameters','Compare configurations','Retrain on all training data and evaluate','Plot and save results']
cells=[]
for name,chunk in zip(heads,chunks):
    cells.append(dict(cell_type='markdown',metadata={},source=['## '+name+'\n']))
    cells.append(dict(cell_type='code',execution_count=None,metadata={},outputs=[],source=chunk.splitlines(keepends=True)))
cells.insert(0,dict(cell_type='markdown',metadata={},source=['# Homework 4 Problem 3\n','Run the cells in order. MNIST is downloaded on the first run.\n']))
nb=dict(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12'}},nbformat=4,nbformat_minor=5)
(root/'Homework4_MNIST.ipynb').write_text(json.dumps(nb,indent=1,ensure_ascii=False),encoding='utf-8')
print('Created PDF and notebook')
