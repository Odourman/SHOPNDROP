#!/usr/bin/env python3
"""Read-only exact controller-tape observer. Mandatory PF head marker, never exclude near P0."""
from pathlib import Path
import sys,json,hashlib
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from stella import Stella
rom=Path(sys.argv[1]);core=sys.argv[2];tape=Path(sys.argv[3]);m=Stella(core,rom,True)
xpos=[16,32,48,64,96,112,128,144];orange=(253,181,104);stats=Counter();faults=[]
for i,a in enumerate(tape.read_bytes()):
 pre=list(m.ram);m.step(a)
 if i<32 or pre[30]!=0:continue
 im=m.image
 if im is None or im.size!=(160,228):stats['geometry_other']+=1;continue
 stats['active_observed']+=1
 rivals=[pre[0x2e+j] if pre[0x32+j]&7>=4 else pre[j+1] for j in range(4)]
 crowded=len({p//8 for p in rivals})==1
 if crowded:stats['crowded_frames']+=1
 found=[]
 for who,p in enumerate(rivals,1):
  x=xpos[p%8];y=38+22*(p//8)
  cnt=sum(im.getpixel((xx,y))==orange for xx in range(x,x+4))
  # The marker is a separate PF strip with priority over P0/P1 in active mode.
  near=any(abs(p%8-q%8)<=1 and abs(p//8-q//8)<=1 for q in (pre[0],pre[0x6b]))
  stats['rival_samples']+=1
  if near:stats['near_player_samples']+=1
  if pre[19]==0:stats['dangerous_samples']+=1
  if near and pre[19]==0:stats['dangerous_near_samples']+=1
  ok=cnt==4;found.append(ok)
  if ok:
   stats['visible_markers']+=1
   if near:stats['near_visible']+=1
   if pre[19]==0:stats['dangerous_visible']+=1
   if near and pre[19]==0:stats['dangerous_near_visible']+=1
  else:
   stats['missing_markers']+=1
   if len(faults)<30:
    faults.append(dict(frame=i,actor=who,tile=p,count=cnt,grace=pre[19],near=near,origins=pre[:5],phase=pre[0x32:0x36]));im.save(f'campaign/marker-fault-{len(faults)}.png')
 if crowded and all(found):
  stats['crowded_all_visible']+=1
  if stats['crowded_all_visible']==1:im.save('campaign/rc2-crowd-exact.png')
m.close()
out={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(tape.read_bytes()).hexdigest(),'counts':dict(stats),'faults':faults,'classification':'natural controller tape; exact orange 4-pixel PF contact marker at first stripe, no near-player exclusion; not full silhouette visibility'}
Path('campaign/rc2-natural-pixels.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
