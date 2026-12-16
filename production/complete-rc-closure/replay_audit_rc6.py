import json,pathlib,collections,sys,hashlib
from native_batch_rc6 import parse,val,LEG
D=pathlib.Path(__file__).parent;R=D/'out/RC6';assert hashlib.sha256((R/'fixture_F6.bin').read_bytes()).hexdigest()=='8a0f3a9399936e88bfe4a5e459fee01e5269384537c2bfffc5aea5bed8f90074'
allsummary=[]
for i in range(4):
 B=D/f'rc6_replay{i}';p=B/'fixture_F6_dbg_batch.dump';O=D/f'long_policy{i}';source=[json.loads(l) for l in (O/'blocks.jsonl').read_text().splitlines()];lines=p.read_text().splitlines() if p.exists() else [];n=max(0,min(len(lines)//14-1,len(source)));c=collections.Counter();errors=[];prev=None;minTimer=255;active=0;fr=0;rows=[];seen=set();modes=collections.Counter();positions=[set() for _ in range(3)];max_no_cpu=[0,0];age=[0,0];bestmax=0;maxround=0;roundframes=0
 if len(lines)>=14:
  prev=parse(lines[:14]);assert prev[3]==262;fr=3
 for k in range(n):
  old=source[k];r,cpu,inp,raster,fc=parse(lines[(k+1)*14:(k+2)*14]);pr,pc,pi,ps,pf=prev;m0=val(pr,'mode');m1=val(r,'mode');num=old['n'];fr+=num;own=val(pr,'owner',3);own2=val(r,'owner',3);timer=val(r,'minTimer');minTimer=min(timer,minTimer)
  # Actual native RC6 values independently checked. RC4 is comparison oracle for unchanged logic only.
  if r.hex()!=old['ram']:errors.append([k,'RAM mismatch',r.hex(),old['ram']])
  if (fc-pf)%256!=num or fr!=old['frame']:errors.append([k,'frame_counter',fc,pf,num,fr])
  if raster!=262:errors.append([k,'raster',raster])
  if val(r,'timerFault')!=val(pr,'timerFault') or timer<=1:errors.append([k,'timer',timer,val(r,'timerFault')])
  if cpu[2]<0xf4:errors.append([k,'stack',cpu[2]])
  ds=[d for d in [old['direction'],old.get('extra_direction')] if d];sw=0xf0
  for d in ds:sw&=~{'Right':0x80,'Left':0x40,'Up':0x10,'Down':0x20}[d]
  if inp[0]&0xf0!=sw or bool(inp[12]&0x80)==old['fire']:errors.append([k,'input_pin',inp,sw,old['fire']])
  if any((r[j],r[j+3]) not in LEG for j in range(3)):errors.append([k,'illegal',list(r[:6])])
  if any(o not in range(4) for o in own2) or any(own2.count(j)>2 for j in [1,2,3]) or val(r,'cargo',3)!=[own2.count(j) for j in [1,2,3]] or val(r,'stock')!=sum(1<<j for j,o in enumerate(own2) if not o):errors.append([k,'ownership',own2])
  if errors:break
  if m0==m1==0:active+=num;roundframes+=num;c['active_blocks']+=1
  else:c['excluded_transition_frames']+=num
  c['raster_samples']+=1; modes[str(m1)]+=1;seen.add(tuple(own2))
  for j in range(3):positions[j].add((r[j],r[j+3]))
  score=val(pr,'scoreHi')*256+val(pr,'scoreLo');score2=val(r,'scoreHi')*256+val(r,'scoreLo');best=val(r,'bestHi')*256+val(r,'bestLo');bestmax=max(bestmax,best)
  if m0==0 and m1 in [0,3]:
   if score2<score:errors.append([k,'score reversal'])
   if score2>score:c['player_payment']+=1
   if val(r,'lives')<val(pr,'lives'):c['hits']+=val(pr,'lives')-val(r,'lives')
   for a,b in zip(own,own2):
    if a!=b:
     if b==1:c['player_pickup_observed']+=1
     if b in [2,3]:c['cpu_pickup_observed']+=1;c['cpu'+str(b-1)+'_pickup_observed']+=1
     if a in [2,3]:c['cpu_release_observed']+=1;c['cpu'+str(a-1)+'_release_observed']+=1
   for j in [2,3]:
    if own.count(j)>own2.count(j):c['cpu_unload_blocks']+=1;c['cpu'+str(j-1)+'_unload_blocks']+=1
   if own!=own2:c['owner_changed_blocks']+=1
   if not val(r,'stock'):c['stockout_blocks']+=1
   for j in [2,3]:
    age[j-2]=age[j-2]+num if own.count(j)<=own2.count(j) else 0;max_no_cpu[j-2]=max(max_no_cpu[j-2],age[j-2])
  if m0==0 and m1==3:c['fatal']+=1;maxround=max(maxround,roundframes);roundframes=0;age=[0,0]
  if m0==3 and m1==2:c['restart']+=1
  if m0==1 and m1==2:c['title_start']+=1
  c['action_'+old['action']]+=1;ev=val(r,'newEvent');
  if old['action'].startswith('pickup') or old['action']=='pay':
   c['action_event_'+str(ev)]+=1
   if ev in (1,2):c['successful_fire']+=1
  rows.append(dict(seq=k+1,frame=fr,n=num,active=active,mode0=m0,mode1=m1,raster=raster,minTimer=timer,ram=r.hex(),cpu=cpu,input=inp,action=old['action'],direction=old['direction'],extra_direction=old.get('extra_direction'),fire=old['fire'],event=ev));prev=r,cpu,inp,raster,fc
 summary=dict(policy=i,seed=[7101,7214,7327,7439][i],rom='8a0f3a9399936e88bfe4a5e459fee01e5269384537c2bfffc5aea5bed8f90074',blocks=len(rows),target_blocks=len(source),native_frames=rows[-1]['frame'] if rows else 3,active_lower_bound=active,counts=dict(c),minTimer=minTimer,errors=errors,complete=len(rows)==len(source),ownership_states=len(seen),positions=list(map(len,positions)),max_cpu_unload_gap_sampled=max_no_cpu,best_bcd=hex(bestmax),max_round_active_lower_bound=max(maxround,roundframes),modes=dict(modes));(B/'audit.json').write_text(json.dumps(summary,indent=2));(B/'audited_blocks.jsonl').write_text('\n'.join(map(json.dumps,rows))+'\n');allsummary.append(summary)
(D/'rc6_replay_summary.json').write_text(json.dumps(allsummary,indent=2));print([(x['policy'],x['active_lower_bound'],x['blocks'],x['minTimer'],len(x['errors'])) for x in allsummary]);print('sum',sum(x['active_lower_bound'] for x in allsummary))
