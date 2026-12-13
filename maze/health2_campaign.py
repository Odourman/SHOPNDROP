#!/usr/bin/env python3
"""Fresh controller-output stress, independent collision oracle, per-rival progress. No RAM writes."""
import argparse,collections,json,hashlib,time,sys
from pathlib import Path
from stella_maze import Driver,verify,score
from stella import Stella,RESET
from health2_geometry import actor,contacts,node,point
p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('core');p.add_argument('profile');p.add_argument('seed',type=int);p.add_argument('target',type=int);p.add_argument('out');a=p.parse_args();out=Path(a.out)
m=Stella(a.core,a.rom,False);driver=Driver(a.profile,a.seed);counts=collections.Counter();prev=None;tape=bytearray();events=[];misses=[];pick=[0]*4;pay=[0]*4;gap=[0]*4;loaded=[0]*4;station=[0]*4;maxgap=[0]*4;maxload=[0]*4;maxstation=[0]*4;longest=[None]*4;frame=0;started=time.monotonic()
# Actual profile inputs depend on RAM only for explicitly designated profiles.
def save(status):
 result=dict(status=status,rom_sha256=hashlib.sha256(Path(a.rom).read_bytes()).hexdigest(),profile=a.profile,seed=a.seed,controller_only=a.profile in ('random','rapid'),frames=frame,counts=dict(counts),pickups=pick,checkouts=pay,max_no_checkout_interval=maxgap,max_loaded_interval=maxload,max_stationary_interval=maxstation,longest_loaded=longest,events=events,mismatches=misses,tape_sha256=hashlib.sha256(tape).hexdigest(),seconds=time.monotonic()-started)
 out.with_suffix('.json').write_text(json.dumps(result,indent=2));out.with_suffix('.bin').write_bytes(tape);print(a.profile,frame,dict(counts),flush=True)
while counts['active']<a.target:
 action=driver.decide(list(m.ram) if a.profile not in ('random','rapid') else None,frame);tape.append(action);m.step(action);r=list(m.ram);frame+=1
 if frame<11:prev=r;continue
 verify(r);counts['invariant_frames']+=1;counts['active']+=r[30]==0
 if prev[30]==0 and r[30] in (0,1) and action!=RESET:
  counts['continuous_active_transitions']+=1
  # In the original contract a contact at the same nearest tile counts; in
  # addition solve exact simultaneous swept motion for any legal passage.
  who=contacts(prev,r);hit=bool(who and prev[19]<=1);actual=r[18]==prev[18]-1
  counts['oracle_contacts']+=bool(who);counts['oracle_hits']+=hit;counts['actual_hits']+=actual;counts['protected_contacts']+=bool(who and prev[19]>1)
  if hit!=actual or actual and (r[19]!=60 or r[13]!=0 or score(r)!=score(prev)):
   misses.append(dict(frame=frame,old=prev,new=r,action=action,oracle=who,hit=hit,actual=actual));counts['mismatch']+=1;save('FAIL');raise AssertionError(misses[-1])
  if actual and len(events)<100:
   events.append(dict(frame=frame,old_lives=prev[18],new_lives=r[18],rivals=who,old_player=actor(prev,0),new_player=actor(r,0),old_rivals=[actor(prev,i) for i in who],new_rivals=[actor(r,i) for i in who],old_grace=prev[19],old_load=prev[13]))
  if r[30]==0:
   counts['stage3_frames']+=r[94]>=12
   for j in range(4):
    diff=r[14+j]-prev[14+j];pick[j]+=diff>0;pay[j]+=diff<0;gap[j]=0 if diff<0 else gap[j]+1;maxgap[j]=max(maxgap[j],gap[j]);loaded[j]=loaded[j]+1 if r[14+j]>0 and diff>=0 else 0
    if loaded[j]>maxload[j]:maxload[j]=loaded[j];longest[j]=dict(frame=frame,cargo=r[14+j],position=actor(r,j+1),round_clock=r[20])
    station[j]=station[j]+1 if point(actor(r,j+1))==point(actor(prev,j+1)) else 0;maxstation[j]=max(maxstation[j],station[j])
  else:
   counts['game_over']+=1;gap=[0]*4;loaded=[0]*4;station=[0]*4
 else:
  gap=[0]*4;loaded=[0]*4;station=[0]*4;counts['restart_or_reset']+=r[30]==0 and (prev[30]!=0 or action==RESET)
 prev=r
 if frame%10000==0:save('RUNNING')
m.close();save('COMPLETE')
