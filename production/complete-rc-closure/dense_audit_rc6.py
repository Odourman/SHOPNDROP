import json,pathlib,collections,hashlib
from native_batch_rc6 import parse,val,LEG,LINKS
from fractions import Fraction as F
D=pathlib.Path(__file__).parent; B=D/'dense_rc6'; lines=(B/'fixture_F6_dbg_batch.dump').read_text().splitlines(); assert len(lines)%14==0
R=[parse(lines[i:i+14]) for i in range(0,len(lines),14)]
def interval(a,b,t):
 if a==b:return (F(0),F(1)) if abs(a)<t else None
 return sorted([F(-t-a,b-a),F(t-a,b-a)])
def continuous(old,new,k):
 def delta(r):return r[0]-r[k],(r[3]&254)-((r[k+3]&254)+(k==2))
 a,b=delta(old),delta(new);ix=interval(a[0],b[0],7 if k==2 else 6);iy=interval(a[1],b[1],6)
 if ix is None or iy is None:return False
 return max(F(0),ix[0],iy[0])<min(F(1),ix[1],iy[1]) or abs(a[0])<(7 if k==2 else 6) and abs(a[1])<6 or abs(b[0])<(7 if k==2 else 6) and abs(b[1])<6
rows=[];errors=[];c=collections.Counter();prev=None;minTimer=255;spmin=255
for i,(r,cpu,inp,raster,fc) in enumerate(R,1):
 mode=val(r,'mode'); own=val(r,'owner',3);lives=val(r,'lives');score=val(r,'scoreHi')*256+val(r,'scoreLo');minTimer=min(minTimer,val(r,'minTimer'));spmin=min(spmin,cpu[2]);c['raster_'+str(raster)]+=1;c['mode_'+str(mode)]+=1
 if i>1:
  if raster!=262:errors.append([i,'raster',raster])
  if (fc-pf)%256!=1:errors.append([i,'frame_counter',pf,fc])
  if val(r,'timerFault')!=0 or val(r,'minTimer')<=1:errors.append([i,'timer'])
  if cpu[2]<0xf4:errors.append([i,'stack'])
  if any((r[j],r[j+3]) not in LEG for j in range(3)):errors.append([i,'illegal_center'])
  if any(o not in range(4) for o in own) or any(own.count(j)>2 for j in (1,2,3)) or val(r,'cargo',3)!=[own.count(j) for j in (1,2,3)] or val(r,'stock')!=sum(1<<j for j,o in enumerate(own) if not o):errors.append([i,'ownership'])
  if pmode==0 and mode in (0,3):
   c['active_transitions']+=1
   for j in range(3):
    p=(prev[j],prev[j+3]);q=(r[j],r[j+3]);
    if q!=p and q not in LINKS[p]:errors.append([i,'illegal_step',j,p,q])
   contact=any(continuous(prev,r,k) for k in (1,2));hit=contact and val(prev,'grace')<=1 and not val(prev,'latched')
   if val(r,'contactDuring')!=contact or val(r,'hitNow')!=hit or lives!=val(prev,'lives')-int(hit):errors.append([i,'swept_contact',contact,hit,val(r,'contactDuring'),val(r,'hitNow')])
   if hit:c['hit']+=1
   if contact:c['contact']+=1
   if hit and (1 in own or score!=pscore):errors.append([i,'collision_transaction'])
   if (inp[12]&128 or val(prev,'fireHeld')) and (score>pscore or any(b==1 and a!=1 for a,b in zip(pown,own))):errors.append([i,'uncommanded_transaction'])
   if score>pscore:c['pay']+=1
   if any(b==1 and a!=1 for a,b in zip(pown,own)):c['pickup']+=1
 rows.append(dict(frame=i,mode=mode,raster=raster,minTimer=val(r,'minTimer'),sp=cpu[2],ram=r.hex(),input=inp,fc=fc));prev=r;pf=fc;pmode=mode;pscore=score;pown=own
summary=dict(rom_sha256=hashlib.sha256((D/'out/RC6/fixture_F6.bin').read_bytes()).hexdigest(),frames=len(R),initial_partial_raster=R[0][3],normal_frames=len(R)-1,counts=dict(c),minTimer=minTimer,min_boundary_sp=spmin,errors=errors,limitation='Same controller tape prefix as replay0; not added to million. Each frame actual native RAM and raster. Boundary SP is not the independent static stack bound.')
(B/'audit.json').write_text(json.dumps(summary,indent=2));(B/'frames.jsonl').write_text('\n'.join(map(json.dumps,rows))+'\n');print(summary)
