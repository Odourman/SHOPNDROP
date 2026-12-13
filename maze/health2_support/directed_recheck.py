#!/usr/bin/env python3
import re,sys,subprocess,json,hashlib,os
from pathlib import Path
rom=Path(sys.argv[1]).resolve(); source=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(exist_ok=True,parents=True);expected=int(sys.argv[4]);g=os.environ.get('GOPHER2600','gopher2600');results=[]
for src in sorted(source.glob('opposite_*.log')):
 pokes=[f'POKE 0x{addr} {int(val,16)}' for val,addr in re.findall(r'0x([0-9a-f]{2}) poked to 0x00([0-9a-f]{2})',src.read_text())];assert len(pokes)>20
 script=out/(src.stem+'.script');script.write_text('\n'.join(['BREAK PC 0xf000 & BANK 2','RUN']+pokes+['RUN','RAM','TV FRAME','QUIT'])+'\n');p=subprocess.run([g,'headless',str(rom)],input=f'SCRIPT {script.resolve()}\n',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60);log=p.stdout;(out/src.name).write_text(log);r=[]
 for l in log.splitlines():
  if re.match(r'^000000[0-7]0 ',l):r.extend(int(x,16) for x in l.split('|')[0].split()[1:])
 assert len(r)==128 and r[18]==expected,(src,r[:32],log);results.append(dict(name=src.stem,life=r[18],grace=r[19],phase=r[108],contact=r[110],positions=r[:5],cargo=r[13:18]))
(out/'results.json').write_text(json.dumps(dict(rom_sha256=hashlib.sha256(rom.read_bytes()).hexdigest(),fixtures=results),indent=2));print(results)
