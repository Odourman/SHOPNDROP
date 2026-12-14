"""Independent replay audit of all accepted simulation tapes, opportunity counts,
correct per-round revaluation and positive integer equal-total price enumeration."""
from simulate_r14 import *
import math
allruns=[];allrounds=[];audit=[];primary=[];unique={};rescores=[];start=time.time()
for part in ('primary','sensitivity','planned_sensitivity'):
 rows=list(csv.DictReader(open(O/(part+'_runs.csv'))));rrows=list(csv.DictReader(open(O/(part+'_rounds.csv'))));allruns+=rows;allrounds+=rrows
 for r in rows:
  e,s,opening,th,pen,w,iseed=(r['economy'],r['strategy'],int(r['opening']),int(r['threshold']),int(r['penalty_value']),int(r['wait_offset']),int(r['initial_seed']));tag=f'{e}_{s}_{opening:02d}_t{th}_p{pen}_w{w}_s{iseed}';t=(O/'tapes'/(tag+'.bin')).read_bytes();j=json.load(open(O/'tapes'/(tag+'.json')));g=Game(EC[e],th,pen,w,iseed);c=collections.Counter();record=[];lastpay=None;round_start=1;round_age=0;tripstart=None;trips=[];moves=[0,0];wait=[0,0];maxwait=[0,0];avail=0
  for a in t[1:]:
   oldmode=g.mode;oldlife=g.lives;oldcargo=g.cargo[2];oldrpos=g.rpos.copy();oldowner=g.owner.copy();g.step(a)
   if oldmode:
    c['terminal']+=1
    if not g.mode:round_age=0;round_start=g.t+1;tripstart=None;wait=[0,0]
    continue
   c['active']+=1;round_age+=1;free=g.owner.count(0);load=g.cargo[2];avail+=free;c['four_free_frames']+=free==4;c['stockout_frames']+=free==0;c['loaded_frames']+=load>0;c['full_held_frames']+=load==4;c['all_missing_free_frames']+=0<load<4 and free==4-load;c['last_needed_free_frames']+=load==3 and free==1
   if oldcargo==0 and load>0:tripstart=g.t
   if g.last_pay_size:
    val=sum(p for k,p in enumerate(g.prices) if g.last_pay_mask>>k&1);c['paid'+str(g.last_pay_size)]+=1;c['spend']+=val;trips.append(dict(frame=g.t,round=g.round,size=g.last_pay_size,mask=g.last_pay_mask,value=val,loaded_frames=g.t-tripstart if tripstart is not None else None,score=g.score));tripstart=None
   if load==4 and oldcargo<4:c['full_acquired']+=1
   if g.last_cash:c['cash']+=1
   if g.lives<oldlife:c['loss']+=1;c['lost_items']+=g.last_drop;c['lost_full']+=g.last_drop==4;tripstart=None
   for k in (0,1):
    c['rival'+str(k+1)+'_pick']+=g.last_rpick[k];c['rival'+str(k+1)+'_pay']+=bool(g.last_rpay[k]);c['rival'+str(k+1)+'_items']+=g.last_rpay[k];moves[k]+=g.rpos[k]!=oldrpos[k];wait[k]=wait[k]+1 if g.rpos[k]==oldrpos[k] else 0;maxwait[k]=max(maxwait[k],wait[k])
   if g.mode:record.append((g.round,g.score,round_age))
  comp=[(int(x['round']),int(x['score']),int(x['active_frames'])) for x in rrows if x['economy']==e and x['strategy']==s and int(x['opening'])==opening and int(x['threshold'])==th and int(x['penalty_value'])==pen and int(x['wait_offset'])==w and int(x['initial_seed'])==iseed and x['completed']=='1'];assert comp==record,(tag,comp,record)
  assert (g.record is None and r['best_final']=='') or g.record==int(r['best_final']);assert c['active']==int(r['active_frames']) and c['spend']==int(r['spend']) and c['loss']==int(r['losses']) and c['lost_items']==int(r['lost_items']) and c['cash']*pen==int(r['cash_penalty'])
  for k in ('paid1','paid2','paid3','paid4','full_acquired','lost_full','stockout_frames','rival1_pay','rival2_pay'):assert c[k]==int(r[k]),(tag,k,c[k],r[k])
  au=dict(part=part,tag=tag,economy=e,strategy=s,opening=opening,split=r['split'],tape_sha256=hashlib.sha256(t).hexdigest(),completed_rounds=len(record),censored=int(not g.mode),censored_score=None if g.mode else g.score,censored_age=None if g.mode else round_age,record=g.record,active_frames=c['active'],four_free_frames=c['four_free_frames'],stockout_frames=c['stockout_frames'],stockout_fraction=c['stockout_frames']/max(1,c['active']),loaded_frames=c['loaded_frames'],all_missing_free_frames=c['all_missing_free_frames'],last_needed_free_frames=c['last_needed_free_frames'],full_held_frames=c['full_held_frames'],full_acquired=c['full_acquired'],full_paid=c['paid4'],lost_full=c['lost_full'],full_censored=int(not g.mode and g.cargo[2]==4),rival1_acquisitions=c['rival1_pick'],rival2_acquisitions=c['rival2_pick'],rival1_pay=c['rival1_pay'],rival2_pay=c['rival2_pay'],rival1_moving_fraction=moves[0]/max(1,c['active']),rival2_moving_fraction=moves[1]/max(1,c['active']),rival1_max_wait=maxwait[0],rival2_max_wait=maxwait[1],mean_available=avail/max(1,c['active']),mean_final_score_per_active_frame=st.mean(score/max(1,age) for _,score,age in record) if record else None,pass_=True);audit.append(au);assert au['tape_sha256']==r['tape_sha256'];assert c['full_acquired']==c['paid4']+c['lost_full']+au['full_censored'],(tag,c,au)
  # The exact event sequence can be revalued without changing any input or opponent rule.
  if part=='primary':primary.append((r,j));unique.setdefault(r['tape_sha256'],(r,j))
 print('audited',part,len(rows),'sec',round(time.time()-start,1),flush=True)
write_csv(O/'tape_audit.csv',audit)
def revalue(r,j,prices):
 score=0;finals=[];cost=0;cash=0
 for ev in j['events']:
  t,round,kind,mask,sz,val,actual=ev
  if kind=='pay':v=sum(p for k,p in enumerate(prices) if mask>>k&1);score=max(-999999,score-v);cost+=v
  elif kind=='cash':score=min(999999,score+int(r['penalty_value']));cash+=int(r['penalty_value'])
  elif kind=='final':finals.append(score)
  elif kind=='restart':score=0
 return dict(finals=finals,best=min(finals,default=None),censored_score=score if r['censored']=='1' else None,spend=cost,penalty=cash)
for r,j in primary:
 for e,p in EC.items():
  z=revalue(r,j,p)
  if e==r['economy']:
   assert z['best']==(int(r['best_final']) if r['best_final'] else None) and z['censored_score']==(int(r['censored_score']) if r['censored_score'] else None) and z['spend']==int(r['spend']) and z['penalty']==int(r['cash_penalty']),(r,z)
  rescores.append(dict(source_economy=r['economy'],strategy=r['strategy'],opening=r['opening'],split=r['split'],valuation=e,tape_sha256=r['tape_sha256'],completed_rounds=len(z['finals']),final_scores=json.dumps(z['finals']),best_final=z['best'],mean_final=st.mean(z['finals']) if z['finals'] else None,censored_score=z['censored_score'],spend=z['spend'],cash_penalty=z['penalty']))
write_csv(O/'matched_revaluation.csv',rescores)
comps=[(a,b,c,10-a-b-c) for a in range(1,8) for b in range(1,8) for c in range(1,8) if 10-a-b-c>=1];assert len(comps)==84
static=static_tours();opp=list(csv.DictReader(open(O/'opportunity_runs.csv')));costs=[];allvals=[]
for p in comps:
 maxsingle=max(p[k]/static[1<<k][0] for k in range(4));adv=0;adv_safe=0
 for i in range(6,12):
  q=[x for x in opp if int(x['opening'])==i and x['success']=='True'];sing=[x for x in q if x['target']=='1'];full=next((x for x in q if x['target']=='4'),None)
  def rate(x):return (sum(v for k,v in enumerate(p) if int(x['mask'])>>k&1)-5*int(x['cash_count']))/int(x['frames'])
  if sing and full:
   best=max(sing,key=rate);adv+=rate(full)>rate(best);adv_safe+=rate(full)>rate(best) and int(full['lives_lost'])<=int(best['lives_lost'])
 costs.append(dict(prices='/'.join(map(str,p)),max_single_rate=maxsingle,full_rate=10/static[15][0],full_over_best_single=(10/static[15][0])/maxsingle,heldout_full_rate_advantage=adv,heldout_full_rate_advantage_no_more_lives=adv_safe))
 for h,(r,j) in unique.items():
  z=revalue(r,j,p);allvals.append(dict(tape_sha256=h,source_economy=r['economy'],strategy=r['strategy'],opening=r['opening'],split=r['split'],prices='/'.join(map(str,p)),completed_rounds=len(z['finals']),best_final=z['best'],mean_final=st.mean(z['finals']) if z['finals'] else None,censored_score=z['censored_score'],spend=z['spend'],cash_penalty=z['penalty']))
write_csv(O/'integer_price_compositions.csv',costs);write_csv(O/'all_composition_revaluations.csv',allvals)
summary=dict(audited_sessions=len(audit),all_audits_pass=True,primary_sessions=len(primary),unique_primary_tapes=len(unique),matched_revaluations=len(rescores),integer_compositions=len(comps),composition_revaluations=len(allvals),static_minimax=min(costs,key=lambda x:x['max_single_rate']),max_observed_heldout_full_advantage=max(x['heldout_full_rate_advantage'] for x in costs),notes='Revaluation is arithmetic on existing event streams, not another dynamic run; composition sweep diagnostic, not used to select heldout candidate.')
(O/'audit_summary.json').write_text(json.dumps(summary,indent=2));print(summary,flush=True)
