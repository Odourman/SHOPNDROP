"""Independent Python gameplay/economy transition model. Uses frozen graph, art
collision envelope and decoded native joint-policy commands, NOT CPU emulation.
Model validated against R13E6 native traces; hypothetical thresholds/penalty/seed
only in simulation. No render, sound, beam or human timing claims."""
from pathlib import Path
import json, csv, re, heapq, itertools, collections, copy
from functools import lru_cache
R=Path(__file__).resolve().parent; B=R/'R13E6_record';D=json.loads((B/'design.json').read_text());S={k:v-128 for k,v in D['ram'].items()};NODES=[tuple(x) for x in D['nodes']];E={int(k):{a:b//2 for a,b in v} for k,v in D['edges'].items()};TARGET=D['targets'];CHECK=TARGET[-1];CAP=[1,2];STOCK={n:i for i,n in enumerate(TARGET[:-1])};XY={xy:i for i,xy in enumerate(NODES)}
def sym(i):return {s[0]:int(s[1],16) for l in (B/f'bank{i}.sym').read_text().splitlines() if len(s:=l.split())>=2 and re.fullmatch('[a-f0-9]{4}',s[1])}
BS=[(B/f'bank{i}.bin').read_bytes() for i in range(4)];SY=[sym(i) for i in range(4)];read=lambda i,a:BS[i][a-0xf000];word=lambda i,l,h,j:read(i,SY[i][l]+j)+(read(i,SY[i][h]+j)<<8)
PAIR={(a,b):read(0,SY[0]['PairIndex']+14*a+b) for a,b in itertools.product(range(14),repeat=2) if NODES[b][1]-NODES[a][1]>=24}
POL={}
for p in (0,1):
 i=p+2
 for goal in range(6):
  for sec in range(7):
   idx=goal*7+sec;ad=word(i,'PolicyLo','PolicyHi',idx//2)
   for pair,j in PAIR.items():
    n=(read(i,ad+j)>>(4*(idx&1)))&15;cmd=read(i,word(i,'DictLo','DictHi',j)+n);POL[p,goal,sec,pair]=tuple(255 if v==15 else v for v in (cmd&15,cmd>>4))
assert len(POL)==6636
# All-pairs paths, including an alternate routing graph that excludes checkout.
def paths(exclude=None):
 out={}
 for a in range(14):
  if a==exclude:continue
  q=[(0,a,())];seen=set()
  while q:
   d,n,p=heapq.heappop(q)
   if n in seen:continue
   seen.add(n);out[a,n]=(d,p)
   for z,w in E[n].items():
    if z!=exclude and z not in seen:heapq.heappush(q,(d+w,z,p+(z,)))
 return out
PATH=paths();AVOID=paths(CHECK)
# Actual legal even anchor movement; action value -> new point and pose.
MOVE={}
for n,es in E.items():
 x,y=NODES[n]
 for k,w in es.items():
  xx,yy=NODES[k];dx=(xx>x)-(xx<x);dy=(yy>y)-(yy<y);a=4 if dx>0 else 3 if dx<0 else 2 if dy>0 else 1
  for j in range(w):MOVE[(x+2*j*dx,y+2*j*dy),a]=((x+2*(j+1)*dx,y+2*(j+1)*dy),{1:2,2:3,3:1,4:0}[a])
# Independent swept open-cell oracle; R13 collision uses stable base silhouette,
# new pose for full interval and pretransaction load, not gait pixel interpolation.
def mask(rows,ref):return {(x*2+k,y) for y,v in enumerate(rows) for x in range(8) for k in (0,1) if v&(1<<(x if ref else 7-x))}
poses=[(D['art0'][0],0),(D['art0'][0],1),(D['art0'][1],0),(D['art0'][2],0),(D['art0'][3],0),(D['art0'][3],1)];DIFF={(p,f):{(x-u,y-v) for x,y in mask(*pose) for u,v in mask(D['art1'],f)} for p,pose in enumerate(poses) for f in (0,1)}
@lru_cache(maxsize=60000)
def sweep(p,f,x0,y0,x1,y1):
 if min(x0,x1)>15 or max(x0,x1)<-15 or min(y0,y1)>11 or max(y0,y1)<-11:return False
 vx=x1-x0;vy=y1-y0;ds=DIFF[p,f]
 for xx in range(min(x0,x1),max(x0,x1)+1):
  for yy in range(min(y0,y1),max(y0,y1)+1):
   if (xx,yy) not in ds:continue
   lo,hi=0.,1.
   for z,v,c in ((x0,vx,xx),(y0,vy,yy)):
    if not v:
     if abs(z-c)>=1:lo,hi=1.,0.;break
    else:
     u,w=(c-1-z)/v,(c+1-z)/v;lo=max(lo,min(u,w));hi=min(hi,max(u,w))
   if lo<hi:return True
 return False
class Game:
 __slots__=('prices','threshold','penalty','wait_offset','initial_seed','t','record','round','clock','age','pos','rpos','rdir','pose','face','n','goal','dest','priority','moving','owner','cargo','paid','picked','ppaid','ppick','lost','lives','grace','score','mode','fatal','rng','cash','stage','event','contention','moves','last_pay_mask','last_pay_size','last_drop','last_cash','last_rpay','last_rpick','last_spawn','last_expire')
 def __init__(self,prices=(1,2,3,4),threshold=256,penalty=5,wait_offset=0,seed=167):
  self.prices=tuple(prices);self.threshold=threshold;self.penalty=penalty;self.wait_offset=wait_offset;self.initial_seed=seed;self.t=0;self.record=None;self.round=0;self.reset(seed)
 def reset(self,seed):
  self.clock=self.age=0;self.pos=NODES[7];self.rpos=[NODES[12],NODES[13]];self.rdir=[0,0];self.pose=self.face=0;self.n=[12,13];self.goal=[255,255];self.dest=[255,255];self.priority=0;self.moving=0;self.owner=[0]*4;self.cargo=[0,0,0];self.paid=[0,0];self.picked=[0,0];self.ppaid=self.ppick=self.lost=0;self.lives=3;self.grace=0;self.score=0;self.mode=0;self.fatal=0;self.rng=seed or 167;self.cash=24;self.stage=0;self.event=0;self.contention=0;self.moves=[0,0];self.clear_events()
 def clear_events(self):
  self.last_pay_mask=self.last_pay_size=self.last_drop=self.last_cash=self.last_spawn=self.last_expire=0;self.last_rpay=[0,0];self.last_rpick=[0,0]
 def clone(self):
  g=copy.copy(self)
  for k in ('rpos','rdir','n','goal','dest','owner','cargo','paid','picked','moves','last_rpay','last_rpick'):setattr(g,k,getattr(self,k).copy())
  return g
 def cooldown(self):self.cash=max(1,min(63,(44,36,28)[self.stage]+(self.rng&15)+self.wait_offset))
 def cash_tick(self):
  if self.clock&3:return
  if self.cash&128:
   if self.cash&63==1:self.last_expire=1;self.cooldown()
   else:self.cash-=1
  elif self.cash:self.cash-=1
  else:
   self.rng=(self.rng>>1)^(0xb8 if self.rng&1 else 0);site=self.rng&1;x,y=self.pos
   if 48<=x<96 and (50+40*site)<=y<(98+40*site):return
   self.cash=0x90|(site<<6)|(self.rng&15);self.last_spawn=1
 def rgoal(self,j):
  if self.cargo[j]>=CAP[j]:self.goal[j]=4;return
  g=self.goal[j]
  if g<4 and self.owner[g]==0:return
  for k in range(4):
   i=(self.paid[j]+k)&3
   if self.owner[i]==0:self.goal[j]=i;return
  self.goal[j]=4 if self.cargo[j] else 5
 def rtxn(self,j):
  n=self.n[j]
  if n==CHECK:
   if self.cargo[j]:
    self.last_rpay[j]+=self.cargo[j];self.paid[j]=(self.paid[j]+1)&255;self.cargo[j]=0;self.owner=[0 if x==j+1 else x for x in self.owner]
  elif n in STOCK:
   i=STOCK[n];g=self.goal[j]
   if i!=g and g<4 and self.cargo[j]+1>=CAP[j]:return
   if self.owner[i]:self.contention=(self.contention+1)&255;return
   if self.cargo[j]<CAP[j]:self.owner[i]=j+1;self.cargo[j]+=1;self.picked[j]=(self.picked[j]+1)&255;self.last_rpick[j]+=1
 def goalnode(self,j):return (12+j) if self.goal[j]==5 else TARGET[self.goal[j]] if self.goal[j]<5 else None
 def rivals(self):
  if not self.moving:
   self.rgoal(0);self.rgoal(1);p=self.priority
   if self.goal[p]==255 or self.n[p]==self.goalnode(p):
    if self.goal[p]<5:self.rtxn(p);self.goal[p]=255
    self.priority^=1;return
   self.dest=list(POL[p,self.goal[p],self.goal[p^1] if self.goal[p^1]!=255 else 6,tuple(self.n)]);self.moving=1
  for j in (0,1):
   if self.dest[j]==255:continue
   x,y=self.rpos[j];xx,yy=NODES[self.dest[j]]
   if x!=xx:
    self.rpos[j]=(x+2*(1 if xx>x else -1),y);self.rdir[j]=0 if xx>x else 2
   elif y!=yy:self.rpos[j]=(x,y+2*(1 if yy>y else -1))
   else:self.n[j]=self.dest[j];self.dest[j]=255;self.moves[j]=(self.moves[j]+1)&255;self.rtxn(j)
  if self.dest==[255,255]:
   self.moving=0;p=self.priority
   if self.goal[p]==255 or self.n[p]==self.goalnode(p):self.priority^=1
 def player_txn(self,oldpos):
  if self.pos==NODES[CHECK]:
   if self.cargo[2]:
    mask=sum(1<<i for i,v in enumerate(self.owner) if v==3);self.last_pay_mask=mask;self.last_pay_size=self.cargo[2];self.score=max(-999999,self.score-sum(p for i,p in enumerate(self.prices) if mask>>i&1));self.owner=[0 if x==3 else x for x in self.owner];self.cargo[2]=0;self.ppaid=(self.ppaid+1)&255;self.event=5
   return
  if self.cash&128 and self.pos==(72,114 if self.cash&64 else 74):self.last_cash=1;self.cooldown();self.score=min(999999,self.score+self.penalty);self.event=2;return
  n=XY.get(self.pos)
  if n in STOCK:
   i=STOCK[n]
   if not self.owner[i] and self.cargo[2]<4:self.owner[i]=3;self.cargo[2]+=1;self.ppick=(self.ppick+1)&255;self.event=1
   elif self.owner[i] and oldpos!=self.pos:self.contention=(self.contention+1)&255
 def step(self,a):
  self.t+=1;self.clock=(self.clock+1)&255;self.event=0;self.clear_events()
  if a==6:self.reset(self.clock^167);self.round+=1;return
  if self.mode:
   if self.fatal<48:self.fatal+=1
   elif a==5:self.reset(self.clock^167);self.round+=1
   else:self.fatal=self.fatal+1 if self.fatal<167 else 48
   return
  self.age+=1
  if self.grace:self.grace-=1
  op=self.pos;orr=self.rpos.copy();mv=MOVE.get((self.pos,a))
  if mv:self.pos,self.pose=mv;self.face=8 if self.pose==1 else 0
  self.cash_tick();self.stage=min(2,self.age//self.threshold)
  if self.stage==2 or self.clock&(3,7)[self.stage]:self.rivals()
  if not self.grace:
   p=self.pose+(4 if self.pose<2 and self.cargo[2] else 0)
   x,y=self.pos;ox,oy=op
   for j in (0,1):
    rx,ry=self.rpos[j];qx,qy=orr[j]
    if sweep(p,self.rdir[j]>=2,qx-ox,qy-oy,rx-x,ry-y):
     self.lives-=1;self.lost=(self.lost+1)&255;self.grace=90;self.event=3;self.last_drop=self.cargo[2];self.cargo[2]=0;self.owner=[0 if v==3 else v for v in self.owner]
     if not self.lives:self.record=self.score if self.record is None else min(self.record,self.score);self.mode=1;self.fatal=0;self.event=4
     return
  self.player_txn(op)
 def persistent(self):
  q=dict(px=self.pos[0],py=self.pos[1],r1x=self.rpos[0][0],r1y=self.rpos[0][1],r2x=self.rpos[1][0],r2y=self.rpos[1][1],r1dir=self.rdir[0],r2dir=self.rdir[1],pose=self.pose,face=self.face,n1=self.n[0],n2=self.n[1],goal1=self.goal[0],goal2=self.goal[1],dest1=self.dest[0],dest2=self.dest[1],routePhase=self.priority,moveActive=self.moving,cargo1=self.cargo[0],cargo2=self.cargo[1],pcargo=self.cargo[2],paid1=self.paid[0],paid2=self.paid[1],ppaid=self.ppaid,pick1=self.picked[0],pick2=self.picked[1],ppick=self.ppick,lost=self.lost,clock=self.clock,cashRng=self.rng,moneyTaken=self.cash,stage=self.stage,event=self.event,mode=self.mode,fatalAge=self.fatal,lives=self.lives,grace=self.grace,contention=self.contention,moves1=self.moves[0],moves2=self.moves[1]);q.update({'owner'+str(i):v for i,v in enumerate(self.owner)});q['canonical']=self.score;q['record']=self.record
  if self.mode:q.pop('stage') # phase alias
  return q
 def key(self):return (self.pos,tuple(self.rpos),tuple(self.n),tuple(self.goal),tuple(self.dest),self.priority,self.moving,tuple(self.owner),tuple(self.paid),self.lives,self.grace,self.pose,self.clock,self.rng,self.cash,self.stage,self.mode)
def decoded(r):
 q={k:r[i] for k,i in S.items()};q.update({'owner'+str(i):r[S['owner']+i] for i in range(4)});b=lambda k:sum(int(f'{r[S[k]+j]:02x}')*100**j for j in range(3));q['canonical']=b('scoreBCD')*(-1 if q['scoreSign'] else 1);q['record']=None if not q['recordFlag'] else b('recordBCD')*(-1 if q['recordFlag']==2 else 1);return q
if __name__=='__main__':
 out=[]
 for name in ('tape_showcase13','showcase','seed_13731','seed_921347'):
  rows=list(csv.DictReader(open(B/name/'states.csv')));g=Game();errors=[];fieldcount=0
  for i,row in enumerate(rows):
   if i:g.step(int(row['action']))
   q=decoded(bytes.fromhex(row['ram128_hex']));a=g.persistent();fieldcount+=len(a);d={k:[v,q[k]] for k,v in a.items() if v!=q[k]}
   if d:errors.append(dict(frame=i,diff=d));break
  out.append(dict(profile=name,frames=i+1,compared_fields=fieldcount,errors=errors));print(out[-1])
 (R/'MODEL_VALIDATION.json').write_text(json.dumps(out,indent=2));assert not any(x['errors'] for x in out)
