#!/usr/bin/env python3
import concurrent.futures,subprocess,re,json,sys,hashlib,os
from pathlib import Path
rom=Path(sys.argv[1]).resolve(); sym=rom.with_suffix('.sym'); out=Path(sys.argv[2]).resolve();out.mkdir(exist_ok=True,parents=True); src=Path(sys.argv[3]).resolve()
g=os.environ.get('GOPHER2600','gopher2600'); symbols={m[1]:int(m[2],16) for l in sym.read_text().splitlines() if (m:=re.match(r'^(\w+)\s+([0-9a-f]{4})\b',l))}
def run(path):
 s=path.read_text(); mapping={'f055':'WaitVB','f5b6':'VisibleEnd','f5cd':'WaitOS'}
 for old,new in mapping.items():s=s.replace(f'0x{old} & BANK 2',f'0x{symbols[new]:04x} & BANK 2')
 sp=out/path.name;sp.write_text(s);p=subprocess.run([g,'headless',str(rom)],input=f'SCRIPT {sp}\n',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=40);l=p.stdout;sp.with_suffix('.log').write_text(l)
 ts=re.findall(r'INTIM=0x([0-9a-f]+) remn=0x([0-9a-f]+).*?TIMINT=(\w+)',l);vals=[dict(intim=int(i,16),remaining=int(j,16),underflow=k=='true',conservative_cycles=max(0,(int(i,16)-1)*64+int(j,16))) for i,j,k in ts];totals=[int(v) for v in re.findall(r'total: (\d+)',l)]
 ok=len(vals)==2 and all(v['intim']>0 and not v['underflow'] for v in vals) and len(totals)==3 and totals[-2:]==[262,262] and 'break on SP' not in l and 'SP=f8' not in l
 return dict(name=path.stem,pass_=ok,timers=vals,frame_totals=totals,stack_guard='PASS' if 'break on SP' not in l and 'SP=f8' not in l else 'FAIL')
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:res=list(ex.map(run,sorted(src.glob('*.script'))))
report={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'fixtures':res};(out/'results.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert len(res)==43 and all(r['pass_'] for r in res)
