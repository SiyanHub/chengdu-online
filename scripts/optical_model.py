"""Small CPU model for classifying likely mid-rise vs high-rise areas.
Uses raw optical bands, low-level land-cover fractions and canopy height.
No footprint geometry, mapped floor labels, rendered imagery, building ID,
street name, neighbourhood identifiers or coordinates are predictors.
"""
import os
os.environ['MKL_NUM_THREADS']='6'
os.environ['OPENBLAS_NUM_THREADS']='1'
from base import *
import torch,sys
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(6)
torch.set_num_interop_threads(1)
W=[3.5,8.,14.,20.,27.,37.,48.,61.,76.,90.,100.,119.,151.]
def stem(inp,out,down=False):
 return nn.Sequential(nn.Conv2d(inp,out,3,stride=2 if down else 1,padding=1,bias=False),nn.BatchNorm2d(out),nn.SiLU())
class Blocks(nn.Module):
 def __init__(self):
  super().__init__()
  self.down=nn.Sequential(stem(6,16),stem(16,16,True),stem(16,24),stem(24,32,True),stem(32,32),stem(32,48,True),stem(48,48))
  self.pool=nn.Sequential(nn.Flatten(),nn.Dropout(.27),nn.Linear(48*9,80),nn.BatchNorm1d(80),nn.SiLU(),nn.Dropout(.16),nn.Linear(80,len(W)))
 def forward(self,a):
  return self.pool(self.down(a))
def normalized(data):
 scale=torch.tensor([15,15,14,27,89,32])
 center=torch.tensor([55,56,51,92,115,20])
 return ((data.float()-center)/scale).clip(-3.5,3.5).permute(0,3,1,2).contiguous(memory_format=torch.channels_last)
def predict(m,x):
 m.eval()
 with torch.inference_mode():return torch.cat([m(s).softmax(1) for s in x.split(320)]).numpy()
def train(x,y,train,test,rounds=24):
 m=Blocks().to(memory_format=torch.channels_last)
 centres=torch.tensor(W)[None,:]
 truth=torch.tensor(y,dtype=torch.float32)[:,None]
 distribution=(-.5*((truth-centres)/(2.21+truth*.056))**2).softmax(1)
 aim=truth.ravel()>=47
 samples=torch.tensor(np.where(train)[0])
 batch=192
 opt=torch.optim.AdamW(m.parameters(),lr=.0024,weight_decay=.022)
 sched=torch.optim.lr_scheduler.OneCycleLR(opt,.0041,epochs=rounds,steps_per_epoch=math.ceil(len(samples)/batch),pct_start=.15)
 start=now()
 for epoch in range(rounds):
  m.train()
  for k in samples[torch.randperm(len(samples))].split(batch):
   if len(k)<3:continue
   xx=x[k].contiguous(memory_format=torch.channels_last)
   # Small illumination and sub-pixel variations. Keep geographic orientation.
   shift=torch.randn((len(k),1,1,1))*.069
   xx[:,:4]+=shift
   xx+=torch.randn((len(k),6,1,1))*.03
   if torch.rand(())<.3:
    d=torch.randint(-1,2,(2,)).tolist()
    xx=torch.roll(xx,d,(-2,-1))
   if torch.rand(())<.17:
    xx[:,4:5]=0.
   opt.zero_grad(set_to_none=True)
   logits=m(xx)
   prob=logits.softmax(1)
   loss=F.cross_entropy(logits,distribution[k])
   vote=prob[:,6:].sum(1).clamp(.00001,.99999)
   objective=loss+.362*F.binary_cross_entropy(vote,aim[k].float())+.462*F.l1_loss((prob*centres).sum(1),truth[k,0])/41
   objective.backward()
   torch.nn.utils.clip_grad_norm_(m.parameters(),5.)
   opt.step();sched.step()
  if epoch in (1,5,11,17,rounds-1):
   prob=predict(m,x[test]);z=prob@np.asarray(W)
   tall=prob[:,6:].sum(1)
   ids=tall>.7
   print(epoch+1,'sec',round(now()-start,1),'MAE',round(np.mean(np.abs(z-y[test])),2),'P>.7',ids.sum(),'ratio',round(np.mean(y[test][ids]>=47),3) if ids.any()else '-',flush=True)
 return m
def run():
 ids,X,xy,t,old,fold,names=data('shadow_train');y=t[:,0]
 img=normalized(torch.from_numpy(np.load('cache/optical.npy')))
 scores=np.zeros((len(X),len(W)),'f4')
 directory=Path('cache/optical')
 directory.mkdir(exist_ok=True)
 for f in (range(5) if 'all' in sys.argv else [0]):
  torch.manual_seed(652+f)
  file=directory/(str(f)+'.pt')
  test=fold==f
  if not file.exists():
   print('Fold',f,flush=True)
   model=train(img,y,~test,test)
   torch.save(model.state_dict(),file)
  else:
   model=Blocks();model.load_state_dict(torch.load(file,map_location='cpu',weights_only=True))
  scores[test]=predict(model,img[test])
  np.save(directory/'oof.npy',scores)
 if 'all'in sys.argv:
  prob=scores[:,6:].sum(1)
  estimate=scores@np.array(W)
  print('MAE',np.mean(np.abs(estimate-y)))
  for p in [.42,.62,.72,.82,.92]:
   q=prob>=p
   print('confidence',p,q.sum(),np.round([np.mean(y[q]>=47),np.mean(y[q]<23),np.mean(y[q]),np.mean(estimate[q])],2))
if __name__=='__main__':run()
