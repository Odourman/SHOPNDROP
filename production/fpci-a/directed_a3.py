from run_native import *
import itertools
DNAME='A3_classic_C15';S=syms(DNAME); cmds=['STEP FRAME','BREAK SP 0xf3']; cases=[]
def poke(k,v,i=0):cmds.append(f'POKE 0x{S[k]+i:04x} 0x{v:02x}')
def case(name,owners=(0,0,0),positions=((124,44),(36,26),(124,152)),fire=2,expected=None,score=(0,0),grace=0,latched=0,held=0):
 for k,v in dict(runFlag=0,demo=0,fireInject=fire,fireHeld=held,lives=3,grace=grace,latched=latched,timerFault=0,minTimer=255,scoreLo=score[0],scoreHi=score[1]).items():poke(k,v)
 for i,(x,y) in enumerate(positions):poke('px',x,i);poke('py',y,i);poke('owner',owners[i],i)
 cmds.extend(['STEP FRAME','TV FRAME','RAM']);cases.append(dict(name=name,expected=expected,positions=positions,owners=owners))
for o in itertools.product(range(4),repeat=3):
 if any(o.count(i)>2 for i in [1,2,3]):continue
 case('ownership',o,expected=dict(owner=list(o),stock=sum(1<<i for i,v in enumerate(o) if v==0),cargo=[o.count(i) for i in [1,2,3]],lives=3))
for name,o,pos,fire,held,exp in [
 ('pickup',(0,0,0),(124,44),1,0,dict(owner=[1,0,0])),('held',(0,0,0),(124,44),1,1,dict(owner=[0,0,0])),('full',(0,1,1),(124,44),1,0,dict(owner=[0,1,1])),('unavailable',(2,0,0),(124,44),1,0,dict(owner=[2,0,0])),('offzone',(0,0,0),(80,44),1,0,dict(owner=[0,0,0])),('wallaxis',(0,0,0),(120,42),1,0,dict(owner=[0,0,0])),('checkout',(1,1,0),(80,174),1,0,dict(owner=[0,0,0],scoreLo=8,scoreHi=0)),('empty',(0,0,0),(80,174),1,0,dict(scoreLo=0,scoreHi=0)),('release',(0,0,0),(124,44),2,1,dict(fireHeld=0)),('repress',(0,0,0),(124,44),1,0,dict(owner=[1,0,0]))]:
 case(name,o,(pos,(36,26),(124,152)),fire,exp,held=held)
for i in [1,2]:
 for axis in ['x','y']:
  for delta in range(-8,9):
   p=[(80,44),(36,26),(124,152)];p[i]=(80+delta,44) if axis=='x' else (80,44+delta)
   dy=abs((p[i][1]&254)+(i==2)-(44&254));dx=abs(p[i][0]-80);hit=dy<6 and dx<(7 if i==2 else 6)
   case(f'core{i}_{axis}_{delta}',(1,2,3),p,expected=dict(lives=2 if hit else 3,owner=[0,2,3] if hit else [1,2,3],scoreLo=0))
case('contact_before_checkout',(1,1,3),((80,174),(80,174),(124,152)),1,dict(owner=[0,0,3],lives=2,scoreLo=0,hitNow=1))
case('grace',(1,2,3),((80,44),(80,44),(124,152)),2,dict(owner=[1,2,3],lives=3,grace=19),grace=20)
case('latch',(1,2,3),((80,44),(80,44),(124,152)),2,dict(owner=[1,2,3],lives=3),latched=1)
case('saturation',(1,1,0),((80,174),(36,26),(124,152)),1,dict(owner=[0,0,0],scoreLo=0,scoreHi=160),score=(0x99,0x99))
a,b,e,log=run(DNAME,cmds,'directed',180)
assert len(a)==len(b)==len(cases),(len(a),len(b),len(cases),e)
for c,r,l in zip(cases,a,b):
 obs={k:(list(r[S[k]-128:S[k]-128+3]) if k in ['px','py','cargo','owner'] else r[S[k]-128]) for k in ['px','py','cargo','owner','stock','lives','scoreLo','scoreHi','grace','latched','hitNow','fireHeld','timerFault','minTimer']};c['observed']=obs;c['raster']=l;c['pass']=all(obs[k]==v for k,v in c['expected'].items()) and l==262 and not obs['timerFault'] and obs['px']==[p[0] for p in c['positions']] and obs['py']==[p[1] for p in c['positions']]
result={'cases':cases,'errors':e,'passed':sum(c['pass'] for c in cases),'total':len(cases),'minTimer':min(c['observed']['minTimer'] for c in cases)}
(D/DNAME/'directed.json').write_text(json.dumps(result,indent=2));print({k:v for k,v in result.items() if k!='cases'});print([(c['name'],c['expected'],c['observed'],c['raster']) for c in cases if not c['pass']][:10])
