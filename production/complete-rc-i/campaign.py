import pathlib,subprocess,re,json,collections,itertools,sys
D=pathlib.Path(__file__).parent;R=D/'RC4';K=pathlib.Path((D.parent/'kitpath').read_text().strip());G=K/'bin/gopher2600';S={m.group(1):int(m.group(2),16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]{4})\s',(R/'bank0.sym').read_text(),re.M)}
g=json.loads((R/'geometry.json').read_text());nodes=g['nodes'];edges=g['edges'];legal=set();adj=set()
for ai,bi in edges:
 a,b=nodes[ai],nodes[bi];x,y=a;dx=(b[0]>x)-(b[0]<x);dy=(b[1]>y)-(b[1]<y);legal.add((x,y))
 while (x,y)!=tuple(b):
  q=(x+dx,y+dy);adj.add(((x,y),q));adj.add((q,(x,y)));legal.add(q);x,y=q
RAMROW=re.compile(r'^([0-9a-f]{8})  (.*?)  \|',re.M)
def poke(k,v,i=0):return f'POKE 0x{S[k]+i:04x} 0x{v:02x}'
def run(cmd,name,timeout=600):
 sc=D/(name+'.script');sc.write_text('\n'.join(cmd+['QUIT'])+'\n');p=subprocess.run([str(G),'headless',str(R/'fixture_F6.bin')],input='SCRIPT '+str(sc)+'\n',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=timeout);(D/(name+'.log')).write_text(p.stdout);assert p.returncode==0,(p.returncode,p.stdout[-1000:]);out=[];buf=[]
 for m in RAMROW.finditer(p.stdout):
  off=int(m.group(1),16);data=bytes.fromhex(m.group(2));assert len(data)==16
  if off==0:buf=[]
  assert off==len(buf);buf.extend(data)
  if len(buf)==128:out.append(bytes(buf));buf=[]
 raster=[int(x) for x in re.findall(r'total: (\d+)',p.stdout)]
 err=[x for x in p.stdout.splitlines() if x.startswith('* ') or ('SP->' in x and not x.startswith('break on SP->'))]
 return out,raster,err
get=lambda r,k,n=1:list(r[S[k]-128:S[k]-128+n]) if n!=1 else r[S[k]-128]
def sample(r,l):
 return dict(raster=l,**{k:get(r,k,3) for k in ['px','py','cargo','owner','route','dir','phase']},**{k:get(r,k) for k in ['lives','grace','latched','hitNow','fireHeld','contactDuring','scoreLo','scoreHi','bestLo','bestHi','minTimer','timerFault','zone','stock','newEvent','mode','soundTime','turnReq','turnTime','moving']})
def stick(key=None):return ['STICK LEFT '+k for k in ['NOLEFT','NORIGHT','NOUP','NODOWN']+([key] if key else [])]
frame=['STEP FRAME','TV FRAME','RAM']
# native runs from exact ROM. Mode is injected once to bypass known headless FIRE input error. Direction inputs use native emulated joystick.
def active(n):
 cmd=['STEP FRAME','STEP FRAME',poke('mode',0),'BREAK SP 0xf3']; labels=[]
 for i in range(n):
  # held directions and neutral alternate; no state reset mid-run, terminal frames counted separately
  if i%120==0:cmd+=stick(['LEFT','UP','RIGHT','DOWN',None,'RIGHT','UP','LEFT','DOWN',None][i//120%10])
  cmd+=frame
 a,b,e=run(cmd,'active_campaign');assert len(a)==len(b)==n,(len(a),len(b),e[:10]);obs=[sample(r,l) for r,l in zip(a,b)];bad=[]
 for j,o in enumerate(obs):
  for i in range(3):
   p=(o['px'][i],o['py'][i]);
   if p not in legal:bad.append([j,i,'illegal',p])
   if j and o['mode']==0:
    prev=(obs[j-1]['px'][i],obs[j-1]['py'][i]);
    if p!=prev and (prev,p) not in adj:bad.append([j,i,'illegal step',prev,p])
  if any(o['owner'].count(i)>2 for i in [1,2,3]) or o['cargo']!=[o['owner'].count(i) for i in [1,2,3]] or o['stock']!=sum(1<<i for i,v in enumerate(o['owner']) if v==0):bad.append([j,'ownership'])
 out=dict(frames=n,active=sum(o['mode']==0 for o in obs),modes=dict(collections.Counter(o['mode'] for o in obs)),raster=dict(collections.Counter(b)),minTimer=min(o['minTimer'] for o in obs),maxTimerFault=max(o['timerFault'] for o in obs),errors=e,violations=bad[:100],owner_states=len(set(tuple(o['owner']) for o in obs)),cpu_stock_changes=sum(o['owner']!=prev['owner'] for prev,o in zip(obs,obs[1:])),lives=obs[-1]['lives'],events=dict(collections.Counter(o['newEvent'] for o in obs)));(D/'active_campaign.json').write_text(json.dumps(dict(summary=out,states=obs),indent=2));print(out,flush=True)
def directed():
 centers=set(tuple(p) for p in nodes)
 for i,j in edges:
  a,b=nodes[i],nodes[j];dx=(b[0]>a[0])-(b[0]<a[0]);dy=(b[1]>a[1])-(b[1]<a[1]);centers.update([(a[0]+dx,a[1]+dy),(b[0]-dx,b[1]-dy),((a[0]+b[0])//2,(a[1]+b[1])//2)])
 cmd=['STEP FRAME','STEP FRAME','BREAK SP 0xf3'];cases=[]
 def init(p,o=(0,0,0),grace=90):
  for k,v in dict(mode=0,fireHeld=0,lives=3,grace=grace,latched=0,timerFault=0,minTimer=255,turnReq=255,turnTime=0,moving=0,soundTime=0,scoreLo=0,scoreHi=0).items():cmd.append(poke(k,v))
  for i,q in enumerate([p,(20,40),(140,160)]):
   for k,v in [('px',q[0]),('py',q[1]),('route',[0,4,19][i]),('phase',11 if i==0 else 0),('dir',0),('owner',o[i])]:cmd.append(poke(k,v,i))
 for p in sorted(centers):
  for key,dx,dy in [('RIGHT',1,0),('LEFT',-1,0),('UP',0,-1),('DOWN',0,1)]:
   init(p);cmd+=stick(key)+frame;q=(p[0]+dx,p[1]+dy)
   if (p,q) not in adj:
    q=p
    # separate bounded near-junction oracle. A perpendicular request may move one unit toward a legal nearby turn.
    candidates=[n for n in nodes if (n[1]==p[1] and dx==0 and 0<abs(n[0]-p[0])<=6) or (n[0]==p[0] and dy==0 and 0<abs(n[1]-p[1])<=8)]
    for n in candidates:
     n=tuple(n);exit=(n[0]+dx,n[1]+dy)
     a=(p[0]+(n[0]>p[0])-(n[0]<p[0]),p[1]+(n[1]>p[1])-(n[1]<p[1]))
     if (n,exit) in adj and (p,a) in adj:q=a;break
   cases.append(dict(name='direction',start=p,input=key,expected={'pos':q}))
 for o in itertools.product(range(4),repeat=3):
  if any(o.count(i)>2 for i in [1,2,3]):continue
  init((60,174),o);cmd+=stick()+frame;cases.append(dict(name='ownership',owners=o,expected=dict(owner=list(o),stock=sum(1<<i for i,v in enumerate(o) if v==0),cargo=[o.count(i) for i in [1,2,3]])))
 a,b,e=run(cmd,'directed');assert len(a)==len(b)==len(cases),(len(a),len(b),len(cases),e[:5]);
 for c,r,l in zip(cases,a,b):
  o=sample(r,l);o['pos']=(o['px'][0],o['py'][0]);c['observed']=o;c['pass']=all(o[k]==v for k,v in c['expected'].items()) and l==262 and not o['timerFault'] and o['minTimer']>1
 out=dict(total=len(cases),passed=sum(c['pass'] for c in cases),directions=sum(c['name']=='direction' for c in cases),owners=sum(c['name']=='ownership' for c in cases),legal_centers=len(legal),minTimer=min(c['observed']['minTimer'] for c in cases),errors=e,failures=[c for c in cases if not c['pass']][:10]);(D/'directed.json').write_text(json.dumps(dict(summary=out,cases=cases),indent=2));print(out,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='active':active(int(sys.argv[2]))
 else:directed()
