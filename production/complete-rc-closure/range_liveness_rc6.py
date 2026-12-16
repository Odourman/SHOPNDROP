import pathlib,json,csv,hashlib,collections,re
D=pathlib.Path(__file__).parent;R=D/'out/RC6';E=D/'static_rc6';B=[(R/f'bank{i}.bin').read_bytes() for i in range(4)];S=[{m.group(1):int(m.group(2),16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]{4})\s',(R/f'bank{i}.sym').read_text(),re.M)} for i in range(4)];g=json.loads((R/'geometry.json').read_text());nodes=g['nodes'];edges={tuple(sorted(x)) for x in g['edges']};targets=g['targets'];
def tab(b,k,n):return B[b][S[b][k]-0xf000:S[b][k]-0xf000+n]
# Prove table-dependent index invariants from actual linked bytes, not source names alone.
assert list(tab(0,'NX',20))==[x[0] for x in nodes];assert list(tab(0,'NY',20))==[x[1] for x in nodes];assert list(tab(0,'Targets',4))==targets;assert list(tab(0,'GoalOffset',4))==[0,20,40,60]
for j,v in enumerate(tab(0,'NextHop',80)):
 src=j%20;assert v<20 and (v==src or tuple(sorted([v,src])) in edges),(j,v)
for j,v in enumerate(tab(0,'Patrol',20)):assert v<20 and tuple(sorted([j,v])) in edges
assert all(v<20 for v in tab(0,'StartNode',3))
for k,n,c in [('NearX',160,4),('NearY',192,5)]:
 for x in tab(0,k,n):assert x==0x80 or x<c or (0x40<=x<0x80 and (x&7)<c),(k,x)
for b in (1,2):
 for k in ('Player0','Player1','Player2','GraceArt','Person','ExplosionArt'):
  a=tab(b,k,192);nz=[i for i,v in enumerate(a) if v];assert nz==[98,99,100,101],(b,k,nz)
 for k in ('Hybrid0','Hybrid1','Hybrid2'):
  a=tab(b,k,192);nz=[i for i,v in enumerate(a) if v&1];assert all(98<=i<=101 for i in nz) and all(v&2 for v in a),(b,k,nz)
# The renderer offset is 100-floor(py/2), legal 13..87. Kernel reads Y=5..96 (last P0 fetch unused).
ptrlo,ptrhi=13+5,87+96
assert (ptrlo,ptrhi)==(18,183)
# actual RAM liveness and ownership. Each address retains original allocation; no reclaimed bytes.
refs=json.loads((E/'ram_refs.json').read_text()); groups={
 'px':'persistent; ResetRound initializes all; MovePlayer/MoveActor updates legal graph center; renderer read only',
 'py':'persistent; ResetRound initializes all; MovePlayer/MoveActor updates legal graph center; renderer read only',
 'route':'persistent CPU next-hop node 0..19; initialized before read; index 0 unused in CPU path',
 'phase':'persistent pace accumulator 0..11; reset/init then updated each step; no renderer access',
 'dir':'persistent 0..3; init, movement writes, renderer masks bit0',
 'cargo':'derived owner counts 0..2; ComputeStock clears all then rebuilds after transaction and ResetRound; renderer and hit cue consume prior/updated values deliberately',
 'owner':'persistent exclusive shelf/player/CPU IDs 0..3; ResetRound clears; Transact checks cap/availability; pay/drop returns to zero',
 'scoreLo':'persistent packed BCD hundreds; reset round, payment, HUD', 'scoreHi':'persistent packed BCD hundreds or A0 cap; reset round, payment, HUD',
 'bestLo':'session persistent; cold ClearRAM only; UpdateBest/HUD','bestHi':'session persistent; cold ClearRAM only; UpdateBest/HUD','bestValid':'written only; allocated conservatively',
 'lives':'persistent 0..3; ResetRound=3; contact decrements only if nonzero; terminal and renderer read',
 'ready':'persistent countdown 0..120 READY or 0..30 explosion; mode controls use; title starts zero after cold clear',
 'fireHeld':'persistent edge latch; cold=1; UpdateMode/ReadFire explicitly rearms on released pin; retained across reset to prevent held repeats',
 'mode':'persistent enum 0 active/1 title/2 ready/3 terminal; explicit state transitions',
 'zone':'ReadFire/ComputeZone local; set FF before search; target 0..3 only if accepted',
 'actorID':'transaction scratch; initialized by CPU MoveActor/ReadFire before CountLoad/Transact',
 'load':'CountLoad scratch; zero then count exclusive owners; before every consumer',
 'amount':'Pay sum initialized zero then used by ScoreAdd; BuildHUD later overwrites from selected score; no overlap of lifetimes',
 'target':'chosen shelf/till 0..3 before Transact/PlanHop; dead after transaction',
 'scratch':'phase-local mask or arithmetic temp (CanMove, PlanHop, AxisProbe); BuildHUD rewrites before use; renderer rewrites for pointer computation; no persistent assumption',
 'newEvent':'Update clears before active/terminal logic, accepted player event assigned, AudioTick consumes in following VBLANK; reset clears',
 'lastEvent':'persistent cue index 0..8; initialized/reset; AudioTick writes on cue start, priority uses only when soundTime>0',
 'frame':'persistent mod256 phase for tie order and terminal HUD; increment each Update; terminal reset',
 'minTimer':'persistent cumulative min, initialized FF at cold boot; updated in both blank phases; retained restart',
 'timerFault':'persistent modulo256 diagnostic, cold=0, increment on RIOT interrupt flag; no reset at restart',
 'actorIndex':'overscan current CPU index 1 or 2; initialized from frame parity, XOR3 alternates; CountLoad can change X but reload before use',
 'endNode':'write-only scratch, conservative allocation',
 'stock':'derived 3-bit shelf mask; ComputeStock reconstructs after ownership changes and ResetRound; renderer bank/stock variant selection',
 'pPtr':'overscan CaptureOldAxes writes b0,b1 before CheckContact reads; dead after contact; renderer rebuilds both bytes before any (pPtr),Y; no simultaneous liveness',
 'aPtr':'renderer P1 pointer; both bytes written before visible reads', 'bPtr':'renderer Ball pointer; both bytes written before visible reads',
 'lPtr':'renderer left wall variant pointer; both bytes set from 0/1 stock flag before visible reads', 'rPtr':'renderer right wall variant pointer; both bytes set from 0/1 stock flag before visible reads',
 'upper':'MovePlayer raw SWCHA/near-turn scratch; overwritten by renderer before visible; not live across phases',
 'lower':'MovePlayer first direction scratch; set before BufferTry; renderer overwrites; no persistence',
 'renderMode':'renderer write-only; conservative allocation', 'hybEnable':'LineA writes from (bPtr),Y immediately before LineB uses; no read before write',
 'chars':'BuildHUD writes all 10 offsets on every path; label modes overwrite all 10; RowLoop consumes in same call',
 'grace':'persistent 0..90; reset, decremented active only, set after hit; renderer uses to select same-position hollow art',
 'latched':'persistent overlap latch; reset; clear only on separation, set on hit; renderer uses',
 'hitNow':'CheckContact clears before set; ReadFire uses to prevent transaction after hit; nonactive stale value not consumed',
 'contactDuring':'diagnostic output reset each Update, set if swept contact; no gameplay read',
 'soundTime':'persistent 0..42; reset, AudioTick sets/decrements/mutes; no other reader',
 'turnReq':'persistent 0..3 or FF; neutral/reset clear; turn buffer only used after valid direction request',
 'turnTime':'persistent 0..12; init/reset/neutral clear; buffer decrement before movement',
 'moving':'persistent 0/1; neutral/reset/stop clears, pace sets; used only in buffered continuation'}
for k in ('runFlag','demo','fireInject','profile','switchY','next0','next1'):groups[k]='unused allocated byte; cold ClearRAM, no instruction reads/writes by symbol; no reclaimed space'
for j in range(6):groups[f'hud{j}']='VBLANK BuildHUD fully writes 5 rows before bank gate; visible kernel reads only 0..4; no later overwrite until next VBLANK'
assert set(groups)==set(refs),(set(refs)-set(groups),set(groups)-set(refs))
with (E/'ram_liveness_128.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['address','symbol','offset','lifetime_and_definition']);
 for k,v in refs.items():
  for i in range(v['size']):w.writerow([f'{int(v["start"],16)+i:02X}',k,i,groups[k]])
 for i in range(0xf1,0xf4):w.writerow([f'{i:02X}','unallocated',0,'no app allocation; no reachable indexed access by bounded range'])
 for i in range(0xf4,0x100):w.writerow([f'{i:02X}','stack reserve',0,'cold ClearRAM before JSR; call-aware CFG max six pushed bytes FA..FF; no overlap with app'])
# All indexed accesses classified with conservative upper bounds from explicit loops/invariants.
rows=list(csv.DictReader((E/'instruction_coverage.csv').open()));out=[];ranges={
 '$80,x':(0,127,'cold reset before any JSR'), '$00,x':(0,44,'cold TIA clear'), 'StartNode,x':(0,2,'ResetRound X loop'), 'route,x':(0,2,'reset/CPU index'), 'px,x':(0,2,'reset/actor index'), 'py,x':(0,2,'reset/actor index'),'phase,x':(0,2,'reset/actor index'),'dir,x':(0,2,'reset/actor index'),
 'NX,y':(0,19,'route/table invariant'),'NY,y':(0,19,'route/table invariant'),'StickBits,y':(0,3,'bounded input scan'),'SlowRates,y':(0,3,'direction valid'),'NearX,x':(20,140,'legal graph X'),'NearY,x':(26,174,'legal graph Y'),'HMask,x':(0,4,'NearY validated'),'XMask,x':(20,140,'legal graph X'),'VMask,x':(0,3,'NearX validated'),'YMask,x':(26,174,'legal graph Y'),
 'owner,x':(0,2,'transaction/scan loops and target before pickup'),'Patrol,y':(0,19,'route'),'Targets,x':(0,3,'chosen goal'),'GoalOffset,x':(0,3,'chosen goal'),'NextHop,x':(0,79,'goal offset + route'),'Rival1Rates,y':(0,3,'direction'),'Rival2Rates,y':(0,3,'direction'),'Targets,y':(0,3,'zone loop'),'NX,x':(0,19,'Targets validated'),'NY,x':(0,19,'Targets validated'),'StockBits,x':(0,2,'stock loop'),'cargo-1,y':(1,3,'owner nonzero 1..3'),'Prices,x':(0,2,'pay loop'),'pPtr-1,x':(1,2,'contact rivals'),
 'CuePriority,x':(0,8,'newEvent enum'),'CuePriority,y':(0,8,'lastEvent enum'),'CueCtrl,x':(0,8,'cue enum'),'CueFreq,x':(0,8,'cue enum'),'CueLen,x':(0,8,'cue enum'),'chars,x':(0,9,'HUD digit/label loops'),'ScoreChars,x':(0,9,'label loop'),'BestChars,x':(0,9,'label loop'),'ReadyChars,x':(0,9,'label loop'),'OverChars,x':(0,9,'label loop'),
 'GRH,x':(0,228,'char offset OR row 0..4'),'GFH,x':(0,228,'char offset OR row 0..4'),'GF,x':(0,228,'char offset OR row 0..4'),'GR,x':(0,228,'char offset OR row 0..4'),
 'PlayerPages,x':(0,2,'owner cap/cargo invariant'),'HybridPages,x':(0,2,'owner cap/cargo invariant'),'L0Lo,x':(0,1,'stock bit'),'L0Hi,x':(0,1,'stock bit'),'R2Lo,x':(0,1,'stock bit'),'R2Hi,x':(0,1,'stock bit'),'L1,y':(5,95,'visible row loop'),'L2,y':(5,95,'visible row loop'),'R0,y':(5,95,'visible row loop'),'R1,y':(5,95,'visible row loop'),'$20,x':(0,4,'Position call X=0,1,4 only'),'$10,x':(0,4,'Position call X=0,1,4 only')}
for i in range(6):ranges[f'hud{i},y']=(0,4,'HUD row loop')
for r in rows:
 if r['reachable']!='1' or r['mode'] not in ['zpx','zpy','abx','aby','ix','iy']:continue
 b=int(r['bank']);o=r['source'].split(None,1)[-1];base=int.from_bytes(bytes.fromhex(r['hex'])[1:],'little');mode=r['mode'];pc=r['pc']
 if mode=='iy':
  # For actor pointers all graphics pages are aligned. For wall variants low 0 or 128, Y <=95.
  hi=96 if o in ('(aPtr),y','(pPtr),y') else 95;lo=5
  reason='pointer rebuilt before visible; actor index 18..183 within page' if o in ('(aPtr),y','(pPtr),y','(bPtr),y') else 'wall variant base low 0/128; row5..95 within page'
  efflo=effhi='pointer';pagecross=False
 else:
  lo,hi,reason=ranges[o];efflo=base+lo;effhi=base+hi;pagecross=(mode in ('abx','aby') and efflo>>8!=effhi>>8)
  if mode in ('zpx','zpy'):assert effhi<=0xff,(r,effhi)
  if base>=0xf000:assert effhi<0xfff6,(r,effhi)
  if b in [1,2,3] and o in ['L1,y','L2,y','R0,y','R1,y']:assert not pagecross
 out.append([b,pc,r['source'],mode,f'{base:04x}',lo,hi,efflo,effhi,int(pagecross),reason])
with (E/'indexed_range_ledger.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['bank','pc','instruction','mode','base','min_index','max_index','effective_min','effective_max','possible_page_cross','bound']);w.writerows(out)
summary=dict(rom_sha256=hashlib.sha256(b''.join(B)).hexdigest(),ram_addresses=128,app_bytes=113,unallocated=3,stack_reserved=12,static_max_stack=6,reachable_indexed_accesses=len(out),actor_pointer_min=ptrlo,actor_pointer_max=ptrhi,renderer_no_page_cross=True,graph_table_bounds='PASS',special_art_pages='PASS',limitations='Source-derived invariant range reasoning tied to actual linked bytes and CFG, not a fully automated abstract interpreter. Indexed VBLANK/overscan page crossings allowed and included in measured timing. No reclaiming unused allocations.')
(E/'liveness_summary.json').write_text(json.dumps(summary,indent=2));print(summary)
