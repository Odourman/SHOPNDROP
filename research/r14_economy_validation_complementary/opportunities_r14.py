"""Equal-search-budget first-transaction study, held-out opening conditions.
Same deterministic game model, no price-aware selection, no forced game rule.
Each target has its own search budget; no partial checkout during that plan.
"""
from simulate_r14 import *
import time
Q=O/'opportunities';Q.mkdir(exist_ok=True)
def plan(g,target,allowed_mask=15,budget=52000,width=18,depth=28):
 beam=[(g.clone(),b'')];seen=set();nf=exp=0;bestload=0
 for k in range(depth):
  nxt=[];hits=[];buckets=collections.Counter()
  for state,t in beam:
   n=XY[state.pos];load=state.cargo[2];opts=choices(state,False)
   for a,w,z in opts:
    if load and load!=target and z==CHECK:continue
    if nf+w>budget:break
    v=state.clone();tt=t;ok=True
    for j in range(w):
     v.step(a);nf+=1;tt+=bytes([a]);mask=sum((o==3)<<i for i,o in enumerate(v.owner))
     if v.last_pay_size:
      if v.last_pay_size==target and v.last_pay_mask&~allowed_mask==0:hits.append((tt,v.last_pay_mask));
      ok=False;break
     if v.mode or v.cargo[2]>target or mask&~allowed_mask:ok=False;break
    exp+=1
    if not ok:continue
    n=XY.get(v.pos)
    if n is None:continue
    load=v.cargo[2];bestload=max(bestload,load)
    need=[TARGET[i] for i,o in enumerate(v.owner) if o!=3 and allowed_mask>>i&1]
    dist=PATH[n,CHECK][0] if load==target else min((AVOID.get((n,q),(999,()))[0] for q in need),default=999)
    rank=load*1000+v.lives*140+v.grace*.45-dist*.9-len(tt)*.09
    key=v.key()
    if key in seen:continue
    seen.add(key);bucket=(n,load,v.lives,sum((o==3)<<i for i,o in enumerate(v.owner)));nxt.append((rank,bucket,v,tt))
   if nf>=budget-40:break
  if hits:
   tt,mask=min(hits,key=lambda p:len(p[0]));return tt,dict(success=True,simframes=nf,expanded=exp,depth=k+1,best_load=target,mask=mask)
  nxt.sort(key=lambda q:q[0],reverse=True);beam=[]
  for rank,bucket,v,t in nxt:
   if buckets[bucket]>=3:continue
   buckets[bucket]+=1;beam.append((v,t))
   if len(beam)>=width:break
  if not beam or nf>=budget-40:break
 return None,dict(success=False,simframes=nf,expanded=exp,depth=k+1,best_load=bestload,mask=None)
rows=[];start=time.time()
for i in range(6,12):
 a,n,seed=OPEN[i];prefix=bytes([0]+[a]*n);g=Game()
 for a0 in prefix[1:]:g.step(a0)
 for target,mask in [(1,1),(1,2),(1,4),(1,8),(2,15),(3,15),(4,15)]:
  t,info=plan(g,target,mask);r=dict(opening=i,target=target,allowed_mask=mask,**info,frames=None,lives_lost=None,lost_items=None,cash_count=None,tape_sha256=None)
  if t is not None:
   h=g.clone();cash=lost=0
   for a0 in t:h.step(a0);cash+=h.last_cash;lost+=h.last_drop
   assert h.last_pay_size==target and h.last_pay_mask==info['mask'];p=prefix+t;tag=f'opening{i:02d}_load{target}_mask{mask:02x}';(Q/(tag+'.bin')).write_bytes(p);r.update(frames=len(t),lives_lost=g.lives-h.lives,lost_items=lost,cash_count=cash,tape_sha256=hashlib.sha256(p).hexdigest())
   for e,price in EC.items():r[e+'_net']=sum(price[k] for k in range(4) if h.last_pay_mask>>k&1)-5*cash;r[e+'_net_per_frame']=r[e+'_net']/len(t)
  else:
   for e in EC:r[e+'_net']=r[e+'_net_per_frame']=None
  rows.append(r);print(i,target,mask,info['success'],r['frames'],r['lives_lost'],flush=True)
write_csv(O/'opportunity_runs.csv',rows)
# Compare best rate among successful single-item paths, no inferential population statistic.
res=[]
for i in range(6,12):
 q=[r for r in rows if r['opening']==i];full=next(r for r in q if r['target']==4)
 for e in EC:
  singles=[r for r in q if r['target']==1 and r['success']];best=max(singles,key=lambda r:r[e+'_net_per_frame']) if singles else None
  res.append(dict(opening=i,economy=e,full_success=full['success'],single_success=len(singles),full_rate=full[e+'_net_per_frame'],best_single_rate=None if not best else best[e+'_net_per_frame'],full_frames=full['frames'],single_frames=None if not best else best['frames'],full_lives_lost=full['lives_lost'],single_lives_lost=None if not best else best['lives_lost'],full_advantage=bool(best and full['success'] and full[e+'_net_per_frame']>best[e+'_net_per_frame']),full_advantage_no_more_loss=bool(best and full['success'] and full[e+'_net_per_frame']>best[e+'_net_per_frame'] and full['lives_lost']<=best['lives_lost'])))
write_csv(O/'opportunity_comparison.csv',res);print('elapsed',time.time()-start)
