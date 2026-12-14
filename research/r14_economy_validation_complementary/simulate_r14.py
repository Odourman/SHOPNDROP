"""Exact-transition model experiments, graph route agents and bounded lookahead.
All statistics are model/agent results, not human. Run from work/."""
from model_r14 import *
import random, statistics as st, hashlib, math, sys, time
O=R/'r14_economy';O.mkdir(exist_ok=True)
EC={'A_base':(1,2,3,4),'B_distance':(4,2,3,1),'C_moderate':(3,2,3,2)}
# Same set across all price treatments. Native cold seed fixed A7, distinct opening inputs.
# Prelude ends on a graph node, never visits merchandise.
OPEN=[(0,0,131),(3,18,719),(1,20,1237),(2,19,1777),(4,20,2183),(0,48,3109),(0,24,4201),(3,18,5101),(1,20,6121),(2,19,7193),(4,20,8111),(0,72,9293)]
STRATS=('nearest_single','value_single','mixed','full_fallback','full_strict','full_planned','random')
H=3600
# Exact shortest tours in augmented (node, ownership mask), no collision/rivals/cash.
def static_tours():
 q=[(0,CHECK,0,())];seen=set();out={}
 while q:
  d,n,mask,p=heapq.heappop(q)
  if n==CHECK and mask:
   if mask not in out:out[mask]=(d,p)
   continue
  if (n,mask) in seen:continue
  seen.add((n,mask))
  for z,w in E[n].items():
   m=mask|(1<<STOCK[z] if z in STOCK else 0);heapq.heappush(q,(d+w,z,m,p+(z,)))
 return out

def static_report():
 t=static_tours();rows=[]
 for name,price in EC.items():
  for m,(d,p) in sorted(t.items()):rows.append(dict(economy=name,mask=m,load=m.bit_count(),frames=d,value=sum(v for i,v in enumerate(price) if m>>i&1),value_per_frame=sum(v for i,v in enumerate(price) if m>>i&1)/d,path=list(p)))
 return rows

def edge_action(n,z):
 x,y=NODES[n];xx,yy=NODES[z];return 3 if xx<x else 4 if xx>x else 1 if yy<y else 2

def choices(g,strict=False,waits=(8,20,40)):
 n=XY[g.pos];load=g.cargo[2];out=[(0,w,n) for w in waits]
 for z,w in E[n].items():
  if strict and 0<load<4 and z==CHECK:continue
  out.append((edge_action(n,z),w,z))
 return out

def apply(g,a,w):
 # Simulate entire edge/wait or stop at death. No hidden state mutation other than model step.
 r=g.clone();events=[]
 for j in range(w):
  r.step(a)
  if r.last_pay_size:events.append((j+1,r.last_pay_size))
  if r.mode:break
 return r,events

def plan_full(g,budget=52000,width=18,depth=28):
 # Fixed beam budget. No partial checkout. Outcomes include failures, not discarded.
 # Only invoked at a junction; explores future deterministic gameplay via model clones.
 if g.mode or g.pos not in XY:return b'',dict(success=False,frames=0,expanded=0,depth=0,best_load=g.cargo[2])
 beam=[(g.clone(),b'')];seen=set();best=(float('-inf'),b'');nframes=expanded=0;bestload=g.cargo[2]
 for k in range(depth):
  nxt=[];buckets=collections.Counter();hits=[]
  for state,t in beam:
   for a,w,z in choices(state,True):
    if nframes+w>budget:break
    v,events=apply(state,a,w);nframes+=v.t-state.t;expanded+=1
    tt=t+bytes([a])*w
    if any(n==4 for _,n in events):
     end=next(j for j,n in events if n==4);hits.append(t+bytes([a])*end);continue
    if events or v.mode:continue
    n=XY.get(v.pos)
    if n is None:continue
    load=v.cargo[2];bestload=max(bestload,load)
    path=PATH if load==4 else AVOID
    need=[TARGET[i] for i,o in enumerate(v.owner) if o!=3]
    dist=PATH[n,CHECK][0] if load==4 else min((path.get((n,q),(999,()))[0] for q in need),default=0)
    # Prefer retained goods and lives, then proximity/short tape, grace a bounded advantage.
    rank=load*1000+v.lives*140+v.grace*.45-dist*.9-len(tt)*.09
    if rank>best[0]:best=(rank,tt)
    key=v.key()
    if key in seen:continue
    seen.add(key);bucket=(n,load,v.lives,sum((o==3)<<i for i,o in enumerate(v.owner)));nxt.append((rank,bucket,v,tt))
   if nframes>=budget-40:break
  if hits:
   t=min(hits,key=len);return t,dict(success=True,frames=nframes,expanded=expanded,depth=k+1,best_load=4,plan_len=len(t))
  nxt.sort(key=lambda q:q[0],reverse=True);beam=[]
  for rank,bucket,v,t in nxt:
   if buckets[bucket]>=3:continue
   buckets[bucket]+=1;beam.append((v,t))
   if len(beam)>=width:break
  if not beam or nframes>=budget-40:break
 return best[1][:80],dict(success=False,frames=nframes,expanded=expanded,depth=k+1,best_load=bestload,plan_len=min(80,len(best[1])))

def goal_cost(g,n,q,priceaware,rng,avoid=False,riskweight=.6):
 path=AVOID if avoid else PATH;d=path.get((n,q),(999,()))[0];ret=PATH[q,CHECK][0];i=STOCK[q]
 # A transparent route heuristic; not a claim about human valuation.
 risk=sum(max(0,30-(abs(NODES[q][0]-x)+abs(NODES[q][1]-y))/2) for x,y in g.rpos)
 value=g.prices[i] if priceaware else 1
 return (d+ret+2)/value+riskweight*risk+rng.random()*3

def agent(g,strategy,rng,loaded_age,stuck,last_action=0):
 n=XY.get(g.pos)
 if n is None:
  # Only occurs after a truncated plan/fatal reset, follow current edge to a junction.
  legal=[a for a in range(1,5) if (g.pos,a) in MOVE];a=last_action if last_action in legal else (legal[0] if legal else 0);return a,1
 load=g.cargo[2];free=[TARGET[i] for i,v in enumerate(g.owner) if v==0];missing=[TARGET[i] for i,v in enumerate(g.owner) if v!=3];risk=min(abs(g.pos[0]-x)+abs(g.pos[1]-y) for x,y in g.rpos);strict=strategy in ('full_strict','full_planned');full_target=strategy in ('full_strict','full_planned','full_fallback');
 if strategy=='random':
  a,w,_=rng.choice(choices(g,False,(8,20)));return a,w
 if load==4:dest=CHECK
 elif load and strategy in ('nearest_single','value_single'):dest=CHECK
 elif load and strategy=='mixed' and (load>=2 or (PATH[n,CHECK][0]<=20 and (not free or (g.grace<20 and risk<30))) or (g.lives==1 and risk<24)):dest=CHECK
 elif load and strategy=='full_fallback' and (not free and loaded_age>50 or loaded_age>180 or (g.lives==1 and g.grace<15 and risk<26)):dest=CHECK
 else:
  avoid=bool(load and full_target)
  pp=AVOID if avoid else PATH
  opts=free if free else (missing if full_target else [])
  if not opts:dest=None
  elif full_target:
   # Full policies prefer nearby remaining goods; reserve checkout until full (or explicit fallback).
   def rank(q):
    d=pp.get((n,q),(999,()))[0];r=sum(max(0,24-(abs(NODES[q][0]-x)+abs(NODES[q][1]-y))/2) for x,y in g.rpos)
    return d+.5*r+(25 if q not in free else 0)+rng.random()*4
   dest=min(opts,key=rank)
  else:dest=min(opts,key=lambda q:goal_cost(g,n,q,strategy!='nearest_single',rng,riskweight=.5 if strategy=='mixed' else .2))
 if dest==n:
  # Wait at unavailable stock until released, or leave when repeated waits become unproductive.
  if dest in STOCK and g.owner[STOCK[dest]]!=0 and stuck<3:return 0,12
  dest=None
 if dest is not None:
  pp=AVOID if load and full_target and dest!=CHECK else PATH
  if (n,dest) in pp and pp[n,dest][1]:
   z=pp[n,dest][1][0]
   if not(strict and 0<load<4 and z==CHECK):return edge_action(n,z),E[n][z]
 # Select a legal alternate edge, avoid cash if it is active at destination; survival-aware tie break.
 cs=choices(g,strict,(8,20));
 def val(c):
  a,w,z=c;xy=NODES[z];r=min(abs(xy[0]-x)+abs(xy[1]-y) for x,y in g.rpos);cash=bool(g.cash&128 and xy==(72,114 if g.cash&64 else 74));return r*.2-w*.1-20*cash+3*(a!=0)+rng.random()*9
 a,w,_=max(cs,key=val);return a,w

FIELDS=['seed','opening','split','economy','strategy','horizon','threshold','penalty_value','wait_offset','initial_seed','active_frames','terminal_frames','complete_rounds','best_final','censored','censored_score','censored_age','spend','cash_penalty','cash_events','losses','lost_items','lost_full','full_acquired','full_attempt_abandoned','paid1','paid2','paid3','paid4','rival1_pay','rival2_pay','rival1_items','rival2_items','rival1_wait_max','rival2_wait_max','stockout_frames','stock_available_mean','contended','cash_spawns','cash_expirations','plans','plan_success','plan_frames','tape_sha256']
def run(eco,strategy,opening,T=H,threshold=256,penalty=5,wait_offset=0,initial_seed=167,save=True,prices=None):
 a,n,seed=OPEN[opening];rng=random.Random(seed);g=Game(EC[eco] if prices is None else prices,threshold,penalty,wait_offset,initial_seed);tape=bytearray([0]);prefix=[a]*n;queue=list(prefix);stats=collections.Counter();rounds=[];events=[];lastpos=g.rpos.copy();wait=[0,0];waitmax=[0,0];avail=0;start=1;ractive=0;rloss=0;rspend=0;rcash=0;rdrop=0;rpay=[0]*4;rivals=[0,0];loaded_age=0;stuck=0;plans=[];nextplan=0;plan_limit=2;round_start=1;last_action=0
 def close_round(completed):
  return dict(economy=eco,strategy=strategy,opening=opening,seed=seed,split='development' if opening<6 else 'holdout',threshold=threshold,penalty_value=penalty,wait_offset=wait_offset,initial_seed=initial_seed,round=g.round,completed=int(completed),start_frame=round_start,end_frame=g.t,active_frames=ractive,score=g.score,record=g.record,spend=rspend,cash_penalty=rcash,losses=rloss,lost_items=rdrop,pay1=rpay[0],pay2=rpay[1],pay3=rpay[2],pay4=rpay[3])
 while len(tape)<T:
  if g.mode:queue=[];action=5 if g.fatal>=60 else 0
  else:
   if not queue:
    if strategy=='full_planned' and len(plans)<plan_limit and g.t>=nextplan and g.pos in XY:
     p,info=plan_full(g);info.update(at=g.t,opening=opening,economy=eco);plans.append(info);stats['plan_frames']+=info['frames'];stats['plan_success']+=info['success'];nextplan=g.t+max(120,len(p)+30);queue=list(p)
    if not queue:
     action,w=agent(g,strategy,rng,loaded_age,stuck,last_action);queue=[action]*w;stuck=stuck+1 if action==0 else 0
   action=queue.pop(0)
  oldmode=g.mode;oldlife=g.lives;oldcargo=g.cargo[2];oldowner=g.owner.copy();oldrpos=g.rpos.copy();oldc=g.contention;oldround=g.round;g.step(action);tape.append(action);last_action=action
  if not oldmode:
   stats['active_frames']+=1;ractive+=1
   if g.cargo[2]:loaded_age+=1
   else:loaded_age=0
   if g.cargo[2]==4 and oldcargo<4:stats['full_acquired']+=1
   if g.last_pay_size:
    sz=g.last_pay_size;val=sum(p for i,p in enumerate(g.prices) if g.last_pay_mask>>i&1);stats['paid'+str(sz)]+=1;stats['spend']+=val;rspend+=val;rpay[sz-1]+=1;events.append([g.t,g.round,'pay',g.last_pay_mask,sz,val,g.score])
    if sz<4 and strategy.startswith('full'):stats['full_attempt_abandoned']+=1
    assert not(strategy in ('full_strict','full_planned') and sz<4),(strategy,opening,g.t)
   if g.last_cash:stats['cash_events']+=1;stats['cash_penalty']+=penalty;rcash+=penalty;events.append([g.t,g.round,'cash',0,0,penalty,g.score])
   if g.lives<oldlife:
    stats['losses']+=1;stats['lost_items']+=g.last_drop;stats['lost_full']+=g.last_drop==4;rloss+=1;rdrop+=g.last_drop;events.append([g.t,g.round,'loss',sum((v==3)<<i for i,v in enumerate(oldowner)),g.last_drop,0,g.score])
    if strategy.startswith('full') and 0<oldcargo:stats['full_attempt_abandoned']+=1
   for j in (0,1):
    stats[f'rival{j+1}_pay']+=bool(g.last_rpay[j]);stats[f'rival{j+1}_items']+=g.last_rpay[j];wait[j]=wait[j]+1 if oldrpos[j]==g.rpos[j] else 0;waitmax[j]=max(waitmax[j],wait[j]);rivals[j]+=g.last_rpay[j]
   stats['cash_spawns']+=g.last_spawn;stats['cash_expirations']+=g.last_expire;stats['contended']+=(g.contention-oldc)&255;stats['stockout_frames']+=not any(v==0 for v in g.owner);avail+=g.owner.count(0)
   if g.mode:rounds.append(close_round(True));events.append([g.t,g.round,'final',0,0,0,g.score]);queue=[]
  else:
   stats['terminal_frames']+=1
   if not g.mode:
    ractive=rloss=rspend=rcash=rdrop=loaded_age=stuck=0;rpay=[0]*4;rivals=[0,0];round_start=g.t+1;wait=[0,0];events.append([g.t,g.round,'restart',0,0,0,g.score]);queue=[]
 if not g.mode:rounds.append(close_round(False))
 complete=[r for r in rounds if r['completed']];censored=not g.mode
 row=dict(seed=seed,opening=opening,split='development' if opening<6 else 'holdout',economy=eco,strategy=strategy,horizon=T,threshold=threshold,penalty_value=penalty,wait_offset=wait_offset,initial_seed=initial_seed,complete_rounds=len(complete),best_final=min((r['score'] for r in complete),default=None),censored=int(censored),censored_score=g.score if censored else None,censored_age=ractive if censored else None,rival1_wait_max=waitmax[0],rival2_wait_max=waitmax[1],stock_available_mean=avail/max(1,stats['active_frames']),plans=len(plans),tape_sha256=hashlib.sha256(tape).hexdigest());row.update({k:stats[k] for k in FIELDS if k not in row});assert row['best_final']==g.record,(row,g.record);assert stats['active_frames']+stats['terminal_frames']==T-1
 if save:
  tag=f'{eco}_{strategy}_{opening:02d}_t{threshold}_p{penalty}_w{wait_offset}_s{initial_seed}';d=O/'tapes';d.mkdir(exist_ok=True);(d/(tag+'.bin')).write_bytes(tape);(d/(tag+'.json')).write_text(json.dumps(dict(summary=row,plans=plans,events=events),separators=(',',':')))
 return row,rounds,events

def write_csv(path,rows):
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def group(rows,rounds):
 out=[]
 for keys,rs in itertools.groupby(sorted(rows,key=lambda x:(x['economy'],x['strategy'],x['split'],x['threshold'],x['penalty_value'],x['wait_offset'],x['initial_seed'])),key=lambda x:(x['economy'],x['strategy'],x['split'],x['threshold'],x['penalty_value'],x['wait_offset'],x['initial_seed'])):
  q=list(rs);e,s,sp,th,pe,wo,iseed=keys;rr=[r for r in rounds if (r['economy'],r['strategy'],r['split'],r['threshold'],r['penalty_value'],r['wait_offset'],r['initial_seed'])==keys];comp=[r for r in rr if r['completed']];cens=[r for r in rr if not r['completed']];recs=[r['best_final'] for r in q if r['best_final'] is not None];z=dict(economy=e,strategy=s,split=sp,threshold=th,penalty_value=pe,wait_offset=wo,initial_seed=iseed,runs=len(q),unique_tapes=len(set(r['tape_sha256'] for r in q)),completed_rounds=len(comp),censored_rounds=len(cens),sessions_with_record=len(recs),mean_final=st.mean(r['score'] for r in comp) if comp else None,median_final=st.median(r['score'] for r in comp) if comp else None,mean_best_final=st.mean(recs) if recs else None,median_best_final=st.median(recs) if recs else None,min_final=min((r['score'] for r in comp),default=None),mean_completed_survival=st.mean(r['active_frames'] for r in comp) if comp else None,mean_censored_survival=st.mean(r['active_frames'] for r in cens) if cens else None,mean_censored_score=st.mean(r['score'] for r in cens) if cens else None)
  for k in ('active_frames','spend','cash_penalty','cash_events','losses','lost_items','lost_full','full_acquired','full_attempt_abandoned','paid1','paid2','paid3','paid4','rival1_pay','rival2_pay','rival1_items','rival2_items','rival1_wait_max','rival2_wait_max','stockout_frames','stock_available_mean','contended','cash_spawns','cash_expirations','plans','plan_success','plan_frames'):z[k]=sum(r[k] for r in q)
  z['stock_available_mean']/=len(q);z['net_per_active_frame']=(z['cash_penalty']-z['spend'])/max(1,z['active_frames']);out.append(z)
 return out
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'primary';start=time.time();rows=[];rounds=[];write_csv(O/'static_tours.csv',static_report())
 if mode=='pilot':
  combos=[('A_base',s,i,256,5,0,167) for s in STRATS for i in [0,6,9]]
 elif mode=='primary':combos=[(e,s,i,256,5,0,167) for e,s,i in itertools.product(EC,STRATS,range(12))]
 elif mode=='sensitivity':
  # Separate factor axes (never claim these are native ROMs). Hold prices B, compare A on same mechanics.
  combos=[(e,s,i,th,p,w,iseed) for e,s,i,(th,p,w,iseed) in itertools.product(('A_base','B_distance'),('value_single','mixed','full_strict'),range(6,12),[(512,5,0,167),(1024,5,0,167),(256,3,0,167),(256,8,0,167),(256,5,-12,167),(256,5,4,167),(256,5,0,71),(256,5,0,213)])]
 else:raise ValueError(mode)
 for j,(e,s,i,th,p,w,iseed) in enumerate(combos):
  a,b,_=run(e,s,i,H,th,p,w,iseed);rows.append(a);rounds+=b
  if j%12==11 or j==len(combos)-1:print(mode,j+1,'/',len(combos),'sec',round(time.time()-start,1),'full',sum(r['paid4'] for r in rows),flush=True);write_csv(O/(mode+'_runs.csv'),rows);write_csv(O/(mode+'_rounds.csv'),rounds);write_csv(O/(mode+'_groups.csv'),group(rows,rounds))
