from run_native import *
import itertools
N='A3_classic_C15';S=syms(N);g=json.loads((D/'classic_geometry.json').read_text());nodes=g['nodes'];edges=g['edges'];legal=set();adj=set()
for ai,bi in edges:
 a,b=nodes[ai],nodes[bi];x,y=a;dx=(b[0]>x)-(b[0]<x);dy=(b[1]>y)-(b[1]<y);legal.add((x,y))
 while (x,y)!=tuple(b):
  q=(x+dx,y+dy);adj.add(((x,y),q));adj.add((q,(x,y)));legal.add(q);x,y=q
# Native Gopher controller path, no POKE of SWCHA or INPT4. Positions only injected in directed suites.
get=lambda r,k,n=1:list(r[S[k]-128:S[k]-128+n]) if n!=1 else r[S[k]-128]
def sample(r,l):
 return dict(raster=l,**{k:get(r,k,3) for k in ['px','py','cargo','owner','route','dir','phase']},**{k:get(r,k) for k in ['lives','grace','latched','hitNow','fireHeld','contactDuring','scoreLo','scoreHi','minTimer','timerFault','zone','stock','newEvent']})
cmd=['STEP FRAME','BREAK SP 0xf3']; labels=[]
def stick(*args):
 for arg in args:
  if arg not in ('FIRE','NOFIRE'):cmd.append('STICK LEFT '+arg)
def frame(label,n=1):
 for i in range(n):cmd.extend(['STEP FRAME','TV FRAME','RAM']);labels.append(label)
# Natural movement from cold reset: right to VHS, FIRE hold, then down and left to checkout.
stick('RIGHT');frame('right',88);stick('NORIGHT');frame('neutral_at_shelf',5);stick('FIRE');frame('pause_at_shelf',20);stick('NOFIRE');frame('release',3);stick('DOWN');frame('down',27);stick('NODOWN','LEFT');frame('left_to_till',88);stick('NOLEFT');frame('neutral_till',5);stick('FIRE');frame('pause_at_till',20);stick('NOFIRE');frame('release2',3);stick('RIGHT');frame('reverse_right',20);stick('NORIGHT','LEFT');frame('reverse_left',20);stick('NOLEFT');frame('neutral',10)
a,b,e,log=run(N,cmd,'natural_stick',120);assert len(a)==len(b)==len(labels),(len(a),len(b),len(labels),e)
obs=[dict(label=k,**sample(r,l)) for k,r,l in zip(labels,a,b)];bad=[]
for j,o in enumerate(obs):
 for i in range(3):
  p=(o['px'][i],o['py'][i]);
  if p not in legal:bad.append([j,i,'illegal',p])
  if j:
   prev=(obs[j-1]['px'][i],obs[j-1]['py'][i]);
   if p!=prev and (prev,p) not in adj:bad.append([j,i,'illegal step',prev,p])
assert not bad,bad[:10]
summary={'frames':len(obs),'errors':e,'illegal':bad,'raster':dict(collections.Counter(o['raster'] for o in obs)),'minTimer':min(o['minTimer'] for o in obs),'faults':max(o['timerFault'] for o in obs),'segments':{}}
for k in dict.fromkeys(labels):
 ss=[x for x in obs if x['label']==k];summary['segments'][k]={'start':ss[0],'end':ss[-1],'player_distinct':len(set(zip((s['px'][0] for s in ss),(s['py'][0] for s in ss)))),'events':dict(collections.Counter(x['newEvent'] for x in ss))}
(D/N/'natural_stick.json').write_text(json.dumps({'summary':summary,'states':obs},indent=2));print('natural:',{k:v for k,v in summary.items() if k!='segments'});print([(k,v['start']['px'][0],v['start']['py'][0],v['end']['px'][0],v['end']['py'][0],v['end']['owner'],v['end']['scoreLo'],v['events']) for k,v in summary['segments'].items()])
# Directed geometry: every node + near boundary and middle of each edge, every cardinal direction.
# Isolated initial conditions injected; CPU positions/route/phase set to normal reset state; actual emulated controller input.
centers=set(tuple(p) for p in nodes)
for i,j in edges:
 a,b=nodes[i],nodes[j];dx=(b[0]>a[0])-(b[0]<a[0]);dy=(b[1]>a[1])-(b[1]<a[1]);centers.update([(a[0]+dx,a[1]+dy),(b[0]-dx,b[1]-dy),((a[0]+b[0])//2,(a[1]+b[1])//2)])
cmd=['STEP FRAME','BREAK SP 0xf3'];cases=[]
def poke(k,v,i=0):cmd.append(f'POKE 0x{S[k]+i:04x} 0x{v:02x}')
for p in sorted(centers):
 for key,dx,dy in [('RIGHT',1,0),('LEFT',-1,0),('UP',0,-1),('DOWN',0,1)]:
  for k,v in dict(runFlag=1,demo=0,fireInject=0,fireHeld=0,lives=3,grace=90,latched=0,timerFault=0,minTimer=255).items():poke(k,v)
  for i,q in enumerate([p,(36,26),(124,44)]):
   poke('px',q[0],i);poke('py',q[1],i);poke('route',0,i);poke('phase',11 if i==0 else 0,i);poke('owner',0,i)
  cmd.extend('STICK LEFT '+k for k in ('NOLEFT','NORIGHT','NOUP','NODOWN',key));cmd.extend(['STEP FRAME','TV FRAME','RAM']);q=(p[0]+dx,p[1]+dy);cases.append(dict(start=p,input=key,expected=q if (p,q) in adj else p))
a,b,e,log=run(N,cmd,'geometry_stick',180);assert len(a)==len(b)==len(cases),(len(a),len(b),len(cases),e)
for c,r,l in zip(cases,a,b):
 o=sample(r,l);c['observed']=o;c['pass']=tuple([o['px'][0],o['py'][0]])==tuple(c['expected']) and l==262 and not o['timerFault']
res={'cases':cases,'total':len(cases),'passed':sum(c['pass'] for c in cases),'centers':len(centers),'legal_centers':len(legal),'errors':e,'minTimer':min(c['observed']['minTimer'] for c in cases)}
(D/N/'geometry_stick.json').write_text(json.dumps(res,indent=2));print('geometry:',{k:v for k,v in res.items() if k!='cases'});print('failures',[c for c in cases if not c['pass']][:3])
