import os, random, json, copy, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import TensorDataset, DataLoader
from torchvision.datasets import MNIST
from sklearn.model_selection import train_test_split
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
np.random.seed(2); random.seed(2); torch.manual_seed(2)
torch.set_num_threads(min(8, os.cpu_count() or 1))
train_data = MNIST(str(ROOT/'data'), train=True, download=True)
test_data = MNIST(str(ROOT/'data'), train=False, download=True)
X = train_data.data.float().div(255).reshape(-1, 784)
y = train_data.targets.long()
X_test = test_data.data.float().div(255).reshape(-1, 784)
y_test = test_data.targets.long()
train_idx, val_idx = train_test_split(np.arange(len(y)), test_size=10000,
                                      stratify=y.numpy(), random_state=2)
batch_size=256
def loader(x, labels, shuffle=False, seed=2):
    return DataLoader(TensorDataset(x, labels), batch_size=batch_size, shuffle=shuffle,
                      generator=torch.Generator().manual_seed(seed) if shuffle else None)
train_loader=loader(X[train_idx], y[train_idx], True)
val_loader=loader(X[val_idx], y[val_idx])
test_loader=loader(X_test, y_test)
print('Batch shapes:', *(tuple(t.shape) for t in next(iter(train_loader))), flush=True)
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(784,128),nn.ReLU(),nn.Linear(128,10))
    def forward(self,x): return self.net(x)
criterion=nn.CrossEntropyLoss()
def evaluate(model, dl):
    model.eval(); loss_sum=correct=count=0
    with torch.no_grad():
        for xb,yb in dl:
            logits=model(xb); loss=criterion(logits,yb); n=len(yb)
            loss_sum+=loss.item()*n; correct+=(logits.argmax(1)==yb).sum().item(); count+=n
    return loss_sum/count, correct/count
def train_epoch(model, dl, optimizer):
    model.train(); loss_sum=correct=count=0
    for xb,yb in dl:
        optimizer.zero_grad(); logits=model(xb); loss=criterion(logits,yb)
        loss.backward(); optimizer.step(); n=len(yb)
        loss_sum+=loss.item()*n; correct+=(logits.argmax(1)==yb).sum().item(); count+=n
    return loss_sum/count, correct/count
configs=[dict(name='SGD',lr=.1,momentum=.9,weight_decay=0),
         dict(name='Adam',lr=.001,momentum=0,weight_decay=0),
         dict(name='AdamW',lr=.001,momentum=0,weight_decay=.01)]
max_epochs=5
def optimizer_for(model, config):
    if config['name']=='SGD': return torch.optim.SGD(model.parameters(),lr=config['lr'],momentum=config['momentum'],weight_decay=config['weight_decay'])
    cls=torch.optim.Adam if config['name']=='Adam' else torch.optim.AdamW
    return cls(model.parameters(),lr=config['lr'],weight_decay=config['weight_decay'])
runs=[]
for config in configs:
    torch.manual_seed(2)
    model=Net(); optimizer=optimizer_for(model,config); history=[]; best=None
    dl=loader(X[train_idx], y[train_idx],True,2)
    for epoch in range(1,max_epochs+1):
        tl,ta=train_epoch(model,dl,optimizer); vl,va=evaluate(model,val_loader)
        row=dict(epoch=epoch,train_loss=tl,train_accuracy=ta,val_loss=vl,val_accuracy=va)
        history.append(row)
        print(config['name'],row,flush=True)
        if best is None or va>best['val_accuracy']:
            best=row.copy(); best_state=copy.deepcopy(model.state_dict())
    runs.append(dict(config=config,history=history,best=best))
    torch.save(best_state,ROOT/(config['name']+'_best.pt'))
winner=max(runs,key=lambda a:a['best']['val_accuracy'])
torch.manual_seed(2)
final=Net(); optimizer=optimizer_for(final,winner['config'])
full_loader=loader(X,y,True,2)
for epoch in range(winner['best']['epoch']):
    stats=train_epoch(final,full_loader,optimizer)
    print('Final epoch',epoch+1,stats,flush=True)
test_loss,test_accuracy=evaluate(final,test_loader)
results=dict(seed=2,batch_size=batch_size,max_epochs=max_epochs,train_size=len(train_idx),validation_size=len(val_idx),test_size=len(y_test),batch_shapes=[[256,784],[256]],runs=runs,selected=winner['config'],selected_epochs=winner['best']['epoch'],test_accuracy=test_accuracy,test_loss=test_loss,torch_version=torch.__version__)
(ROOT/'results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
fig,ax=plt.subplots(1,2,figsize=(10,4))
h=winner['history']; epochs=[r['epoch'] for r in h]
for a,key,label in [(ax[0],'loss','Cross-entropy loss'),(ax[1],'accuracy','Accuracy')]:
    for split in ['train','val']: a.plot(epochs,[r[split+'_'+key] for r in h],marker='o',label=split.title())
    a.set(xlabel='Epoch',ylabel=label,xticks=epochs);a.grid(alpha=.25);a.legend()
fig.suptitle('Selected model: '+winner['config']['name']);fig.tight_layout();fig.savefig(ROOT/'learning_curves.png',dpi=180)
print('RESULT',json.dumps(results),flush=True)
