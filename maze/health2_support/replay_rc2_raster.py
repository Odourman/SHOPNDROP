#!/usr/bin/env python3
"""Gopher replay with explicit RESET substitution for debugger FIRE incompatibility."""
from pathlib import Path
import subprocess,os,json,re,hashlib,sys
from collections import Counter
rom=Path(sys.argv[1]);tape=Path(sys.argv[2]);n=int(sys.argv[3]);data=tape.read_bytes()[:n];G=os.environ.get('GOPHER2600','gopher2600');actions={0:'',1:'UP',2:'DOWN',3:'LEFT',4:'RIGHT'};cmd=['STEP FRAME','BREAK SP 0xf8'];prev=0
for i,a in enumerate(data):
 a=6 if a==5 else a
 if i==0:a=6
 if a!=prev:
  if prev==6:cmd.append('PANEL RELEASE RESET')
  elif prev:cmd.append('STICK LEFT NO'+actions[prev])
  if a==6:cmd.append('PANEL HOLD RESET')
  elif a:cmd.append('STICK LEFT '+actions[a])
  prev=a
 cmd.extend(['STEP FRAME','TV FRAME'])
 if i%20==19:cmd.append('RAM')
cmd+=['QUIT'];p=Path('campaign/rc2-replay-raster.script');p.write_text('\n'.join(cmd)+'\n');r=subprocess.run([G,'headless',str(rom)],input=f'SCRIPT {p}\n',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=600);o=r.stdout;Path('campaign/rc2-replay-raster.log').write_text(o)
frames=[int(x) for x in re.findall(r'total: (\d+)',o)];errors=[l for l in o.splitlines() if l.startswith('* ') or 'break on SP' in l];modes=[int(l.split('|')[0].split()[15],16) for l in o.splitlines() if re.match(r'^00000010 ',l)]
res={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(data).hexdigest(),'frames':len(frames),'raster':dict(Counter(frames)),'ram_samples':len(modes),'active_ram_samples':modes.count(0),'errors':errors,'classification':'Gopher modified controller replay; FIRE mapped to RESET; no RAM writes; stack guard; not identical Stella tape'}
Path('campaign/rc2-replay-raster.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2));assert len(frames)==len(data) and set(frames)=={262} and not errors and modes.count(0)>0
