#!/usr/bin/env python3
"""Baseline replay and snapshot qualification; no RAM writes in capture mode."""
from pathlib import Path
import sys,json,hashlib
from health2_geometry import actor,contacts,expected_hit,point
from stella import Stella,RESET,NEUTRAL
from stella_maze import verify,score
rom,core,mode,tape,out=sys.argv[1:6];m=Stella(core,rom,False);out=Path(out);events=[];counts={};indices=list(range(32))+list(range(0x2e,0x36))+[0x53,0x54]+list(range(0x55,0x5a))+[0x5d,0x5e]+list(range(0x6b,0x71))+[0x75,0x76]
if mode=='capture':
 data=Path(tape).read_bytes()[:int(sys.argv[6])];prev=None;states=bytearray()
 for i,a in enumerate(data):
  m.step(a);r=list(m.ram);states.extend(r[j] for j in indices)
  if i>10 and prev[30]==0 and r[30] in (0,1) and a!=RESET and prev[19]<=1:
   # All old opposite midpoint misses, independent state capture.
   for j in range(1,5):
    p,q,f=actor(prev,0);u,v,g=actor(prev,j);P,Q,F=actor(r,0);U,V,G=actor(r,j)
    if f==g==3 and F==G==4 and (p,q)==(v,u) and (P,Q,U,V)==(p,q,u,v) and r[18]==prev[18]:
     events.append(dict(frame_from=i-1,frame_to=i,rival=j,old=prev,new=r,action=a))
  prev=r
 out.with_suffix('.states').write_bytes(states);counts['frames']=len(data)
elif mode=='snapshots':
 for _ in range(20):m.step(NEUTRAL)
 for file in tape.split(','):
  for ev in json.loads(Path(file).read_text())['events']:
   for j in indices:m.ram[j]=ev['old'][j]
   old=list(m.ram);m.step(ev['action']);r=list(m.ram);verify(r)
   assert expected_hit(old,r) and r[18]==old[18]-1 and r[19]==60 and r[13]==0 and score(r)==score(old),(file,ev,r[:32])
   assert point(actor(r,0))==point(actor(ev['new'],0)),(file,ev,r[:32]);events.append(dict(source=Path(file).name,frame_from=ev['frame_from'],frame_to=ev['frame_to'],rival=ev['rival'],old_lives=old[18],new_lives=r[18],grace=r[19],old_actor=actor(old,0),new_actor=actor(r,0),old_rival=actor(old,ev['rival']),new_rival=actor(r,ev['rival'])))
 counts['repaired_snapshots']=len(events)
elif mode=='prefix':
 data=Path(tape).read_bytes();baseline=Path(sys.argv[6]).read_bytes();prev=None
 for i,a in enumerate(data):
  m.step(a);r=list(m.ram)
  if bytes(r[j] for j in indices)!=baseline[i*len(indices):(i+1)*len(indices)]:
   assert expected_hit(prev,r) and r[18]==prev[18]-1 and r[19]==60,(i,prev,r)
   events.append(dict(first_divergence=i,old=prev,new=r));break
  prev=r
 counts['matching_prefix_frames']=i;counts['matching_prefix_state_bytes']=i*len(indices)
m.close();result=dict(mode=mode,rom_sha256=hashlib.sha256(Path(rom).read_bytes()).hexdigest(),counts=counts,events=events);out.write_text(json.dumps(result,indent=2));print(json.dumps(dict(mode=mode,counts=counts,event_count=len(events)),indent=2))
