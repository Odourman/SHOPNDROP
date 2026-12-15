import json,csv
from pathlib import Path
import numpy as np
from PIL import Image
D=Path(__file__).parent;G=json.loads((D/'classic_geometry.json').read_text());P=G['cart_masks'];H=G['ball_masks']
def pixels(x,y,k,l):
 y=(y//2)*2+14+(k==2);s=set()
 for i,v in enumerate((P if k<2 else H)[l]):
  if k==2:w={0:0,16:2,32:4,48:8}[v&48];xs=range(x-7,x-7+w) if v&1 else []
  else:xs=[x-7+j for j in range(8) if v&(1<<(7-j))]
  for xx in xs:
   for yy in (y+2*i,y+2*i+1):s.add((xx,yy))
 return s
def core(x,y,k):return {(xx,yy) for xx in range(x-7+(k<2),x+(k==2)) for yy in range(y//2*2+14+(k==2),y//2*2+20+(k==2))}
rows=[];walls=[]
for d in sorted((D/'static').iterdir()):
 scene=json.loads((d/'scene.json').read_text());xy=scene['xy'];o=scene['owners'];touch=any(core(*xy[0],0)&core(*xy[i],i) for i in [1,2]);o=[0 if v==1 and touch else v for v in o];stock=sum(1<<i for i,v in enumerate(o) if v==0);ms=[pixels(*xy[k],k,o.count(k+1)) for k in range(3)]
 base=np.zeros((228,160),bool);base[28:210]=np.repeat(np.repeat(np.array(G['stock_masks'][stock])[5:96],2,axis=0),4,axis=1);domain=np.zeros_like(base);domain[28:208]=True
 for p in sorted((d/'snaps').glob('*.png')):
  a=np.array(Image.open(p).convert('RGB'))[:,::2];actual=[];colors=[(234,234,233) if touch else (180,180,42),(210,81,80),(121,221,251)]
  for c in colors:
   y,x=np.where((a==c).all(2)&domain&~base);actual.append(set(zip(x.tolist(),y.tolist())))
  for k,m in enumerate(ms):
   earlier=set().union(*ms[:k]);expected=m-earlier;act=actual[k];c=core(*xy[k],k);rows.append(dict(scene=d.name,frame=p.name,actor=k,mask=len(m),visible=len(act&m),core=len(c),core_visible=len(act&c),occluded=len(m&earlier),missing_unexplained=len(expected-act),extra=len(act-expected),survival=round(len(act&m)/len(m),6)))
  pf=(a!=0).any(2);wd=domain.copy()
  for x,y in set().union(*ms):wd[y,x]=False
  walls.append(dict(scene=d.name,frame=p.name,compared=int(wd.sum()),mismatch=int(((pf!=base)&wd).sum())))
for file,rr in [('normal_palette_masks_reproduced.csv',rows),('normal_wall_masks_reproduced.csv',walls)]:
 with open(D/file,'w') as f:w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
print(dict(records=len(rows),unexplained=sum(r['missing_unexplained'] for r in rows),extra=sum(r['extra'] for r in rows),walls=sum(r['compared'] for r in walls),mismatch=sum(r['mismatch'] for r in walls)))
