from pathlib import Path
import heapq, collections, subprocess, hashlib, json, sys
D=Path(__file__).resolve().parent; ROOT=D.parent; dasm=ROOT/'kit/kit/bin/dasm'
variant=sys.argv[1] if len(sys.argv)>1 else 'R9_concurrent'; out=D/variant;out.mkdir(exist_ok=True)
serial=variant.endswith('serial')
paired='paired' in variant
gap=20 if 'gap20' in variant else 22 if 'gap22' in variant else 24
early='early' in variant
fixearly='fixearly' in variant
loaded='loadhud' in variant
styled='shelfHUD' in variant
bigitems='bigitems' in variant
colored='color' in variant
intervals=(0,2) if paired else (0,1,2)
nodes=[(x,y) for y in (34,74,114,152) for x in (36,72,112)]+[(72,10),(72,176)]
E=collections.defaultdict(list)
def edge(a,b):
 w=sum(abs(x-y) for x,y in zip(nodes[a],nodes[b]));E[a].append((b,w));E[b].append((a,w))
for i in range(4):edge(i*3,i*3+1);edge(i*3+1,i*3+2)
for i in range(3):edge(i*3+1,(i+1)*3+1)
edge(1,12);edge(10,13)
for i in intervals:
 for j in (0,2):edge(i*3+j,(i+1)*3+j)
allowed=lambda a,b:nodes[b][1]-nodes[a][1]>=gap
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
    assert yb-ya>=gap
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
p0=[[0xc0,0xc0,0x40,0xe0,0x70,0x6f,0x69,0x6f,0x46,0x40,0xa5,0xa5], [0x24,0x7e,0x5a,0x42,0x7e,0x24,0x24,0x3c,0x7e,0x3c,0x18,0x18], [0x18,0x18,0x3c,0x7e,0x3c,0x24,0x24,0x7e,0x42,0x5a,0x7e,0x24]]
p1=[0x30,0x30,0x20,0x70,0x38,0x2f,0x29,0x2f,0x26,0x20,0x52,0x52]
if 'artB' in variant:
 p0[0]=[0xc0,0xc0,0x40,0x60,0x70,0x4f,0x49,0x4f,0x46,0x40,0xa5,0xa0]
 p0[1]=[0x24,0x7e,0x42,0x5a,0x7e,0x18,0x18,0x3c,0x7e,0x3c,0x18,0x18]
 p0[2]=[0x18,0x18,0x3c,0x7e,0x3c,0x18,0x18,0x7e,0x5a,0x42,0x7e,0x24]
if 'artC' in variant or loaded:
 p0[0]=[0xc0,0xc0,0x40,0x60,0x70,0x4f,0x49,0x4f,0x46,0x40,0xa5,0xa0]
 p0[1]=[0x24,0x7e,0x42,0x5a,0x7e,0x18,0x18,0x3c,0x7e,0x3c,0x18,0x18]
 p0[2]=[0x18,0x18,0x3c,0x7e,0x3c,0x18,0x18,0x7e,0x5a,0x42,0x7e,0x24]
 p1=[112,112,48,120,60,47,105,63,62,48,86,86]
if loaded:
 p0.append([0xc0,0xc0,0x40,0x62,0x75,0x4f,0x4f,0x4f,0x46,0x40,0xa5,0xa0])
def mask(a,ref=False):return {(x*2+k,y) for y,v in enumerate(a) for x in range(8) for k in (0,1) if v&(1<<(x if ref else 7-x))}
# LUT of exact mask overlap in 32 x24 relative domain (dx=-16..15, dy=-12..11).
cl=[];minvis=999;full=0
for p,ref in [(p0[0],False),(p0[0],True),(p0[1],False),(p0[2],False)]+([(p0[3],False),(p0[3],True)] if loaded else []):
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
pf0=[];pf2=[[],[]];pf1=[[] for _ in range(8)];pfc=[];walls=[]
rows=(34,74,114,152)
for y in range(192):
 bits=[0]*20
 if y in (8,9,188,189):bits[16:20]=[1]*4
 elif 10<=y<(30 if bigitems else 32) or (168 if bigitems else 166)<=y<188:bits[16]=1
 elif y in ((30,31,166,167) if bigitems else (32,33,164,165)):
  # cap starts above/below outside aisle. central opening remains open.
  bits[7:17]=[1]*10
 elif (32 if bigitems else 34)<=y<(166 if bigitems else 164):
  bits[7]=1
  for i,(r,n) in enumerate(zip(rows,rows[1:])):
   if r+14<=y<n-2:
    if i in intervals:bits[13:16]=[1]*3
    else:bits[8:16]=[1]*8
 walls.append(bits[:]);pf0.append(0)
 # money: central diamond/coin, distinct 4/8/16 pixel outline; only when free.
 for state in range(2):
  b=bits[:]
  if state and 77<=y<=81:
   k=y-77
   b[19]=int(k in (0,1,3,4));b[18]=int(k in (1,2,3))
  pf2[state].append(sum(b[i]<<(i-12) for i in range(12,20)))
 for state in range(8):
  b=bits[:]
  # four-line package silhouette (top, body, open middle seam, base)
  for flag,top in ((1,36 if bigitems else 37),(2,154 if bigitems else 155)):
   if state&flag and top<=y<=top+(5 if bigitems else 3):
    k=y-top
    if bigitems:
     shapes=[[[9,10],[8,9,10],[8,10],[8,10],[8,9,10],[8,9,10]], [[9],[9],[8,9,10],[8,10],[8,9,10],[8,9,10]], [[9],[8,9,10],[8,9,10],[8,9,10],[9,10],[9]], [[8,10],[8,9,10],[8,10],[8,9,10],[8,9,10],[9,10]]]
     shape=shapes[(state>=4)+2*(flag==2)][k]
    else:shape=[9,10] if k==0 else [8,9,10] if k in (1,3) else [8,10]
    for j in shape:b[j]=1
  # permanent checkout: taller stepped cash register silhouette (5 rows)
  if state&4 and 117<=y<=121:
   k=y-117
   for j in ([10] if k==0 else [9,10] if k==1 else [8,9,10,11] if k in (2,4) else [8,11]):b[j]=1
  pf1[state].append(sum(b[i]<<(11-i) for i in range(4,12)))
 pfc.append(0x2a if 37<=y<=40 or 155<=y<=158 else (0x4a if styled else 0xba) if 77<=y<=81 else (0xba if styled else 0x4a) if 117<=y<=121 else 0x86)
 if bigitems and (36<=y<=41 or 154<=y<=159):pfc[-1]=0x2a
 if styled:
  for i,(r,n) in enumerate(zip(rows,rows[1:])):
   if r+14<=y<n-2:
    k=y-r-14
    if k<4:pfc[-1]=0x8a
    elif 10<=k<14:pfc[-1]=0x88
    elif y>=n-6:pfc[-1]=0x84
# only physically reachable even anchors; handoff covers three equal static rows (including color when enabled)
switch=[]
for y in range(256):
 if 10<=y<=152 and y%2==0:
  c=next((x for x in range(y+(12 if early else 14),min(y+22,y+gap-2)) if x+1<192 and all(arr[x-1]==arr[x]==arr[x+1] for arr in [pf0,*pf2,*pf1]+([pfc] if colored else [])) and len({arr[x] for arr in pf1})==1 and len({arr[x] for arr in pf2})==1 and x+3<=y+gap),None)
  if c is None:raise Exception(('switch',y,gap,colored))
  switch.append(c)
 else:switch.append(24)
# layout shared RAM. No scratch overlap with stack, mode & events explicit.
vars='''px py r1x r1y r2x r2y r1dir r2dir face lives grace clock next0 next1 activeY oldpx oldpy switchY routePhase lowerPos n1 n2 cargo1 cargo2 paid1 paid2 goal1 goal2'''.split()+['owner:4']+'moveActor moveNode moveActive ptr:2 scratch pick1 pick2 contention moves1 moves2 lastGoal dest1 dest2 cmd1 cmd2 pairid oldr1x oldr1y oldr2x oldr2y pose p0ptr:2 p1ptr:2 p2ptr:2 pfL:2 pfR:2 score pcargo ppaid ppick lost event audioTime hud0:5 hud1:5 hudload hudlife mode restart temp dx dy collisionActor collisionPtr:2 bitmask midx midy moneyTaken pf2ptr:2 timerFault minTimer fatalAge fatalbuf:12 endX endY stepX stepY'.split()
if loaded:
 vars=[v for v in vars if v not in ('moveActor','moveNode','lastGoal','cmd1','cmd2','restart','midx','midy')]
 vars=[v+':5' if v in ('hudload','hudlife') else v for v in vars]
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
artbase=0xfa00; padding=176 if loaded else 192; artlist=[*p0[:3],p1]+([p0[3]] if loaded else []); artlabels=[artbase+padding+i*(padding+12) for i in range(len(artlist))]
# Renderer code uses original R5b position/beam schedule, with pointer prep from bank0.
s=(ROOT/'prior/R5b_rotating_stock/prototype.asm').read_text(); frame=s[s.index('\nFrame\n'):s.index('\nLogic\n')]
frame=frame.replace('    lda #34\n    sta $296','    lda #33\n    sta $296')
frame=frame.replace('    lda #$86\n    sta $08','    lda #$86\n    sta $08',1)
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
    lda #$86
    sta $08
    ldy #8
    lda mode
    beq NormalStart
    jmp FatalVisible
NormalStart
    lda #0
Visible''')
frame=frame.replace('    lda PF0Table,y','    lda #$00').replace('    lda PF1Table,y','    lda (pfL),y').replace('    lda PF2Table,y','    lda (pf2ptr),y')
frame=frame.replace('    iny\n    cpy switchY\n    beq Mid\nContinue','    nop\n    lda (pfR),y\n    sta $0e\n    iny\n    cpy switchY\n    beq Mid\nContinue')
if colored:
 frame=frame.replace('    lda #$00\n    sta $0d','    lda PFColor,y\n    sta $08').replace('    nop\n    lda (pfR),y','    lda (pfR),y')
# Timing: first right PF write after c~48, left PF1 ends c~39. Handoff branches skip right write; all patterns equal there.
old='    tya\n    sec\n    sbc py\n    tax\n    lda Sprite0,x';assert frame.count(old)==4;frame=frame.replace(old,'    lda (p0ptr),y')
frame=frame.replace('    tya\n    sec\n    sbc activeY\n    tax\n    lda Sprite1,x','    lda (p1ptr),y')
frame=frame.replace('\nMid\n','\n    align 256\nMid\n')
frame=frame.replace('    lda r2y\n    sta activeY','    lda p2ptr\n    sta p1ptr\n    lda p2ptr+1\n    sta p1ptr+1')
frame=frame.replace('    lda #$84','    lda #$86')
if loaded:
 frame=frame.replace('    lda hudload\n','    lda hudload,y\n').replace('    lda hudlife\n','    lda hudlife,y\n')
 # two indexed reads cost 2 extra cycles, remove one NOP from HUD wait to preserve right PF writes
 frame=frame.replace('    nop\n'*7,'    nop\n'*6,1)
if styled:
 frame=frame.replace('HUDLoop\n    sta $02\n    lda hud0,y','HUDLoop\n    sta $02\n    ldx HUDRow,y\n    lda hud0,x').replace('lda hud1,y','lda hud1,x').replace('lda hudload,y','lda hudload,x').replace('lda hudlife,y','lda hudlife,x').replace('    nop\n'*6,'    nop\n'*4,1).replace('    cpy #5\n    bne HUDLoop','    cpy #7\n    bne HUDLoop').replace('    sta $0f\n    sta $02\n    sta $02\n    lda #1\n    sta $0a','    sta $0f\n    lda #1\n    sta $0a')
if fixearly:
 if styled:frame=frame.replace('NormalStart\n    lda #0','NormalStart\n    ldx #0\n    lda #0')
 frame=frame.replace('    sta $02\n    lda next0\n    sta $1b\n    lda lowerPos','    sta $02\n    stx $1c\n    lda next0\n    sta $1b\n    lda lowerPos')
# bank gate instead of local Logic/WaitOS. Wait happens in bank0; timer used same as prior.
a=frame.index('    jsr Logic\n');b=frame.index('\nPosition\n',a);frame=frame[:a]+'    jmp ToLogic\n'+frame[b:]
# 192-byte packed table blocks; page crossings explicitly allowed (one extra cycle).
pf2base=0xf200; pf1base=pf2base+384
render=ram+'    seg CODE\n    org $f000\n'+frame+'\n    echo "RENDER_CODE_END ",*\n    org $f200\n'+''.join(tab('PF2_'+str(i),v) for i,v in enumerate(pf2))+''.join(tab('PF1_'+str(i),v) for i,v in enumerate(pf1))+'    org $fa00\n'
for i,v in enumerate(artlist):render+=f'    ds {padding},0\n'+tab('Art'+str(i),v)
render+=f'    ds {padding},0\n'+r'''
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
'''+(tab('PFColor',pfc) if colored else '')+(tab('HUDRow',[0,0,1,2,3,4,4]) if styled else '')+'    echo "RENDER_END ",*\n'+gates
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
    beq TryVert
    cmp #36
    beq SideVert
    cmp #112
    bne MoveDone
SideVert
    lda py
    cmp #34
    bcc MoveDone
    cmp #154
    bcs MoveDone
TryVert
    lda $280
    and #$10
    bne TryDown
    lda px
    cmp #72
    beq CentralUp
    lda py
    cmp #34
    beq MoveDone
    jmp SideUpOK
CentralUp
    lda py
    cmp #10
    beq MoveDone
SideUpOK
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
    lda px
    cmp #72
    beq CentralDown
    lda py
    cmp #152
    beq MoveDone
    jmp SideDownOK
CentralDown
    lda py
    cmp #176
    beq MoveDone
SideDownOK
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
if paired:
 logic=logic.replace('    jmp SideUpOK','    cmp #114\n    beq MoveDone\n    jmp SideUpOK').replace('    jmp SideDownOK','    cmp #74\n    beq MoveDone\n    jmp SideDownOK')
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
if fixearly:
 logic=logic.replace('    sbc #27\n    sta lowerPos','    sbc #36\n    sta lowerPos')
if loaded:
 logic=logic.replace('    lda pose\n    asl\n    clc\n    adc temp\n    tay','    lda pose\n    cmp #2\n    bcs ContactPose\n    ldx pcargo\n    beq ContactPose\n    clc\n    adc #4\nContactPose\n    asl\n    clc\n    adc temp\n    tay')
 logic=logic.replace('    ldx pose\n    lda PoseLo,x','    ldx pose\n    cpx #2\n    bcs DrawPose\n    lda pcargo\n    beq DrawPose\n    txa\n    clc\n    adc #4\n    tax\nDrawPose\n    lda PoseLo,x')
 # no leading zero for magnitude <10, draw single digit next to sign; skip second digit via dedicated loop.
 logic=logic.replace('Magnitude\n    ldx #$70\n    stx hud0+2\n    ldx #0','Magnitude\n    ldx #$70\n    stx hud0+2\n    cmp #10\n    bcs TwoDigits\n    tax\n    lda Times5,x\n    tax\n    ldy #0\nOneDigit\n    lda DigitLeft,x\n    sta hud1,y\n    inx\n    iny\n    cpy #5\n    bne OneDigit\n    jmp HUDRight\nTwoDigits\n    ldx #0')
 logic=logic.replace('    ldx pcargo\n    lda Bar,x\n    sta hudload\n    ldx lives\n    lda BarRev,x\n    sta hudlife','HUDRight\n    ldx pcargo\n    lda Times5,x\n    tax\n    ldy #0\nLoadRows\n    lda LoadGlyph,x\n    sta hudload,y\n    inx\n    iny\n    cpy #5\n    bne LoadRows\n    ldx lives\n    lda Times5,x\n    tax\n    ldy #0\nLifeRows\n    lda LifeGlyph,x\n    sta hudlife,y\n    inx\n    iny\n    cpy #5\n    bne LifeRows')
# table data
logic+=f'RivalArt = ${artlabels[3]:04x}\nPoseLo\n    .byte '+','.join('$%02x'%(artlabels[i]&255) for i in ([0,0,1,2,4,4] if loaded else [0,0,1,2]))+'\nPoseHi\n    .byte '+','.join('$%02x'%(artlabels[i]>>8) for i in ([0,0,1,2,4,4] if loaded else [0,0,1,2]))+'\n'
logic+=tab('PFLo',[(pf1base+i*192)&255 for i in range(8)])+tab('PFHi',[(pf1base+i*192)>>8 for i in range(8)])+tab('PF2Lo',[(pf2base+i*192)&255 for i in range(2)])+tab('PF2Hi',[(pf2base+i*192)>>8 for i in range(2)])
logic+=tab('NodeX',[x for x,y in nodes])+tab('NodeY',[y for x,y in nodes])+tab('TargetNode',T)+tab('ParkTarget',[12,13])+tab('Capacity',[1,2])+tab('Prices',[1,2,3,4])+tab('RowOffset',[14*i for i in range(14)])+tab('PairIndex',[idx.get((a,b),0) for a in range(14) for b in range(14)])+tab('SwitchTable',switch)+tab('Bits',[1<<i for i in range(8)])+tab('EventLength',[0,4,8,12,30,10])+tab('EventFreq',[0,4,14,23,29,8])+tab('EventTone',[0,4,4,8,8,6])+tab('Bar',[0,0x80,0xa0,0xa8,0xaa])+tab('BarRev',[0,1,5,21])+tab('Times5',[i*5 for i in range(10)])
digits=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717']
logic+=tab('DigitLeft',[int(v)<<5 for d in digits for v in d])+tab('DigitRight',[int(v)<<1 for d in digits for v in d])
fatalart=[];persons=[]
for i,p in enumerate(p0[:3]):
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
logic+='CollLo\n    .byte '+','.join('<Coll'+str(i) for i in range(len(cl)))+'\nCollHi\n    .byte '+','.join('>Coll'+str(i) for i in range(len(cl)))+'\n'+''.join(tab('Coll'+str(i),v) for i,v in enumerate(cl))
if loaded:
 bars=[0,0x80,0xa0,0xa8,0xaa]
 logic+=tab('LoadGlyph',[z for n in range(5) for z in [bars[n],bars[n],bars[n],bars[n],0xaa]])
 # three tiny person icons, 2-cell shoulders/legs, one-cell head/body
 life=[0,1,9,73];wide=[0,3,27,219]
 logic+=tab('LifeGlyph',[z for n in range(4) for z in [life[n],wide[n],life[n],life[n],wide[n]]])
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
from PIL import Image,ImageDraw
im=Image.new('RGB',(160,228),(0,0,0));dr=ImageDraw.Draw(im)
for y in range(8,192):
 f0=0;f2=pf2[1][y];fl=pf1[3][y];fr=pf1[7][y]
 left=[False]*4+[bool(fl&(1<<(7-i))) for i in range(8)]+[bool(f2&(1<<i)) for i in range(8)]
 right=[False]*4+[bool(fr&(1<<(7-i))) for i in range(8)]+[bool(f2&(1<<i)) for i in range(8)]
 for j,v in enumerate(left+right[::-1]):
  if v:dr.rectangle((4*j,y+16,4*j+3,y+16),fill=(56,92,190) if not colored else {0x86:(56,92,190),0x2a:(234,194,84),0xba:(104,180,158),0x4a:(220,96,86),0x8a:(100,115,230),0x88:(80,89,208),0x84:(36,40,176)}[pfc[y]])
for x,y,art,c in [(72,114,p0[0],(234,234,233)),(36,74,p1,(194,61,60)),(112,152,p1,(81,179,80))]:
 for dx,dy in mask(art):dr.point((x-2+dx,y+16+dy),fill=c)
im.resize((640,480),Image.Resampling.NEAREST).save(out/'concept_NOT_EMULATOR.png')
for i,src in enumerate([logic,render,planner(0),planner(1)]):
 p=out/f'bank{i}.asm';p.write_text(src);r=subprocess.run([str(dasm),p.name,'-f3',f'-obank{i}.bin',f'-lbank{i}.lst',f'-sbank{i}.sym'],cwd=out,capture_output=True,text=True);(out/f'bank{i}.log').write_text(r.stdout+r.stderr);print(i,r.stdout,r.stderr);assert r.returncode==0
rom=b''.join((out/f'bank{i}.bin').read_bytes() for i in range(4));assert len(rom)==16384,(len(rom),[(out/f'bank{i}.bin').stat().st_size for i in range(4)]);(out/'prototype.bin').write_bytes(rom)
(out/'design.json').write_text(json.dumps(dict(sha256=hashlib.sha256(rom).hexdigest(),ram=syms,app_bytes=addr-128,nodes=nodes,edges=dict(E),targets=T,joint_states=len(S),policy_routes=84*len(S),concurrent_edges=concurrent_edges,maxroute=maxroute,serial=serial,art0=p0,art1=p1,fatalart=fatalart,persons=persons,art_addresses=artlabels,occlusion_min=minvis,occlusion_full=full,pf0=pf0,pf2=pf2,pf1=pf1,switch=switch,walls=walls,pfc=pfc,colored=colored,gap=gap,intervals=intervals,loaded=loaded,padding=padding,styled=styled,bigitems=bigitems),indent=2));print('RAM',addr-128,'ROM',hashlib.sha256(rom).hexdigest())
