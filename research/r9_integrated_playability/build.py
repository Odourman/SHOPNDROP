from pathlib import Path
import heapq, collections, subprocess, hashlib, json, sys
D=Path(__file__).resolve().parent; ROOT=D.parent; dasm=ROOT/'kit/kit/bin/dasm'
variant=sys.argv[1] if len(sys.argv)>1 else 'R9_concurrent'; out=D/variant;out.mkdir(exist_ok=True)
serial=variant.endswith('serial')
nodes=[(x,y) for y in (34,74,114,152) for x in (36,72,112)]+[(72,10),(72,176)]
E=collections.defaultdict(list)
def edge(a,b):
 w=sum(abs(x-y) for x,y in zip(nodes[a],nodes[b]));E[a].append((b,w));E[b].append((a,w))
for i in range(4):edge(i*3,i*3+1);edge(i*3+1,i*3+2)
for i in range(3):edge(i*3+1,(i+1)*3+1)
edge(1,12);edge(10,13)
allowed=lambda a,b:nodes[b][1]-nodes[a][1]>=24
def adj(z):
 a,b=z
 for c,w in E[a]:
  if allowed(c,b):yield (c,b),w,c
 for c,w in E[b]:
  if allowed(a,c):yield (a,c),w,128+c
# Joint transitions include simultaneous edges, including cases neither is legal alone.
def jadj(z):
 a,b=z
 for c,w in [(a,0),*E[a]]:
  for d,v in [(b,0),*E[b]]:
   if (c,d)==z or not allowed(c,d):continue
   if serial and w and v:continue
   # exact synchronous 2-unit motion; an earlier arrival holds until both finish
   for t in range(0,max(w,v)+1,2):
    ya=nodes[a][1]+(0 if nodes[c][1]==nodes[a][1] else min(t,w)*(1 if nodes[c][1]>nodes[a][1] else -1))
    yb=nodes[b][1]+(0 if nodes[d][1]==nodes[b][1] else min(t,v)*(1 if nodes[d][1]>nodes[b][1] else -1))
    assert yb-ya>=24
   yield (c,d),max(w,v)//2+1,(c if w else 15)|((d if v else 15)<<4)
seen={(12,13)};q=collections.deque(seen)
while q:
 for z,w,m in jadj(q.popleft()):
  if z not in seen:seen.add(z);q.append(z)
S=sorted(seen);idx={z:i for i,z in enumerate(S)}; T=[0,2,9,11,8]; distances=[]
for a in (0,1):
 for t in T+[12+a]:
  dist={z:0 for z in S if z[a]==t};pq=[(0,z) for z in dist];heapq.heapify(pq)
  while pq:
   v,z=heapq.heappop(pq)
   if v!=dist[z]:continue
   for nz,w,m in jadj(z):
    if v+w<dist.get(nz,10**9):dist[nz]=v+w;heapq.heappush(pq,(v+w,nz))
  assert len(dist)==len(S)
  distances.append(dist)
policies=[[],[]];maxroute=[0,0];concurrent_edges=0
for a in (0,1):
 for t in range(6):
  dist=distances[a*6+t]
  for g in range(7):
   secondary=distances[(1-a)*6+g] if g<6 else None
   pol=[]
   for z in S:
    if not dist[z]:pol.append(255);continue
    options=[(w+dist[nz],secondary[nz] if secondary else 0, m) for nz,w,m in jadj(z)]
    val,_,m=min(options);assert val==dist[z];pol.append(m)
   for z in S:
    k=z;steps=0
    while pol[idx[k]]!=255:
     m=pol[idx[k]];k=next(n for n,w,c in jadj(k) if c==m);steps+=1;assert steps<=len(S)
    assert k[a]==(T+[12+a])[t];maxroute[a]=max(maxroute[a],dist[z])
   policies[a].append(pol)
concurrent_edges=sum(bool(m&15!=15 and m>>4!=15) for z in S for nz,w,m in jadj(z))
def tab(n,v):return n+'\n'+''.join('    .byte '+','.join('$%02x'%i for i in v[j:j+16])+'\n' for j in range(0,len(v),16))
# Distinct original masks; P0 side/up/down with cart, P1 side; no hidden full rival masks allowed.
p0=[[0x60,0x60,0x20,0x70,0x5c,0x5f,0x5d,0x5f,0x50,0x55,0x90,0x11],[0x3c,0x66,0x66,0x3c,0x24,0x18,0x18,0x3c,0x7e,0x18,0x24,0x42],[0x18,0x18,0x3c,0x7e,0x18,0x24,0x18,0x24,0x3c,0x66,0x66,0x3c]]
p1=[56,56,16,56,60,63,63,63,40,74,130,147]
def mask(a,ref=False):return {(x*2+k,y) for y,v in enumerate(a) for x in range(8) for k in (0,1) if v&(1<<(x if ref else 7-x))}
# LUT of exact mask overlap in 32 x24 relative domain (dx=-16..15, dy=-12..11).
cl=[];minvis=999;full=0
for p,ref in [(p0[0],False),(p0[0],True),(p0[1],False),(p0[2],False)]:
 a=mask(p,ref)
 for r in (False,True):
  b=mask(p1,r);vals=[]
  for dy in range(-12,12):
   for by in range(4):
    v=0
    for bit in range(8):
     dx=by*8+bit-16; shifted={(x+dx,y+dy) for x,y in b}; v|=bool(a&shifted)<<bit;minvis=min(minvis,len(shifted-a));full+=not bool(shifted-a)
    vals.append(v)
  cl.append(vals)
assert not full,(full,minvis)
# PF wall central spine, horizontal branches, opaque outside. Items are independent PF1 bits left/right.
# 3-cell stock icon at each of two branch levels; checkout center diamond in PF2. All item variants safe handoff lookup.
pf0=[];pf2=[[],[]]; pf1=[[] for _ in range(8)]
for y in range(192):
 bits=[0]*20
 if y in (8,9,190,191):bits=[1]*20
 elif y>=10:
  bits[:8]=[1]*8
  if y<34 or 48<=y<=70 or 88<=y<=110 or 128<=y<=148 or y>=166:bits[8:16]=[1]*8
  # stock sits just within the branch (not shelf); 3 rows, single visible independent item
  # separate money tile in center, dynamically removed on pickup
 pf0.append(sum(bits[i]<<(4+i) for i in range(4)))
 for state in range(2):
  b=bits[:]
  if state and 78<=y<=81:b[19]=1;b[18]=int(y in (79,80))
  pf2[state].append(sum(b[i]<<(i-12) for i in range(12,20)))
 for state in range(8):
  b=bits[:];
  if state&1 and 36<=y<=38:b[9]=1;b[10]=int(y==37)
  if state&2 and 154<=y<=156:b[9]=1;b[10]=int(y==155)
  if state&4 and 118<=y<=122:b[8]=1;b[9]=1;b[10]=int(y in (118,122))
  pf1[state].append(sum(b[i]<<(11-i) for i in range(4,12)))
# switch requires previous normal row and both handoff rows same across all PF tables and variants, with no asymmetric goods.
switch=[]
for y in range(256):
 if 10<=y<=152:
  c=next((x for x in range(y+14,y+22) if x+1<192 and all(arr[x-1]==arr[x]==arr[x+1] for arr in [pf0,*pf2,*pf1]) and len({arr[x] for arr in pf1})==1 and len({arr[x] for arr in pf2})==1 and x+2<=y+24),None)
  if c is None:raise Exception(('switch',y))
  switch.append(c)
 else:switch.append(24)
# layout shared RAM. No scratch overlap with stack, mode & events explicit.
vars='''px py r1x r1y r2x r2y r1dir r2dir face lives grace clock next0 next1 activeY oldpx oldpy switchY routePhase lowerPos n1 n2 cargo1 cargo2 paid1 paid2 goal1 goal2'''.split()+['owner:4']+'moveActor moveNode moveActive ptr:2 scratch pick1 pick2 contention moves1 moves2 lastGoal dest1 dest2 cmd1 cmd2 pairid oldr1x oldr1y oldr2x oldr2y pose p0ptr:2 p1ptr:2 p2ptr:2 pfL:2 pfR:2 score pcargo ppaid ppick lost event audioTime hud0:5 hud1:5 hudload hudlife mode restart temp dx dy collisionActor collisionPtr:2 bitmask midx midy moneyTaken pf2ptr:2 timerFault minTimer fatalAge fatalbuf:12 endX endY stepX stepY'.split()
ram='    processor 6502\n    seg.u RAM\n    org $80\n';addr=128;syms={}
for v in vars:
 n,_,sz=v.partition(':');sz=int(sz or 1);ram+=f'{n} ds {sz}\n';syms[n]=addr;addr+=sz
assert addr<=0xf8
# common gates; all four pages use same gate bytes. Switch at FF80, jump lands in other bank.
gates='''    org $ff80
ToLogic
    lda $1ff6
    jmp $f000
ToRender
    lda $1ff7
    jmp $f000
ToInit
    lda $1ff6
    jmp $f003
ToPlanUpper
    lda $1ff8
    jmp $f000
ToPlanLower
    lda $1ff9
    jmp $f000
PlanReturn
    sta temp
    lda $1ff6
    lda temp
    rts
    org $fffc
    .word ToInit,ToInit
'''
# render fixed data addresses (one page each for PF; padded art in remainder)
# Bank1: code before F500, six pages F500-FAFF, then padded art at FB00..FF7F (up to 1152)
# Art shared blank spans 192: 192 + 12 repeated x4 + 192 =1008; enough. Label positions calculated.
artbase=0xfa00; artlabels=[artbase+192+i*204 for i in range(4)]
# Renderer code uses original R5b position/beam schedule, with pointer prep from bank0.
s=(ROOT/'prior/R5b_rotating_stock/prototype.asm').read_text(); frame=s[s.index('\nFrame\n'):s.index('\nLogic\n')]
frame=frame.replace('    lda #34\n    sta $296','    lda #33\n    sta $296')
frame=frame.replace('    lda #$84\n    sta $08','    lda #$84\n    sta $08',1)
# hud consumes first 8 visible rows; preserves positions, 0 actors before y10. fixed HUD five rows + 3 blanks
frame=frame.replace('    ldy #0\n    lda #0\n    sta $01\nVisible','''    ldy #0
    lda #0
    sta $01
    sta $0a
    lda #$0e
    sta $08
HUDLoop
    sta $02
    lda hud0,y
    sta $0d
    lda hud1,y
    sta $0e
    lda #0
    sta $0f
    ; wait until left PF consumed, then write right load and lives
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    lda #0
    sta $0d
    lda hudload
    sta $0e
    lda hudlife
    sta $0f
    iny
    cpy #5
    bne HUDLoop
    sta $02
    lda #0
    sta $0d
    sta $0e
    sta $0f
    sta $02
    sta $02
    lda #1
    sta $0a
    lda #$84
    sta $08
    ldy #8
    lda mode
    beq NormalStart
    jmp FatalVisible
NormalStart
    lda #0
Visible''')
frame=frame.replace('    lda PF0Table,y','    lda #$f0').replace('    lda PF1Table,y','    lda (pfL),y').replace('    lda PF2Table,y','    lda (pf2ptr),y')
frame=frame.replace('    iny\n    cpy switchY\n    beq Mid\nContinue','    nop\n    lda (pfR),y\n    sta $0e\n    iny\n    cpy switchY\n    beq Mid\nContinue')
# Timing: first right PF write after c~48, left PF1 ends c~39. Handoff branches skip right write; all patterns equal there.
old='    tya\n    sec\n    sbc py\n    tax\n    lda Sprite0,x';assert frame.count(old)==4;frame=frame.replace(old,'    lda (p0ptr),y')
frame=frame.replace('    tya\n    sec\n    sbc activeY\n    tax\n    lda Sprite1,x','    lda (p1ptr),y')
frame=frame.replace('\nMid\n','\n    align 256\nMid\n')
frame=frame.replace('    lda r2y\n    sta activeY','    lda p2ptr\n    sta p1ptr\n    lda p2ptr+1\n    sta p1ptr+1')
# bank gate instead of local Logic/WaitOS. Wait happens in bank0; timer used same as prior.
a=frame.index('    jsr Logic\n');b=frame.index('\nPosition\n',a);frame=frame[:a]+'    jmp ToLogic\n'+frame[b:]
# 192-byte packed table blocks; page crossings explicitly allowed (one extra cycle).
pf2base=0xf200; pf1base=pf2base+384
render=ram+'    seg CODE\n    org $f000\n'+frame+'\n    echo "RENDER_CODE_END ",*\n    org $f200\n'+''.join(tab('PF2_'+str(i),v) for i,v in enumerate(pf2))+''.join(tab('PF1_'+str(i),v) for i,v in enumerate(pf1))+'    org $fa00\n'
for i,v in enumerate([*p0,p1]):render+='    ds 192,0\n'+tab('Art'+str(i),v)
render+='    ds 192,0\n'+r'''
FatalVisible
    lda #0
    sta $0d
    sta $0e
    sta $0f
    sta $1c
    sta next0
FatalLine
    sta $02
    lda next0
    sta $1b
    iny
    cpy #192
    beq FatalEnd
    tya
    sec
    sbc py
    cmp #12
    bcs FatalZero
    tax
    lda fatalbuf,x
    jmp FatalNext
FatalZero
    lda #0
FatalNext
    sta next0
    jmp FatalLine
FatalEnd
    jmp EndVisible
'''+'    echo "RENDER_END ",*\n'+gates
# logic bank code, initial bank gate (f000 jmp LogicEntry, f003 jmp Init)
logic=ram+'    seg CODE\n    org $f000\n    jmp LogicEntry\n    jmp Init\n'
logic+=r'''
Init
    sei
    cld
    ldx #$ff
    txs
    lda #0
    ldx #$7f
Clear
    sta $80,x
    dex
    bpl Clear
    ldx #$2c
ClearTIA
    sta $00,x
    dex
    bpl ClearTIA
    jsr ResetGame
    jsr Prepare
    jmp ToRender
ResetGame
    lda #0
    ldx #107
ClearGame
    sta $80,x
    dex
    bpl ClearGame
    lda #72
    sta px
    sta r1x
    sta r2x
    lda #114
    sta py
    lda #10
    sta r1y
    lda #176
    sta r2y
    lda #12
    sta n1
    lda #13
    sta n2
    lda #3
    sta lives
    lda #$ff
    sta goal1
    sta goal2
    sta dest1
    sta dest2
    lda #$ff
    sta minTimer
    lda #0
    sta $19
    rts
LogicEntry
    jsr Tick
    jsr Prepare
    lda $285
    and #$80
    beq TimerOK
    inc timerFault
TimerOK
    lda $284
    cmp minTimer
    bcs WaitOS
    sta minTimer
WaitOS
    lda $284
    bne WaitOS
    sta $02
    jmp ToRender
Tick
    inc clock
    lda #0
    sta event
    lda $282
    and #1
    bne CheckMode
    jmp ResetGame
CheckMode
    lda mode
    beq Live
    lda fatalAge
    cmp #48
    bcs ResultHold
    inc fatalAge
    jmp DeadWait
ResultHold
    lda $0c
    bmi DeadWait
    jmp ResetGame
DeadWait
    jmp Sound
Live
    lda grace
    beq SaveOld
    dec grace
SaveOld
    lda px
    sta oldpx
    lda py
    sta oldpy
    lda r1x
    sta oldr1x
    lda r1y
    sta oldr1y
    lda r2x
    sta oldr2x
    lda r2y
    sta oldr2y
    jsr PlayerMove
    jsr Rivals
    lda grace
    bne Shop
    jsr Contact
    bcc Shop
    dec lives
    inc lost
    lda #90
    sta grace
    lda #3
    sta event
    lda #0
    sta pcargo
    ldy #3
DropLoop
    lda owner,y
    cmp #3
    bne DropNext
    lda #0
    sta owner,y
DropNext
    dey
    bpl DropLoop
    lda lives
    bne PlaySound
    lda #1
    sta mode
    lda #0
    sta fatalAge
    lda #4
    sta event
    jmp PlaySound
Shop
    jsr PlayerTxn
PlaySound
    jmp Sound
PlayerMove
    lda $280
    and #$40
    bne TryRight
    jsr OnRow
    bne TryRight
    lda px
    cmp #36
    beq TryRight
    dec px
    dec px
    lda #8
    sta face
    lda #1
    sta pose
    rts
TryRight
    lda $280
    and #$80
    bne TryUp
    jsr OnRow
    bne TryUp
    lda px
    cmp #112
    beq TryUp
    inc px
    inc px
    lda #0
    sta face
    sta pose
    rts
TryUp
    lda px
    cmp #72
    bne MoveDone
    lda $280
    and #$10
    bne TryDown
    lda py
    cmp #10
    beq MoveDone
    dec py
    dec py
    lda #2
    sta pose
    lda #0
    sta face
    rts
TryDown
    lda $280
    and #$20
    bne MoveDone
    lda py
    cmp #176
    beq MoveDone
    inc py
    inc py
    lda #3
    sta pose
    lda #0
    sta face
MoveDone
    rts
OnRow
    lda py
    cmp #34
    beq RowDone
    cmp #74
    beq RowDone
    cmp #114
    beq RowDone
    cmp #152
RowDone
    rts
; Independent goal intentions, concurrent legal joint edge moves.
Rivals
    lda moveActive
    beq PlanBoth
    jmp StepBoth
PlanBoth
    ldx #0
    jsr ChooseGoal
    ldx #1
    jsr ChooseGoal
    ldx n1
    lda RowOffset,x
    clc
    adc n2
    tax
    lda PairIndex,x
    sta pairid
    ldx routePhase
    lda goal1,x
    cmp #$ff
    bne PrimaryValid
    jmp RotatePriority
PrimaryValid
    tay
    cpy #5
    bne PrimaryStock
    lda n1,x
    cmp ParkTarget,x
    bne NeedPlan
    jmp RotatePriority
PrimaryStock
    lda n1,x
    cmp TargetNode,y
    bne NeedPlan
    jsr Transact
    lda #$ff
    sta goal1,x
    jmp RotatePriority
NeedPlan
    cpx #0
    bne LowerPlan
    jsr ToPlanUpper
    jmp DecodePlan
LowerPlan
    jsr ToPlanLower
DecodePlan
    pha
    and #$0f
    cmp #15
    bne UpperDest
    lda #$ff
UpperDest
    sta dest1
    pla
    lsr
    lsr
    lsr
    lsr
    cmp #15
    bne LowerDest
    lda #$ff
LowerDest
    sta dest2
ReadyCommands
    lda #1
    sta moveActive
StepBoth
    ldy dest1
    cpy #$ff
    beq Step2
    lda r1x
    cmp NodeX,y
    beq UY
    bcc UR
    dec r1x
    dec r1x
    lda #2
    sta r1dir
    jmp Step2
UR
    inc r1x
    inc r1x
    lda #0
    sta r1dir
    jmp Step2
UY
    lda r1y
    cmp NodeY,y
    beq UArrive
    bcc UD
    dec r1y
    dec r1y
    jmp Step2
UD
    inc r1y
    inc r1y
    jmp Step2
UArrive
    sty n1
    inc moves1
    lda #$ff
    sta dest1
    ldx #0
    jsr Transact
Step2
    ldy dest2
    cpy #$ff
    beq EndPair
    lda r2x
    cmp NodeX,y
    beq LY
    bcc LR
    dec r2x
    dec r2x
    lda #2
    sta r2dir
    jmp EndPair
LR
    inc r2x
    inc r2x
    lda #0
    sta r2dir
    jmp EndPair
LY
    lda r2y
    cmp NodeY,y
    beq LArrive
    bcc LD
    dec r2y
    dec r2y
    jmp EndPair
LD
    inc r2y
    inc r2y
    jmp EndPair
LArrive
    sty n2
    inc moves2
    lda #$ff
    sta dest2
    ldx #1
    jsr Transact
EndPair
    lda dest1
    and dest2
    cmp #$ff
    bne NoCommands
    lda #0
    sta moveActive
    ldx routePhase
    lda goal1,x
    cmp #$ff
    beq RotatePriority
    tay
    cpy #5
    bne CheckPrimaryStock
    lda n1,x
    cmp ParkTarget,x
    bne NoCommands
    jmp RotatePriority
CheckPrimaryStock
    lda n1,x
    cmp TargetNode,y
    bne NoCommands
RotatePriority
    lda routePhase
    eor #1
    sta routePhase
NoCommands
    rts
'''
# use R5b goal selection/transact, revalidate and clear goal when fulfilled by arrival; checkout goal chosen when cargo threshold or no stock.
oldlogic=s[s.index('\nChooseGoal\n'):s.index('\nResetFromLogic\n')];logic+=oldlogic.replace('cmp #7\n    beq Checkout','cmp #8\n    beq Checkout').replace('    lda #$ff\n    sta goal1,x\n    rts\nSetCheckout','    ldy #5\n    bne SetGoal\nSetCheckout')
# player auto pickup/pay only at exact graph node; money at center y74 one-time until next checkout (penalty visible gap addressed below).
logic+=r'''
PlayerTxn
    lda px
    cmp #112
    bne CheckMoney
    lda py
    cmp #114
    beq PlayerPay
CheckMoney
    lda px
    cmp #72
    bne TryStock
    lda py
    cmp #74
    bne TryStock
    lda moneyTaken
    bne TxnDone
    inc moneyTaken
    lda score
    clc
    adc #5
    bmi MoneyStore
    cmp #100
    bcc MoneyStore
    lda #99
MoneyStore
    sta score
    lda #2
    sta event
    rts
TryStock
    ldy #3
PStockLoop
    ldx TargetNode,y
    lda px
    cmp NodeX,x
    bne PStockNext
    lda py
    cmp NodeY,x
    bne PStockNext
    lda owner,y
    bne Occupied
    lda pcargo
    cmp #4
    bcs TxnDone
    lda #3
    sta owner,y
    inc pcargo
    inc ppick
    lda #1
    sta event
    rts
Occupied
    ; count only moving arrival to avoid per-frame inflated contention
    lda px
    cmp oldpx
    bne PContend
    lda py
    cmp oldpy
    beq TxnDone
PContend
    inc contention
    rts
PStockNext
    dey
    bpl PStockLoop
TxnDone
    rts
PlayerPay
    lda pcargo
    beq TxnDone
    inc ppaid
    lda #0
    sta moneyTaken
    sta pcargo
    ldy #3
PayLoop
    lda owner,y
    cmp #3
    bne PayNext
    lda #0
    sta owner,y
    lda score
    sec
    sbc Prices,y
    bmi PayNegative
    jmp PayStore
PayNegative
    cmp #157
    bcs PayStore
    lda #157
PayStore
    sta score
PayNext
    dey
    bpl PayLoop
    lda #5
    sta event
    rts
'''
# contact current and midpoint relative offsets, same post-move pose, P1 facing. Both actors checked, first wins.
logic+=r'''
Contact
    ldx #0
ContactLoop
    stx collisionActor
    txa
    asl
    tax
    lda r1x,x
    sec
    sbc px
    sta endX
    clc
    adc #20
    cmp #40
    bcc BroadY
    jmp NextContact
BroadY
    lda r1y,x
    sec
    sbc py
    sta endY
    clc
    adc #16
    cmp #32
    bcc NearContact
    jmp NextContact
NearContact
    lda oldr1x,x
    sec
    sbc oldpx
    sta dx
    lda oldr1y,x
    sec
    sbc oldpy
    sta dy
    ldx collisionActor
    lda r1dir,x
    lsr
    sta temp
    lda pose
    asl
    clc
    adc temp
    tay
    lda CollLo,y
    sta collisionPtr
    lda CollHi,y
    sta collisionPtr+1
    lda endX
    sec
    sbc dx
    beq XStep
    bmi XMinus
    lda #1
    bne XStep
XMinus
    lda #$ff
XStep
    sta stepX
    lda endY
    sec
    sbc dy
    beq YStep
    bmi YMinus
    lda #1
    bne YStep
YMinus
    lda #$ff
YStep
    sta stepY
; exact swept pixel cells under linear axis movement at +/-2 per actor.
; All integer translations and both cross-corners of each diagonal unit segment.
SweepLoop
    jsr MaskHit
    bcs HitDone
    lda dx
    cmp endX
    bne AdvanceSweep
    lda dy
    cmp endY
    beq NextContact
AdvanceSweep
    lda stepX
    beq OnlyY
    lda stepY
    beq OnlyX
    lda dx
    clc
    adc stepX
    sta dx
    jsr MaskHit
    bcs HitDone
    lda dx
    sec
    sbc stepX
    sta dx
    lda dy
    clc
    adc stepY
    sta dy
    jsr MaskHit
    bcs HitDone
    lda dx
    clc
    adc stepX
    sta dx
    jmp SweepLoop
OnlyX
    lda dx
    clc
    adc stepX
    sta dx
    jmp SweepLoop
OnlyY
    lda dy
    clc
    adc stepY
    sta dy
    jmp SweepLoop
NextContact
    ldx collisionActor
    inx
    cpx #2
    beq NoHit
    jmp ContactLoop
NoHit
    clc
HitDone
    rts

MaskHit
    lda dx
    clc
    adc #16
    cmp #32
    bcs Miss
    sta temp
    and #7
    tax
    lda Bits,x
    sta bitmask
    lda temp
    lsr
    lsr
    lsr
    sta temp
    lda dy
    clc
    adc #12
    cmp #24
    bcs Miss
    asl
    asl
    clc
    adc temp
    tay
    lda (collisionPtr),y
    and bitmask
    beq Miss
    sec
    rts
Miss
    clc
    rts
Sound
    lda event
    beq DecSound
    tax
    lda EventLength,x
    sta audioTime
    lda EventFreq,x
    sta $17
    lda EventTone,x
    sta $15
    lda #10
    sta $19
    rts
DecSound
    lda audioTime
    beq Mute
    dec audioTime
    rts
Mute
    lda #0
    sta $19
    rts
'''
# Precompute pointers and HUD. Render bank art pointers fixed. Bank0 tables fit check.
logic+=r'''
Prepare
    lda r2x
    sec
    sbc #27
    sta lowerPos
    ldx r1y
    lda SwitchTable,x
    sta switchY
    ldx pose
    lda PoseLo,x
    sec
    sbc py
    sta p0ptr
    lda PoseHi,x
    sbc #0
    sta p0ptr+1
    lda #<RivalArt
    sec
    sbc r1y
    sta p1ptr
    lda #>RivalArt
    sbc #0
    sta p1ptr+1
    lda #<RivalArt
    sec
    sbc r2y
    sta p2ptr
    lda #>RivalArt
    sbc #0
    sta p2ptr+1
    ldx #0
    lda owner
    bne LTop
    inx
LTop
    lda owner+2
    bne LBottom
    inx
    inx
LBottom
    lda PFLo,x
    sta pfL
    lda PFHi,x
    sta pfL+1
    ldx #4
    lda owner+1
    bne RTop
    inx
RTop
    lda owner+3
    bne RBottom
    inx
    inx
RBottom
    lda PFLo,x
    sta pfR
    lda PFHi,x
    sta pfR+1
    ldx #1
    lda moneyTaken
    beq CashVisible
    dex
CashVisible
    lda PF2Lo,x
    sta pf2ptr
    lda PF2Hi,x
    sta pf2ptr+1
    ; live signed 2 digit display; five rows
    lda score
    bpl PosScore
    eor #$ff
    clc
    adc #1
    ldx #0
    stx hud0+1
    stx hud0+3
    jmp Magnitude
PosScore
    ldx #$20
    stx hud0+1
    stx hud0+3
Magnitude
    ldx #$70
    stx hud0+2
    ldx #0
TensLoop
    cmp #10
    bcc Digits
    sec
    sbc #10
    inx
    bne TensLoop
Digits
    tay
    lda Times5,y
    sta temp
    lda Times5,x
    tax
    ldy #0
HUDPrep
    lda DigitLeft,x
    pha
    ldx temp
    pla
    ora DigitRight,x
    sta hud1,y
    inc temp
    ; recover tens index from score magnitude via stored row index
    ; use scratch as running tens index (initialized before loop below)
    inc scratch
    ldx scratch
    iny
    cpy #5
    bne HUDPrep
    ldx pcargo
    lda Bar,x
    sta hudload
    ldx lives
    lda BarRev,x
    sta hudlife
    lda mode
    beq PrepareDone
    lda fatalAge
    lsr
    lsr
    lsr
    cmp #4
    bcc FatalPhase
    lda #4
FatalPhase
    sta temp
    lda pose
    ; pose=0/1 side, 2 up, 3 down
    cmp #2
    bcs FatalVertical
    lda #0
    beq FatalPose
FatalVertical
    sec
    sbc #1
FatalPose
    asl
    asl
    clc
    adc #0
    ; pose*5 + phase using original pose index restored from /4 via X
    sta scratch
    lsr
    lsr
    clc
    adc scratch
    clc
    adc temp
    tax
    lda FatalLo,x
    sta ptr
    lda FatalHi,x
    sta ptr+1
    ldy #11
CopyFatal
    lda (ptr),y
    sta fatalbuf,y
    dey
    bpl CopyFatal
PrepareDone
    rts
''' 
logic=logic.replace('    tax\n    ldy #0\nHUDPrep','    tax\n    stx scratch\n    ldy #0\nHUDPrep')
# table data
logic+=f'RivalArt = ${artlabels[3]:04x}\nPoseLo\n    .byte '+','.join('$%02x'%(artlabels[i]&255) for i in [0,0,1,2])+'\nPoseHi\n    .byte '+','.join('$%02x'%(artlabels[i]>>8) for i in [0,0,1,2])+'\n'
logic+=tab('PFLo',[(pf1base+i*192)&255 for i in range(8)])+tab('PFHi',[(pf1base+i*192)>>8 for i in range(8)])+tab('PF2Lo',[(pf2base+i*192)&255 for i in range(2)])+tab('PF2Hi',[(pf2base+i*192)>>8 for i in range(2)])
logic+=tab('NodeX',[x for x,y in nodes])+tab('NodeY',[y for x,y in nodes])+tab('TargetNode',T)+tab('ParkTarget',[12,13])+tab('Capacity',[1,2])+tab('Prices',[1,2,3,4])+tab('RowOffset',[14*i for i in range(14)])+tab('PairIndex',[idx.get((a,b),0) for a in range(14) for b in range(14)])+tab('SwitchTable',switch)+tab('Bits',[1<<i for i in range(8)])+tab('EventLength',[0,4,8,12,30,10])+tab('EventFreq',[0,4,14,23,29,8])+tab('EventTone',[0,4,4,8,8,6])+tab('Bar',[0,0x80,0xa0,0xa8,0xaa])+tab('BarRev',[0,1,5,21])+tab('Times5',[i*5 for i in range(10)])
digits=['75757','26227','71747','71717','55711','74717','74757','71111','75757','75717'];digits[0]='75557';digits[8]='75757'
logic+=tab('DigitLeft',[int(v)<<5 for d in digits for v in d])+tab('DigitRight',[int(v)<<1 for d in digits for v in d])
fatalart=[];persons=[]
for i,p in enumerate(p0):
 region=[0xf0]*12 if i==0 else ([0]*5+[255]*7 if i==1 else [255]*7+[0]*5)
 person=[v&g for v,g in zip(p,region)];cart=[v&(~g&255) for v,g in zip(p,region)];persons.append(person)
 for phase in range(5):
  if phase==0:art=p[:]
  elif phase==4:art=person[:]
  else:
   art=[]
   for j,(pv,cv,g) in enumerate(zip(person,cart,region)):
    if phase==1:f=cv & (0xaa if j%2 else 0x55)
    elif phase==2:f=((cv<<1)|(cv>>1)) & (0x88 if j%2 else 0x11)
    else:f=((cv>>1)|(cv<<1)) & (0x80 if j%3==0 else 0x01 if j%3==1 else 0)
    art.append(pv|(f&(~g&255)))
  assert all((v&g)==pv for v,g,pv in zip(art,region,person));fatalart.append(art)
logic+='FatalLo\n    .byte '+','.join('<FatalArt'+str(i) for i in range(15))+'\nFatalHi\n    .byte '+','.join('>FatalArt'+str(i) for i in range(15))+'\n'+''.join(tab('FatalArt'+str(i),v) for i,v in enumerate(fatalart))
logic+='CollLo\n    .byte '+','.join('<Coll'+str(i) for i in range(8))+'\nCollHi\n    .byte '+','.join('>Coll'+str(i) for i in range(8))+'\n'+''.join(tab('Coll'+str(i),v) for i,v in enumerate(cl))
logic+='    echo "LOGIC_END ",*\n'+gates
# Fix reset clear bound: clear application only (no stack return address). 107 bytes max, actual variables <=120.
logic=logic.replace('    ldx #107\nClearGame',f'    ldx #{addr-129}\nClearGame')
# renderer initializes HUD colors and art even at cold start; same kernel uses pointer colors.
# distinct unused reset pages, no hot bank code except gate.
def planner(actor):
 st=ram+'    seg CODE\n    org $f000\n'
 st+=f'''    lda goal{actor+1}
    sta temp
    asl
    asl
    asl
    sec
    sbc temp
    sta temp
    lda goal{2-actor}
    cmp #$ff
    bne HaveSecondary
    lda #6
HaveSecondary
    clc
    adc temp
    tax
    lda PolicyLo,x
    sta ptr
    lda PolicyHi,x
    sta ptr+1
    ldy pairid
    lda (ptr),y
    jmp PlanReturn
'''
 st+='PolicyLo\n    .byte '+','.join('<Policy'+str(i) for i in range(42))+'\nPolicyHi\n    .byte '+','.join('>Policy'+str(i) for i in range(42))+'\n'+''.join(tab('Policy'+str(i),v) for i,v in enumerate(policies[actor]))
 return st+'    echo "PLAN_END ",*\n'+gates
for i,src in enumerate([logic,render,planner(0),planner(1)]):
 p=out/f'bank{i}.asm';p.write_text(src);r=subprocess.run([str(dasm),p.name,'-f3',f'-obank{i}.bin',f'-lbank{i}.lst',f'-sbank{i}.sym'],cwd=out,capture_output=True,text=True);(out/f'bank{i}.log').write_text(r.stdout+r.stderr);print(i,r.stdout,r.stderr);assert r.returncode==0
rom=b''.join((out/f'bank{i}.bin').read_bytes() for i in range(4));assert len(rom)==16384,(len(rom),[(out/f'bank{i}.bin').stat().st_size for i in range(4)]);(out/'prototype.bin').write_bytes(rom)
(out/'design.json').write_text(json.dumps(dict(sha256=hashlib.sha256(rom).hexdigest(),ram=syms,app_bytes=addr-128,nodes=nodes,edges=dict(E),targets=T,joint_states=len(S),policy_routes=84*len(S),concurrent_edges=concurrent_edges,maxroute=maxroute,serial=serial,art0=p0,art1=p1,fatalart=fatalart,persons=persons,art_addresses=artlabels,occlusion_min=minvis,occlusion_full=full,pf0=pf0,pf2=pf2,pf1=pf1,switch=switch),indent=2));print('RAM',addr-128,'ROM',hashlib.sha256(rom).hexdigest())
