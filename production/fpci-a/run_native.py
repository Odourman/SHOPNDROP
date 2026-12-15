from pathlib import Path
import subprocess,re,json,collections,sys,concurrent.futures
D=Path(__file__).parent;G=Path((D.parent/'kitpath').read_text().strip())/'bin/gopher2600'
RAMROW=re.compile(r'^([0-9a-f]{8})  (.*?)  \|',re.M)
def syms(d,bank=0):
 return {m.group(1):int(m.group(2),16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]{4})\s', (D/d/f'bank{bank}_first.sym').read_text(),re.M)}
def run(d,commands,stem,timeout=120):
 p=D/d;sc=p/(stem+'.script');sc.write_text('\n'.join(commands+['QUIT'])+'\n');r=subprocess.run([str(G),'headless',str(p/'fixture_F6.bin')],input='SCRIPT '+str(sc)+'\n',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=timeout);(p/(stem+'.log')).write_text(r.stdout)
 assert r.returncode==0,(d,r.returncode,r.stdout[-1000:]);snap=[];buf=[]
 for m in RAMROW.finditer(r.stdout):
  off=int(m.group(1),16);data=bytes.fromhex(m.group(2));assert len(data)==16
  if off==0:buf=[]
  assert off==len(buf);buf.extend(data)
  if len(buf)==128:snap.append(bytes(buf));buf=[]
 raster=[int(x) for x in re.findall(r'total: (\d+)',r.stdout)]
 errs=[x for x in r.stdout.splitlines() if x.startswith('* ') or ('SP->' in x and not x.startswith('break on SP->'))]
 return snap,raster,errs,r.stdout

def campaign(d,n):
 S=syms(d);get=lambda r,k,n=1:list(r[S[k]-128:S[k]-128+n]) if n!=1 else r[S[k]-128]
 c=['STEP FRAME','TV FRAME','BREAK SP 0xf3']
 for i in range(n):c+=['STEP FRAME','TV FRAME','RAM']
 a,b,e,log=run(d,c,'campaign',120);keys=['scoreLo','scoreHi','frame','stock','renderMode','minTimer','timerFault','zone','lastEvent','profile','newEvent'];states=[]
 for i,(r,l) in enumerate(zip(a,b[1:])):
  q={k:get(r,k) for k in keys};q.update(i=i+1,raster=l,**{k:get(r,k,3) for k in ['px','py','cargo','owner','route','dir','phase']});states.append(q)
 out=dict(d=d,frames=len(states),cold=b[0],raster=dict(collections.Counter(b[1:])),timerFault=max(x['timerFault'] for x in states),minTimer=min(x['minTimer'] for x in states),renderModes=dict(collections.Counter(x['renderMode'] for x in states)),stocks=dict(collections.Counter(x['stock'] for x in states)),owners=len(set(tuple(x['owner']) for x in states)),errors=e,states=states)
 (D/d/'campaign.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k!='states'},flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as p:list(p.map(lambda d:campaign(d,int(sys.argv[1])),sys.argv[2:]))
