from campaign import *
import itertools
# Debugger injects actual INPT4 read latch at the BIT instruction of exact unmodified candidate.
# This is not a physical FIRE event. Verify PC and status after each injection.
cmd=[];cases=[];sequences=[]
def case(name,owners=(0,0,0),positions=((20,98),(20,40),(140,160)),routes=(0,4,19),fire=True,held=0,score=(0,0),best=(0,0),grace=0,latched=0,lives=3,frm=0,exp=None):
 global cmd
 cmd=['STEP FRAME','STEP FRAME']
 for k,v in dict(mode=0,fireHeld=held,lives=lives,grace=grace,latched=latched,timerFault=0,minTimer=255,turnReq=255,turnTime=0,moving=0,soundTime=0,lastEvent=0,scoreLo=score[0],scoreHi=score[1],bestLo=best[0],bestHi=best[1],frame=frm,ready=0).items():cmd.append(poke(k,v))
 for i,(x,y) in enumerate(positions):
  for k,v in [('px',x),('py',y),('route',routes[i]),('phase',0),('dir',0),('owner',owners[i])]:cmd.append(poke(k,v,i))
 # recompute previous-frame cargo explicitly for collision drop cue; actual owner invariant tested in final state
 for i in range(3):cmd.append(poke('cargo',owners.count(i+1),i))
 cmd.extend(stick());sequences.append((cmd[:],fire));cases.append(dict(name=name,owners=owners,positions=positions,fire=fire,held=held,expected=exp or {}))
# exact shelf/till, held/rearm, stock/capacity, offzone and no-through-axis
for i,t in enumerate(g['targets'][:3]):
 p=tuple(nodes[t]);o=[0,0,0];o[i]=1;case(f'pickup_{i}',positions=(p,(20,40),(140,160)),exp={'owner':o,'newEvent':1,'fireHeld':1})
case('held',held=1,exp={'owner':[0,0,0],'newEvent':0,'fireHeld':1})
case('release',held=1,fire=False,exp={'owner':[0,0,0],'newEvent':0,'fireHeld':0})
case('full',(1,0,1),exp={'owner':[1,0,1],'newEvent':5})
case('unavailable',(0,2,0),exp={'owner':[0,2,0],'newEvent':6})
case('offzone',positions=((60,62),(20,40),(140,160)),exp={'owner':[0,0,0],'newEvent':0})
case('no_through_axis',positions=((24,94),(20,40),(140,160)),exp={'owner':[0,0,0],'newEvent':0})
till=(60,174)
for o,price in [((1,0,0),5),((0,1,0),3),((0,0,1),2),((1,1,0),8),((1,0,1),7),((0,1,1),5)]:
 case('pay_'+str(o),o,(till,(20,40),(140,160)),exp={'owner':[0,0,0],'scoreLo':price,'scoreHi':0,'bestLo':price,'bestHi':0,'newEvent':2})
case('empty_pay',positions=(till,(20,40),(140,160)),exp={'scoreLo':0,'newEvent':8})
case('best_retained',(0,0,1),(till,(20,40),(140,160)),best=(0x20,0),exp={'scoreLo':2,'bestLo':0x20,'newEvent':2})
case('saturation',(1,1,0),(till,(20,40),(140,160)),score=(0x99,0x99),exp={'owner':[0,0,0],'scoreLo':0,'scoreHi':0xa0,'bestHi':0xa0})
case('saturation_hold',(0,0,1),(till,(20,40),(140,160)),score=(0,0xa0),best=(0,0xa0),exp={'scoreLo':0,'scoreHi':0xa0})
case('contact_before_pay',(1,1,3),(till,(60,172),(140,160)),routes=(0,17,19),score=(8,0),exp={'owner':[0,0,3],'lives':2,'hitNow':1,'scoreLo':8,'newEvent':7})
case('grace',(1,2,3),(till,(60,172),(140,160)),routes=(0,17,19),fire=False,grace=20,exp={'owner':[1,2,3],'lives':3,'grace':19,'hitNow':0})
case('latch',(1,2,3),(till,(60,172),(140,160)),routes=(0,17,19),fire=False,latched=1,exp={'owner':[1,2,3],'lives':3,'hitNow':0})
case('fatal',(1,2,3),(till,(60,172),(140,160)),routes=(0,17,19),lives=1,score=(8,0),exp={'owner':[0,2,3],'lives':0,'mode':3,'hitNow':1,'scoreLo':8,'bestLo':8,'newEvent':4})
# contention, replan and payment. Same-frame tie order alternates by frame parity.
for frm in [0,1]:
 case('CPU_contend_'+str(frm),(0,1,1),((60,174),(140,26),(140,26)),routes=(0,3,3),fire=False,frm=frm,exp={'owner':[3 if frm==0 else 2,1,1],'scoreLo':0,'lives':3})
case('CPU_fill_first',(0,2,1),((60,174),(140,26),(140,160)),routes=(0,3,19),fire=False,exp={'owner':[2,2,1],'scoreLo':0})
case('CPU_full_pay',(2,2,1),((20,62),till,(140,160)),routes=(0,17,19),fire=False,exp={'owner':[0,0,1],'scoreLo':0})
case('CPU_partial_pay_stockout',(2,1,3),((20,62),till,(140,160)),routes=(0,17,19),fire=False,exp={'owner':[0,1,3],'scoreLo':0})
case('CPU_replan_unavailable',(1,2,0),((60,174),(140,26),(140,160)),routes=(0,3,19),fire=False,exp={'owner':[1,2,0],'scoreLo':0})
# Each case has a short SCRIPT for initialization, then direct RUN to exact INPT4 read.
import concurrent.futures
E=D/'transactions_RC4_clean_cases';E.mkdir(exist_ok=True)
def execute(pair):
 i,(init,fire)=pair;sc=E/f'{i:03}.script';sc.write_text('\n'.join(init)+'\n');vals={int(a,16):int(b,16) for a,b in (z.split()[1:] for z in init if z.startswith('POKE '))}; groups=[]
 for a,v in sorted(vals.items()):
  if groups and groups[-1][0]+len(groups[-1][1])==a:groups[-1][1].append(v)
  else:groups.append((a,[v]))
 init=['STEP FRAME','STEP FRAME']+['POKE 0x%04x '%a+' '.join('0x%02x'%v for v in vs) for a,vs in groups];cmd=init+[f'BREAK PC 0x{S["ReadFire"]+4:04x} & BANK 0','RUN','CPU','POKE 0x0c '+('0x00' if fire else '0x80'),'STEP INSTRUCTION','CPU','STEP FRAME','TV FRAME','RAM','QUIT'];(E/f'{i:03}.input').write_text('\n'.join(cmd)+'\n');chunks=[];block=''
 for line in cmd:
  line+='\n'
  if len(block)+len(line)>256:chunks.append(block+'\n'*(256-len(block)));block=''
  block+=line
 wire=''.join(chunks)+block
 p=subprocess.run([str(G),'headless',str(R/'fixture_F6.bin')],input=wire,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=25);(E/f'{i:03}.log').write_text(p.stdout);assert p.returncode==0
 out=[];buf=[]
 for m in RAMROW.finditer(p.stdout):
  off=int(m.group(1),16);data=bytes.fromhex(m.group(2));assert len(data)==16
  if off==0:buf=[]
  assert off==len(buf);buf.extend(data)
  if len(buf)==128:out.append(bytes(buf));buf=[]
 b=[int(x) for x in re.findall(r'total: (\d+)',p.stdout)];pc=re.findall(r'PC=([0-9a-f]{4})',p.stdout);e=[x for x in p.stdout.splitlines() if x.startswith('* ')];assert len(out)==len(b)==1 and len(pc)==2,(i,len(out),len(b),pc,e);assert all(int(x,16)==S['ReadFire']+4+j*2 for j,x in enumerate(pc));return sample(out[0],b[0]),e
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:rs=list(pool.map(execute,enumerate(sequences)))
for c,(o,e) in zip(cases,rs):
 c['observed']=o;c['errors']=e;c['pass']=all(o[k]==v for k,v in c['expected'].items()) and o['raster']==262 and not o['timerFault'] and o['minTimer']>1 and not e
res=dict(total=len(cases),passed=sum(c['pass'] for c in cases),minTimer=min(c['observed']['minTimer'] for c in cases),failures=[c for c in cases if not c['pass']]);(D/'transactions_clean.json').write_text(json.dumps(dict(summary=res,cases=cases),indent=2));print(res)
