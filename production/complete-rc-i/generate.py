from pathlib import Path
import re, json, heapq
D=Path(__file__).parent; B=D.parent/'base/A3_classic_C15'; R=D/'RC4'; R.mkdir(exist_ok=True)
# four columns, five rows, alternate loops; all coordinates even and within visible area
xs=[20,60,100,140]; ys=[26,62,98,134,174]; nodes=[(x,y) for y in ys for x in xs]
# missing edges create maze walls while still allowing alternate paths
h=[[1,1,1],[1,0,1],[1,1,1],[0,1,0],[1,1,1]]
v=[[1,1,0,1],[1,1,1,1],[1,0,1,1],[1,1,1,1]]
edges=[]
for j,row in enumerate(h):
 for i,a in enumerate(row):
  if a: edges.append((4*j+i,4*j+i+1))
for j,row in enumerate(v):
 for i,a in enumerate(row):
  if a: edges.append((4*j+i,4*(j+1)+i))
adj=[[] for _ in nodes]
for a,b in edges:
 w=sum(abs(x-y) for x,y in zip(nodes[a],nodes[b])); adj[a].append((b,w));adj[b].append((a,w))
# targets TV right top, stereo left middle, VHS right bottom, checkout lower center
T=[3,8,15,17]; starts=[17,0,19]
def nxt(goal):
 d=[9999]*20;d[goal]=0;q=[(0,goal)]
 while q:
  dist,u=heapq.heappop(q)
  if dist!=d[u]:continue
  for v,w in adj[u]:
   if d[v]>dist+w:d[v]=dist+w;heapq.heappush(q,(d[v],v))
 assert max(d)<9999
 return [min(adj[i],key=lambda p:(p[1]+d[p[0]],p[0]))[0] if i!=goal else i for i in range(20)]
# nearest goal policy variant: different deterministic preferences
routes=[nxt(t) for t in T]; patrol=[adj[i][(i%len(adj[i]))][0] for i in range(20)]
# bit table allowed directions at each node/edge; coordinates get exact row/col and segment masks
# use direct x/y tables: XMaskR/L bit identifies horizontal segment including starting endpoint, YMaskD/U similarly
xr=[];xl=[];yd=[];yu=[]
for x in range(160):
 xr.append(sum(1<<i for i in range(3) if xs[i]<=x<xs[i+1]));xl.append(sum(1<<i for i in range(3) if xs[i]<x<=xs[i+1]))
for y in range(192):
 yd.append(sum(1<<i for i in range(4) if ys[i]<=y<ys[i+1]));yu.append(sum(1<<i for i in range(4) if ys[i]<y<=ys[i+1]))
# wall generation: carve 24cc wide lanes horizontally, 20 physical scanline wide vertical clearance; walls outline blocked regions
free=[[False]*40 for _ in range(96)]
for a,b in edges:
 x1,y1=nodes[a];x2,y2=nodes[b];lo,hi=sorted((x1,x2));ly,hy=sorted((y1,y2));
 for y in range(5,96):
  for x in range(40):
   # center of PF cell (4cc); y physical rows 2*y
   if lo-11<=4*x+2<=hi+4 and ly-7<=2*y+1<=hy+7:free[y][x]=True
wall=[[False]*40 for _ in range(96)]
for y in range(5,96):
 for x in range(40):
  if not free[y][x]:
   wall[y][x]= x in (0,39) or y in (5,95) or any(0<=x+dx<40 and 5<=y+dy<96 and free[y+dy][x+dx] for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)])
# small stock blocks at side of accessible corridor, carve wall around them; exact anchor interaction only
# PF stock variable locations x148..151, x8..11. use 3 distinct simple patterns, separate checkout marker near anchor bottom
for item,(x,y) in enumerate([(148,26),(8,98),(148,134)]):
 c=x//4;r=y//2
 for j in range(r-3,r+4):
  for k in range(c-1,c+2):wall[j][k]=False
# checkout recognizable double stripe in wall below lower lane, not in actor lane
for y in [92,94]:
 for x in range(12,18):wall[y][x]=True

def stockwall(stock):
 a=[r[:] for r in wall]
 for item,(x,y) in enumerate([(148,26),(8,98),(148,134)]):
  if stock&(1<<item):
   c=x//4;r=y//2
   for j in range(r-2,r+3):
    if item==0 or item==1 and j!=r or item==2 and j in [r-2,r,r+2]:a[j][c]=True
 return a

def pf(row,offset):
 bits=row[offset:offset+20];return (sum(int(bits[i])<<(4+i) for i in range(4)),sum(int(bits[4+i])<<(7-i) for i in range(8)),sum(int(bits[12+i])<<i for i in range(8)))
def db(a):return '\n'.join('    .byte '+','.join(f'${x:02x}' for x in a[i:i+16]) for i in range(0,len(a),16))+'\n'
def section(s,name,data):
 return re.sub(r'(?m)^'+name+r'\n(?:    \.byte[^\n]*\n)+',name+'\n'+db(data),s,count=1)
# title font (3x5 logical PF pixels)
font={'S':['111','100','111','001','111'],'H':['101','101','111','101','101'],'O':['111','101','101','101','111'],'P':['110','101','110','100','100'],'N':['101','111','111','111','101'],'D':['110','101','101','101','110'],'R':['110','101','110','101','101'],'F':['111','100','110','100','100'],'I':['111','010','010','010','111'],'E':['111','100','110','100','111'],'T':['111','010','010','010','010'],'V':['101','101','101','101','010'],'G':['111','100','101','101','111'],'A':['010','101','111','101','101'],'M':['101','111','111','101','101'],'Y':['101','101','010','010','010'],'B':['110','101','110','101','110'],'C':['111','100','100','100','111'],' ':['000']*5,'5':['111','100','111','001','111'],'3':['111','001','111','001','111'],'2':['111','001','111','100','111'],'0':['111','101','101','101','111']}
def textgrid(grid,text,y,scale=2):
 width=len(text)*4-1;left=(40-width)//2
 for i,c in enumerate(text):
  for r,bits in enumerate(font[c]):
   for dy in range(scale):
    for k,b in enumerate(bits):
     if b=='1':grid[y+r*scale+dy][left+4*i+k]=True

title=[[False]*40 for _ in range(96)]
textgrid(title,'SHOP N',14,3);textgrid(title,'DROP',32,3);textgrid(title,'FIRE',74,2)
for i,t in enumerate(('500','300','200')):
 left=2+i*13
 for j,c in enumerate(t):
  for r,bits in enumerate(font[c]):
   for dy in range(2):
    for k,b in enumerate(bits):
     if b=='1':title[59+r*2+dy][left+4*j+k]=True
 # symbol above each price matches stock token bars: 1 continuous, 2 separated, 3 separated
 for r in range(5):
  if i==0 or i==1 and r!=2 or i==2 and r%2==0:title[51+r][left+5]=True
for i in range(1,39):title[10][i]=title[85][i]=True
for j in range(10,86):title[j][1]=title[j][38]=True
for bank in (1,2,3):
 s=(B/'bank1.asm').read_text(); s=s.replace('RAMEnd\n','contactDuring ds 1\nsoundTime ds 1\nturnReq ds 1\nturnTime ds 1\nmoving ds 1\nRAMEnd\n',1)
 # fix wall palette: stable actor color; visual grace alternate player page instead of recoloring wall
 s=s.replace('    ldx grace\n    beq NormalP0\n    lda #$0e\nNormalP0\n','')
 # choose grace/fatal graphics (same footprint). title uses blank pages.
 s=s.replace('    lda PlayerPages,x\n    sta pPtr+1','    lda PlayerPages,x\n    ldx lives\n    bne P0Alive\n    lda #>Person\n    ldx ready\n    beq P0Page\n    lda #>ExplosionArt\n    jmp P0Page\nP0Alive\n    ldx grace\n    bne P0Grace\n    ldx latched\n    beq P0Page\nP0Grace\n    lda #>GraceArt\nP0Page\n    sta pPtr+1',1)
 if bank==3:
  s=s.replace('    sta pPtr+1','    lda #>BlankArt\n    sta pPtr+1',1).replace('    sta aPtr+1','    lda #>BlankArt\n    sta aPtr+1',1).replace('    sta bPtr+1','    lda #>BlankBall\n    sta bPtr+1',1)
 # bank data lengths same as A3; title grid all stock variants same
 for name,side,reg,stock in [('L1',0,1,0),('L2',0,2,0),('R0',20,0,0),('R1',20,1,0),('Left0',0,0,0),('Left1',0,0,2),('Right0',20,2,1 if bank==2 else 0),('Right1',20,2,5 if bank==2 else 4)]:
  grid=title if bank==3 else stockwall(stock)
  s=section(s,name,[pf(row,side)[reg] for row in grid])
 # muted walls and stronger identity; score-mode color shares two players: compromise retained
 s=s.replace('lda #$18','lda #$16').replace('lda #$48','lda #$46')
 art='    align 256\nGraceArt\n'+db([0]*82+[0x7e,0x42,0x7e,0x24]+[0]*74)+'    align 256\nPerson\n'+db([0]*82+[0x60,0x70,0x60,0x50]+[0]*74)+'    align 256\nExplosionArt\n'+db([0]*82+[0x68,0x73,0x64,0x51]+[0]*74)
 if bank==3: art='    align 256\nBlankArt\n'+db([0]*160)+'    align 256\nBlankBall\n'+db([2]*160)+'GraceArt = BlankArt\nPerson = BlankArt\nExplosionArt = BlankArt\n'
 # place extra art after original DataEnd table, before common gate (fits)
 s=s.replace('DataEnd\n    echo',art+'DataEnd\n    echo',1)
 s=s.replace('VWait\n    lda $284','    nop\n    nop\nVWait\n    lda $284',1)
 s=s.replace('    org $fffc','    org $ffa0\nToTitle\n    sta $fff9\n    jmp $f000\n    org $fffc')
 (R/f'bank{bank}.asm').write_text(s)
# graph + rules; preserve A3 score, contact, transaction, HUD code
s=(B/'bank0.asm').read_text();s=s.replace("; Direct active-low SWCHA P0 steering, exact Full Loop edges.\n; All three vertical columns are continuous. Horizontal connections are row-specific.\n; Diagonal policy: horizontal first if legal, then vertical. Neutral/blocked resets phase.","; Active-low SWCHA, generated maze centerline graph, bounded turn correction.");s=s.replace('RAMEnd\n','soundTime ds 1\nturnReq ds 1\nturnTime ds 1\nmoving ds 1\nRAMEnd\n',1)
# initialize title; reset round without wiping best, stack, timer.
a=s.index('    lda #3\n    sta lives');b=s.index('    org $f100',a)
s=s[:a]+'''    lda #$ff
    sta minTimer
    lda #1
    sta fireHeld
    jsr ResetRound
    lda #1
    sta mode
    jmp FrameStart
ResetRound
    lda #3
    sta lives
    lda #0
    sta scoreLo
    sta scoreHi
    sta grace
    sta latched
    sta turnTime
    sta moving
    sta soundTime
    sta lastEvent
    sta newEvent
    sta owner
    sta owner+1
    sta owner+2
    lda #$ff
    sta turnReq
    ldx #2
InitActors
    lda StartNode,x
    sta route,x
    tay
    lda NX,y
    sta px,x
    lda NY,y
    sta py,x
    lda #0
    sta phase,x
    sta dir,x
    dex
    bpl InitActors
    jsr ComputeStock
    rts
'''+s[b:]
# frame mode: 0 play, 1 title, 2 ready, 3 gameover; no input actions during other modes
start=s.index('    jsr CaptureOldAxes');end=s.index('    lda $285',start)
s=s[:start]+'''    lda mode
    beq Active
    jsr UpdateMode
    jmp FinishLogic
Active
    jsr CaptureOldAxes
    jsr MovePlayer
    lda frame
    and #1
    clc
    adc #1
    sta actorIndex
    jsr MoveActor
    lda actorIndex
    eor #3
    sta actorIndex
    jsr MoveActor
    jsr CheckContact
    jsr ReadFire
    jsr ComputeStock
    lda lives
    bne FinishLogic
    lda #3
    sta mode
    lda #0
    sta frame
    lda #30
    sta ready
    jsr UpdateBest
FinishLogic
'''+s[end:]
s=s.replace('    lda #47\n    sta $296','    lda #46\n    sta $296',1)
s=s.replace('    jsr BuildHUD\n    lda stock','    jsr AudioTick\n    jsr BuildHUD\n    lda mode\n    cmp #1\n    bne NormalRender\n    jmp ToTitle\nNormalRender\n    lda stock',1)
# player input: legal movement if held; blocked perpendicular input keeps moving toward junction for max 12 frames (unless neutral).
start=s.index('\nMovePlayer\n')+1;end=s.index('\nComputeZone\n',start)+1
# avoid gigantic coordinate LUT via short loops for current row/col and segment comparisons
s=s[:start]+'''MovePlayer
    lda $0280
    and #$f0
    cmp #$f0
    bne InputHeld
    lda #$ff
    sta turnReq
    lda #0
    sta moving
    sta turnTime
    sta phase
    rts
InputHeld
    sta upper ; renderer phase-local scratch
    ldy #0
InputScan
    lda upper
    and StickBits,y
    beq InputTry
    iny
    cpy #4
    bne InputScan
    rts
InputTry
    sty lower ; first requested direction
    jsr CanMove
    bcs DirectTurn
    ; if diagonal, look for a legal second direction before using buffer.
InputAlternate
    iny
    cpy #4
    beq BufferTry
    lda upper
    and StickBits,y
    bne InputAlternate
    jsr CanMove
    bcc InputAlternate
DirectTurn
    sty turnReq
    lda #0
    sta turnTime
    jmp PlayerPace
BufferTry
    ldy lower
    cpy turnReq
    beq BufferPending
    sty turnReq
    lda #0
    sta turnTime
    lda #12
    sta turnTime
BufferPending
    lda turnTime
    beq PlayerStop
    dec turnTime
    jsr NearTurn
    bcs BufferedPace
    lda moving
    beq PlayerStop
    lda dir
    eor turnReq
    and #2
    beq PlayerStop
    ldy dir
BufferedPace
    jsr CanMove
    bcc PlayerStop
PlayerPace
    sty dir
    lda #1
    sta moving
    lda SlowRates,y
    clc
    adc phase
    cmp #12
    bcc PlayerSave
    sbc #12
    sta phase
    ldx #0
    jmp StepActor
PlayerStop
    lda #0
    sta moving
    sta turnTime
PlayerSave
    sta phase
    rts
; If a perpendicular input is just before/after a junction, approach its center
; one legal unit at a time. Temporary probe coordinate is restored before movement.
; <= 6cc horizontal or <= 8 scanlines vertical, <=12 frames buffer, neutral clears.
NearTurn
    ldy turnReq
    cpy #2
    bcc NearRow
    ldx px
    lda NearX,x
    cmp #$40
    bcc NearFail
    cmp #$80
    bcs NearFail
    sta upper
    and #7
    tax
    jsr ColFound
    bcc NearFail
    lda upper
    and #$10
    beq NearRight
    ldy #1
    sec
    rts
NearRight
    ldy #0
    sec
    rts
NearRow
    ldx py
    lda NearY,x
    cmp #$40
    bcc NearFail
    cmp #$80
    bcs NearFail
    sta upper
    and #7
    tax
    jsr RowFound
    bcc NearFail
    lda upper
    and #$10
    beq NearDown
    ldy #2
    sec
    rts
NearDown
    ldy #3
    sec
    rts
NearFail
    clc
    rts
; Carry set if one unit in requested Y direction is legal. centerline graph.
CanMove
    cpy #2
    bcs CheckV
    ldx py
    lda NearY,x
    cmp #5
    bcs IllegalMove
    tax
RowFound
    lda HMask,x
    sta scratch
    ldx px
    cpy #0
    beq CheckRight
    lda XMask,x
    lsr
    lsr
    lsr
    lsr
    jmp TestMask
CheckRight
    lda XMask,x
TestMask
    and scratch
    beq IllegalMove
    sec
    rts
CheckV
    ldx px
    lda NearX,x
    cmp #4
    bcc ExactCol
IllegalMove
    clc
    rts
ExactCol
    tax
ColFound
    lda VMask,x
    sta scratch
    ldx py
    cpy #3
    beq CheckDown
    lda YMask,x
    lsr
    lsr
    lsr
    lsr
    jmp TestMask
CheckDown
    lda YMask,x
    jmp TestMask
; autonomous goal-based shopper. route is current next node, goal recalculated on arrival.
MoveActor
    ldx actorIndex
    ldy route,x
    lda NX,y
    cmp px,x
    bne TravelH
    lda NY,y
    cmp py,x
    bne TravelV
    ; reached graph node. resolve current shelf/checkout and choose next hop.
    stx endNode
    txa
    clc
    adc #1
    sta actorID
    jsr CountLoad
    ldx actorIndex
    ldy route,x
    ; choose available goal based on current ownership, full/partial payment rules
    lda load
    cmp #2
    bcs ChooseTill
    ldx actorIndex
    cpx #1
    bne PreferLow
    ldx #0
HighScan
    lda owner,x
    beq PickGoal
    inx
    cpx #3
    bne HighScan
    beq NoStock
PreferLow
    ldx #2
LowScan
    lda owner,x
    beq PickGoal
    dex
    bpl LowScan
NoStock
    lda load
    bne ChooseTill
    ; all stock held and cart empty: continue legal roaming, no static freeze.
    lda Patrol,y
    jmp SaveHop
ChooseTill
    ldx #3
PickGoal
    stx target
    tya
    cmp Targets,x
    bne PlanHop
    jsr Transact
    ; next frame reevaluates stock after transaction; no scripted arrival.
    rts
PlanHop
    lda GoalOffset,x
    clc
    adc route+0 ; replaced below by current node index via Y
    ; goal offset + current node
    lda GoalOffset,x
    sta scratch
    tya
    clc
    adc scratch
    tax
    lda NextHop,x
SaveHop
    ldx actorIndex
    sta route,x
    tay
    lda NX,y
    cmp px,x
    bne TravelH
    lda NY,y
    cmp py,x
    beq ActorDone
TravelV
    bcc TravelUp
    ldy #3
    bne TravelPace
TravelUp
    ldy #2
    bne TravelPace
TravelH
    bcc TravelLeft
    ldy #0
    beq TravelPace
TravelLeft
    ldy #1
TravelPace
    sty dir,x
    cpx #1
    bne Rate2
    lda Rival1Rates,y
    bne RateAdd
Rate2
    lda Rival2Rates,y
RateAdd
    clc
    adc phase,x
    cmp #12
    bcc ActorSave
    sbc #12
    sta phase,x
    jmp StepActor
ActorSave
    sta phase,x
ActorDone
    rts
StepActor
    tya
    beq StepRight
    cmp #1
    beq StepLeft
    cmp #2
    beq StepUp
    inc py,x
    rts
StepRight
    inc px,x
    rts
StepLeft
    dec px,x
    rts
StepUp
    dec py,x
    rts
'''.replace('    lda GoalOffset,x\n    clc\n    adc route+0 ; replaced below by current node index via Y\n    ; goal offset + current node\n','')+s[end:]
# exact anchor + small within same continuous edge interaction (no through wall). Existing adjacent 7x9 within node, all edges check: use exact coordinate for anchor only (wide tolerance along legal axes)
# preserve prior transaction and contact. correct collision before fire, ensure last life no player transaction already hitNow.
# separate drop and fatal sounds; event 7 indicates player cargo loss; 4 terminal
s=s.replace('    lda #3\n    sta newEvent\nNoNewHit','    lda lives\n    beq FatalCue\n    lda cargo\n    beq EmptyHit\n    lda #7\n    bne StoreHitCue\nEmptyHit\n    lda #3\n    bne StoreHitCue\nFatalCue\n    lda #4\nStoreHitCue\n    sta newEvent\nNoNewHit')
# best update on payment and gameover; session best persists restart. title/ready/result states.
idx=s.index('\nBuildHUD\n')+1;s=s[:idx]+'''UpdateBest
    lda scoreHi
    cmp bestHi
    bcc BestDone
    bne SaveBest
    lda scoreLo
    cmp bestLo
    bcc BestDone
SaveBest
    lda scoreHi
    sta bestHi
    lda scoreLo
    sta bestLo
    lda #1
    sta bestValid
BestDone
    rts
UpdateMode
    lda mode
    cmp #3
    bne CheckReady
    lda ready
    beq ModeButton
    dec ready
    jmp ModeButton
CheckReady
    cmp #2
    bne ModeButton
    dec ready
    bne ModeButton
    lda #0
    sta mode
ModeButton
    bit $0c
    bpl ModePressed
    lda #0
    sta fireHeld
    rts
ModePressed
    lda fireHeld
    bne ModeDone
    lda #1
    sta fireHeld
    lda mode
    cmp #3
    bne CheckTitle
    lda ready
    bne ModeDone
    beq NewRound
CheckTitle
    cmp #1
    bne ModeDone
NewRound
    jsr ResetRound
    lda #2
    sta mode
    lda #120
    sta ready
ModeDone
    rts
AudioTick
    lda newEvent
    beq AudioDecay
    cmp #3
    bne AudioSet
    ldx lives
    bne AudioSet
    lda #4
AudioSet
    tax
    lda soundTime
    beq StartCue
    ldy lastEvent
    lda CuePriority,x
    cmp CuePriority,y
    bcc AudioDecay
StartCue
    stx lastEvent
    lda CueCtrl,x
    sta $15
    lda CueFreq,x
    sta $17
    lda CueLen,x
    sta soundTime
AudioDecay
    lda soundTime
    beq AudioMute
    dec soundTime
    lda #5
    sta $19
    rts
AudioMute
    sta $19
    rts
CuePriority
    .byte 0,2,3,5,6,1,1,5,1
CueCtrl
    .byte 0,4,4,8,8,4,4,15,4
CueFreq
    .byte 0,10,3,23,29,25,24,15,24
CueLen
    .byte 0,7,12,16,42,3,3,20,3
'''+s[idx:]
# update best on each purchase (before HUD), keep current score. HUD modes title/ready/gameover use special character codes
s=s.replace('    jsr ScoreAdd\n    lda #2','    jsr ScoreAdd\n    jsr UpdateBest\n    lda #2')
# no artificial demo or fire injection production; keep variable for directed tests? remove injection path, test actual joystick only.
s=s.replace('    lda fireInject\n    beq PhysicalFire\n    cmp #1\n    beq Pressed\n    bne Released\nPhysicalFire\n','')
# title static screen HUD blank/ready/gameover via char mapping. Add glyphs at indices 16+ (original tables 8 rows of 16 with offsets x*8)
# insert HUD message overrides before HudRows; add font glyphs by append rows to existing table using same 3-bit layout.
s=s.replace('HudRows\n    ldy #0','''HudRows
    lda mode
    cmp #2
    beq ReadyHUD
    cmp #3
    bne NormalHUD
    lda frame
    and #$e0
    beq OverHUD
    cmp #$20
    beq ScoreLabel
    cmp #$80
    beq BestLabel
    jmp NormalHUD
ScoreLabel
    ldx #9
ScoreLabelLoop
    lda ScoreChars,x
    sta chars,x
    dex
    bpl ScoreLabelLoop
    jmp NormalHUD
BestLabel
    ldx #9
BestLabelLoop
    lda BestChars,x
    sta chars,x
    dex
    bpl BestLabelLoop
    jmp NormalHUD
ReadyHUD
    ldx #9
ReadyLoop
    lda ReadyChars,x
    sta chars,x
    dex
    bpl ReadyLoop
    jmp NormalHUD
OverHUD
    ldx #9
OverLoop
    lda OverChars,x
    sta chars,x
    dex
    bpl OverLoop
NormalHUD
    ldy #0''',1)
# correct displayed best phases: mode3 frame bit7 toggles; best label when bit7 set except gameover interval.
# add glyphs to tables using exact original encoding patterns and 8-byte stride. GH etc offset 128 onwards.
for label,scale in [('GF',1),('GFH',32),('GR',1),('GRH',16)]:
 m=re.search(r'(?m)^'+label+r'\n((?:    \.byte[^\n]*\n)+)',s);old=[int(x,16) for x in re.findall(r'\$([0-9a-f]{2})',m.group(1))];
 # original 128 bytes, append glyphs for B,E,R,A,D,Y,G,M,O,V. GF/GR differ horizontal alignment; use existing digit template widths
 # GF low PF0 style and GR low PF2? existing GF and GR low look same except digit0 = 0e vs07; shift GF 1 bit.
 chars='BERADYGMOVSCT'; new=[]
 for ch in chars:
  vals=[int(row,2) for row in font[ch]]+[0,0,0]
  if label=='GF':vals=[v<<1 for v in vals]
  if label=='GFH':vals=[v<<5 for v in vals]
  if label=='GRH':vals=[v<<4 for v in vals]
  new+=vals
 s=s[:m.start(1)]+db(old+new)+s[m.end(1):]
# remove old path & coords, replace with new compact tables
start=s.index('\nStartX\n')+1;end=s.index('\nLogicEnd\n',start)+1
def near_index(vals,n,reach):
 return [next((i if pos==v else 0x40|i|(0x10 if v<pos else 0) for i,v in enumerate(vals) if abs(pos-v)<=reach),0x80) for pos in range(n)]
tables={'StartNode':starts,'NX':[x for x,y in nodes],'NY':[y for x,y in nodes],'Targets':T,'StockBits':[1,2,4],'SlowRates':[6,6,10,10],'Rival1Rates':[5,5,8,8],'Rival2Rates':[4,4,7,7],'StickBits':[128,64,16,32],'RowY':ys,'ColX':xs,'HMask':[sum(b<<i for i,b in enumerate(r)) for r in h],'VMask':[sum(v[j][i]<<j for j in range(4)) for i in range(4)],'XMask':[a|(b<<4) for a,b in zip(xr,xl)],'YMask':[a|(b<<4) for a,b in zip(yd,yu)],'NearX':near_index(xs,160,6),'NearY':near_index(ys,192,8),'GoalOffset':[0,20,40,60],'NextHop':sum(routes,[]),'Patrol':patrol,'ReadyChars':[88,88,144,136,152,160,168,88,88,88],'OverChars':[176,152,184,136,88,192,200,136,144,88],'ScoreChars':[88,88,208,216,192,144,136,88,88,88],'BestChars':[88,88,88,128,136,208,224,88,88,88]}
s=s[:start]+''.join(k+'\n'+db(a) for k,a in tables.items())+s[end:]
s=s.replace('    org $fffc','    org $ffa0\nToTitle\n    sta $fff9\n    jmp $f000\n    org $fffc')
(R/'bank0.asm').write_text(s)
(R/'geometry.json').write_text(json.dumps(dict(nodes=nodes,edges=edges,targets=T,starts=starts,free=free,wall=wall,stock_masks=[stockwall(i) for i in range(8)],route=routes),indent=2))
