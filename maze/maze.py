#!/usr/bin/env python3
"""Generate an experimental grid-based NTSC F6 ROM, not a production release."""
from collections import deque
from pathlib import Path
# 8x8, symmetrical maze with loops and junctions. # = shelf.
MAP=['...##...','.##...#.','........','.#..##.#','..#..#..','.##..#..','.......#','#......#']
walk={y*8+x for y,r in enumerate(MAP) for x,c in enumerate(r) if c=='.'}
spawn=[0,7,18,21,32,39,50,53]
checkout=59
assert set(spawn+[checkout])<=walk

def neighbors(p):
    x,y=p%8,p//8
    return [q if q in walk else p for q in (p-8 if y else -1,p+8 if y<7 else -1,p-1 if x else -1,p+1 if x<7 else -1)]
def distances(target):
    d={target:0}; q=deque([target])
    while q:
        p=q.popleft()
        for n in neighbors(p):
            if n not in d:d[n]=d[p]+1;q.append(n)
    assert set(d)==walk
    return d
def route(target):
    d=distances(target)
    return [min(neighbors(p),key=lambda n:d[n]) if p in walk else p for p in range(64)]
def table(name,data):return name+'\n'+''.join('    .byte '+','.join(str(v) for v in data[i:i+16])+'\n' for i in range(0,len(data),16))
A=r'''    processor 6502
    seg.u RAM
    org $80
pos ds 5
owners ds 8
cargo ds 5
life ds 1
grace ds 1
clock ds 1
scorelo ds 1
scorehi ds 1
sign ds 1
bestlo ds 1
besthi ds 1
bestsign ds 1
bestvalid ds 1
money ds 1
moneylife ds 1
mode ds 1
blast ds 1
who ds 1
item ds 1
ptr ds 2
delta ds 2
direction ds 1
oldlo ds 1
oldhi ds 1
row ds 1
mask ds 1
left ds 1
right ds 1
color ds 1
stock ds 8
hud ds 20
chars ds 8
idx ds 1
rng ds 1
stepcount ds 1
targets ds 5
playerrow ds 1
wallmask ds 1
showplayer ds 1
fx ds 1
progress ds 1
rivalMasks ds 8
humanPtr ds 2
cartPtr ds 2
pDest ds 1
pPhase ds 1
queued ds 1
contactTile ds 1
scoretop ds 1
besttop ds 1
oldtop ds 1
spriteY ds 1
moveX ds 1
moveY ds 1
fxKind ds 1
travelDir ds 1
reserve ds 1
RamEnd = *
    IF RamEnd > $f8
    ERR
    ENDIF
    seg CODE
    org $0000
    rorg $f000
Start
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
    sta 0,x
    dex
    bpl ClearTIA
    jsr NewGame
    lda #2
    sta mode
Frame
    lda #2
    sta $01
    sta $00
    sta $02
    sta $02
    sta $02
    lda #0
    sta $00
    lda #43
    sta $296
    jsr MakeHUD
    lda #255
    sta oldlo
    lda moneylife
    beq NoMoneyPrep
    lda money
    lsr
    lsr
    lsr
    sta oldlo
    lda money
    and #7
    tax
    lda Bits,x
    sta oldhi
NoMoneyPrep
    ; The HUD scratch has no live values during maze rendering.
    lda #0
    ldx #7
ClearRivalMasks
    sta rivalMasks,x
    dex
    bpl ClearRivalMasks
    ldx #4
PrepRivals
    lda pos,x
    and #7
    tay
    lda Bits,y
    sta item
    lda pos,x
    lsr
    lsr
    lsr
    tay
    lda rivalMasks,y
    ora item
    sta rivalMasks,y
    dex
    bne PrepRivals
    ; Exact-ROM sprite pointers to page-aligned zero-padded masks.
    lda #0
    sta humanPtr
    sta cartPtr
    lda pPhase
    and #4
    beq HumanA
    lda #>HumanWalkB
    bne HumanSet
HumanA
    lda #>HumanWalkA
HumanSet
    sta humanPtr+1
    lda mode
    cmp #1
    bne NormalCart
    lda #>CartGone
    ldx blast
    beq SelectCart
    lda #>CartBurstB
    cpx #15
    bcc SelectCart
    lda #>CartBurstA
    bne SelectCart
NormalCart
    lda #>CartEmpty
    ldx cargo
    beq SelectCart
    lda #>CartFull
SelectCart
    sta cartPtr+1
    lda pos
    lsr
    lsr
    lsr
    tax
    lda YPos,x
    sta moveY
    lda pos
    and #7
    tax
    lda XPos,x
    sta moveX
    ldy pPhase
    beq PlayerPositioned
    lda pDest
    sec
    sbc pos
    cmp #8
    beq SlideDown
    cmp #$f8
    beq SlideUp
    cmp #1
    beq SlideRight
    ; left, 16 clocks normally; the central PF0 gap is 32 clocks.
    lda XSteps,y
    cpx #4
    bne SlideLeftOffset
    asl
SlideLeftOffset
    sta item
    lda moveX
    sec
    sbc item
    sta moveX
    jmp PlayerPositioned
SlideRight
    lda XSteps,y
    cpx #3
    bne SlideRightOffset
    asl
SlideRightOffset
    clc
    adc moveX
    sta moveX
    jmp PlayerPositioned
SlideDown
    lda YSteps,y
    clc
    adc moveY
    sta moveY
    jmp PlayerPositioned
SlideUp
    lda moveY
    sec
    sbc YSteps,y
    sta moveY
PlayerPositioned
    lda moveX
    ldx #0
    jsr Position
    lda moveX
    clc
    adc #8
    ldx #1
    jsr Position
    sta $02
    sta $2a
    sta $02
    sta $2b
    lda #$0e
    ldx mode
    cpx #1
    beq HumanColor
    ldx grace
    beq HumanColor
    lda clock
    and #8
    beq GraceWhite
    lda #$3e
    bne HumanColor
GraceWhite
    lda #$0e
HumanColor
    sta $06
    lda #$2e
    ldx mode
    cpx #1
    bne CartColor
    lda #$46
CartColor
    sta $07
    lda #0
    sta $09
    sta $0a
    sta $0d
    sta $1b
    sta $1c
    sta $1d
    sta $1e
    sta $1f
WaitVB
    lda $284
    bne WaitVB
    sta $02
    sta $01
    jsr DrawHUD
    jsr DrawStatus
    lda #0
    sta row
    sec
    sbc moveY
    tay
Band
    ; One floor line prepares each stripe; sprite pointers are indexed by
    ; an uninterrupted vertical coordinate, including all preparation lines.
    jsr PrepLine
    ldx row
    lda Walls,x
    SETMASK
    jsr StripWall
    jsr StripWall
    jsr StripWall
    jsr PrepLine
    ldx row
    lda rivalMasks,x
    SETMASK
    jsr StripHead
    jsr StripHead
    jsr StripBody
    jsr StripBody
    jsr StripCart
    jsr StripCart
    jsr StripCart
    jsr StripFeet
    jsr StripFeet
    jsr PrepLine
    ldx row
    lda StockColors,x
    sta color
    lda stock,x
    SETMASK
    jsr StripStockTop
    jsr StripStockMid
    jsr StripStockBottom
    jsr PrepLine
    lda #0
    ldx row
    cpx oldlo
    bne MoneyStripe
    lda oldhi
MoneyStripe
    SETMASK
    jsr StripMoneyTop
    jsr StripMoneyBottom
    inc row
    lda row
    cmp #8
    bne MoreBands
    jmp VisibleEnd
MoreBands
    jmp Band
; Clear playfield, but never interrupt human/cart raster rows.
PrepLine
    sta $02
    lda #0
    sta $0e
    sta $0f
    lda (humanPtr),y
    sta $1b
    lda (cartPtr),y
    sta $1c
    iny
    rts
    MAC SETMASK
    tax
    and #15
    sta left
    txa
    lsr
    lsr
    lsr
    lsr
    sta right
    ENDM
; Each strip uses its own pair of 16-entry tables. Beam write positions
; are identical, no conditional branch or table page crossing in kernel.
    MAC STRIP
{1}
    sta $02
    IF {3} = 0
    lda color
    ELSE
    lda #{3}
    ENDIF
    sta $08
    ldx left
    lda {2}1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    lda (cartPtr),y
    sta $1c
    lda {2}2,x
    sta $0f
    ldx right
    lda {2}1,x
    sta $0e
    lda {2}2,x
    sta $0f
    iny
    rts
    ENDM
    STRIP StripWall,WallPF,$8a
    STRIP StripHead,HeadPF,$3e
    STRIP StripBody,BodyPF,$3e
    STRIP StripCart,CartPF,$3e
    STRIP StripFeet,FeetPF,$3e
    STRIP StripStockTop,StockTopPF,0
    STRIP StripStockMid,StockMidPF,0
    STRIP StripStockBottom,StockBottomPF,0
    STRIP StripMoneyTop,MoneyTopPF,$ce
    STRIP StripMoneyBottom,MoneyBottomPF,$ce

VisibleEnd
    lda #2
    sta $01
    lda #36
    sta $296
    jsr Logic
WaitOS
    lda $284
    bne WaitOS
    sta $02
    jmp Frame

Position
    sec
    sta $02
PosLoop
    sbc #15
    bcs PosLoop
    eor #7
    asl
    asl
    asl
    asl
    sta $20,x
    sta $10,x
    rts
NewGame
    lda #3
    sta life
    lda #0
    sta mode
    sta grace
    sta sign
    sta scorelo
    sta scorehi
    sta scoretop
    sta moneylife
    sta blast
    sta fx
    sta fxKind
    sta $19
    sta $1a
    sta progress
    sta stepcount
    sta pPhase
    lda #255
    sta queued
    lda #$a7
    sta rng
    ldx #4
ResetActors
    lda StartPos,x
    sta pos,x
    lda #0
    sta cargo,x
    lda #255
    sta targets,x
    dex
    bpl ResetActors
    lda pos
    sta pDest
    sta contactTile
    ldx #7
    lda #255
ResetItems
    sta owners,x
    dex
    bpl ResetItems
    jsr MakeStock
    rts
Logic
    inc clock
    lda rng
    asl
    bcc RngStore
    eor #$1d
RngStore
    sta rng
    lda $282
    and #1
    bne NoReset
    jmp NewGame
NoReset
    lda mode
    beq Active
    cmp #2
    beq Restart
    lda blast
    beq Restart
    dec blast
    lda #8
    sta $15
    lda blast
    eor #31
    sta $17
    lda blast
    lsr
    sta $19
    lda #0
    sta $1a
    rts
Restart
    lda #0
    sta $19
    sta $1a
    bit $0c
    bmi Done
    jmp NewGame
Done
    rts
Active
    lda fx
    beq Quiet
    dec fx
    lsr
    sta $19
    ldx fxKind
    lda SoundControl,x
    sta $15
    lda SoundFrequency,x
    clc
    adc fx
    and #31
    sta $17
    cpx #2
    bne NoHarmony
    lda #4
    sta $16
    lda #12
    sec
    sbc fx
    sta $18
    lda fx
    lsr
    lsr
    sta $1a
    jmp AudioDone
NoHarmony
    lda #0
    sta $1a
    jmp AudioDone
Quiet
    sta $19
    sta $1a
AudioDone
    lda grace
    beq NoGrace
    dec grace
NoGrace
    lda moneylife
    beq SpawnMoney
    dec moneylife
    jmp Move
SpawnMoney
    lda progress
    cmp #12
    bcc EarlyMoney
    lda clock
    and #127
    jmp MoneyTime
EarlyMoney
    lda clock
MoneyTime
    bne Move
    lda rng
    and #7
    tax
    lda MoneySpawn,x
    cmp pos
    beq Move
    sta money
    lda #180
    sta moneylife
Move
    jsr PlayerMove
    lda grace
    bne ScheduleRival
    ldx #4
EntryCollision
    lda pos,x
    cmp contactTile
    bne EntryNext
    jmp Hit
EntryNext
    dex
    bne EntryCollision
ScheduleRival
    lda progress
    cmp #4
    bcc SlowRivals
    cmp #12
    bcs FastRivals
    lda clock
    and #1
    bne MoveCheck
    lda clock
    and #7
    cmp #6
    bne MiddleMove
    lda #1
    bne MoveCheck
MiddleMove
    lda #0
    beq MoveCheck
FastRivals
    lda clock
    and #1
    jmp MoveCheck
SlowRivals
    lda clock
    and #3
MoveCheck
    beq MoveTick
    jmp Collide
MoveTick
    inc stepcount
    jmp RivalMove
; Poll the stick every frame. Legal turns are buffered, illegal turns never
; fall through into another direction. Movement has eight actual substeps.
PlayerMove
    lda $280
    and #$f0
    cmp #$f0
    beq NoDirection
    and #$10
    beq QueueUp
    lda $280
    and #$20
    beq QueueDown
    lda $280
    and #$40
    beq QueueLeft
    lda #3
    bne StoreQueue
QueueUp
    lda #0
    beq StoreQueue
QueueDown
    lda #1
    bne StoreQueue
QueueLeft
    lda #2
StoreQueue
    ldx pPhase
    beq BufferDirection
    cmp travelDir
    bne BufferDirection
    lda #255
BufferDirection
    sta queued
NoDirection
    lda pPhase
    beq StartMove
    inc pPhase
    lda pPhase
    cmp #8
    bcc UpdateContact
    lda pDest
    sta pos
    lda #0
    sta pPhase
    jmp UpdateContact
StartMove
    lda queued
    cmp #4
    bcs UpdateContact
    sta travelDir
    tay
    lda #255
    sta queued
    ldx pos
    cpy #0
    bne CheckDown
    lda AdjU,x
    jmp MoveCandidate
CheckDown
    cpy #1
    bne CheckLeft
    lda AdjD,x
    jmp MoveCandidate
CheckLeft
    cpy #2
    bne CheckRight
    lda AdjL,x
    jmp MoveCandidate
CheckRight
    lda AdjR,x
MoveCandidate
    cmp pos
    beq UpdateContact
    sta pDest
    lda #1
    sta pPhase
UpdateContact
    lda pos
    ldx pPhase
    cpx #4
    bcc ContactSet
    lda pDest
ContactSet
    sta contactTile
    rts

RivalMove
    lda stepcount
    and #3
    clc
    adc #1
    sta who
    tax
    lda cargo,x
    cmp Caps,x
    bcc CanShop
    jmp ToCash
CanShop
    ldy targets,x
    cpy #8
    bcs SelectTarget
    lda owners,y
    cmp #255
    bne SelectTarget
    jmp Target
SelectTarget
    ldx who
    cpx #3
    bcs SpecialTarget
    ; 1: quick small buyer, nearest to self. 2: competes for player-near stock.
    cpx #2
    bne NearSelf
    ldx #0
NearSelf
    lda pos,x
    sta direction
    lda #255
    sta oldlo
    sta oldhi
    ldy #7
NearScan
    sty item
    lda owners,y
    cmp #255
    bne NearNext
    lda DistLo,y
    sta ptr
    lda DistHi,y
    sta ptr+1
    ldy direction
    lda (ptr),y
    cmp oldlo
    bcs NearNext
    sta oldlo
    lda item
    sta oldhi
NearNext
    ldy item
    dey
    bpl NearScan
    ldy oldhi
    cpy #8
    bcc Target
    jmp NoFreeStock
SpecialTarget
    cpx #3
    bne RandomTarget
    ; 3: high-value inventory first, before taking its full cart to checkout.
    ldx #0
ValueScan
    ldy ValueOrder,x
    lda owners,y
    cmp #255
    beq Target
    inx
    cpx #8
    bne ValueScan
    jmp NoFreeStock
RandomTarget
    ; 4: seeded varied route order; never monopolize checkout with empty cart.
    lda rng
    eor stepcount
    and #7
    tay
    ldx #8
FindItem
    lda owners,y
    cmp #255
    beq Target
    iny
    tya
    and #7
    tay
    dex
    bne FindItem
NoFreeStock
    ldx who
    lda cargo,x
    bne ToCash
    lda rng
    and #7
    tay
    jmp Target

ToCash
    ldy #8
Target
    ldx who
    sty targets,x
    lda RouteLo,y
    sta ptr
    lda RouteHi,y
    sta ptr+1
    ldx who
    ldy pos,x
    lda (ptr),y
    sta oldlo
    jsr RivalBlocked
    bcc CommitRival
    ; Try legal alternate neighbors, rotating direction order by rival ID.
    lda who
    and #3
    sta direction
    lda #4
    sta oldhi
TryAlternate
    ldy direction
    ldx who
    lda pos,x
    tax
    cpy #0
    bne TryDown
    lda AdjU,x
    jmp AlternateCandidate
TryDown
    cpy #1
    bne TryLeft
    lda AdjD,x
    jmp AlternateCandidate
TryLeft
    cpy #2
    bne TryRight
    lda AdjL,x
    jmp AlternateCandidate
TryRight
    lda AdjR,x
AlternateCandidate
    ldx who
    cmp pos,x
    beq NextAlternate
    sta oldlo
    jsr RivalBlocked
    bcc CommitRival
NextAlternate
    inc direction
    lda direction
    and #3
    sta direction
    dec oldhi
    bne TryAlternate
    jmp Collide
CommitRival
    ldx who
    lda oldlo
    sta pos,x
Collide
    lda grace
    bne Pickups
    ldx #4
HitLoop
    lda pos,x
    cmp contactTile
    beq Hit
    dex
    bne HitLoop
    jmp Pickups
Hit
    lda #0
    sta who
    jsr Release
    dec life
    lda #60
    sta grace
    lda #8
    sta $15
    lda #15
    sta $19
    sta fx
    lda #4
    sta fxKind
    lda #12
    sta $17
    lda life
    beq Fatal
    ldx #1
    jmp AllActors
Fatal
    lda #1
    sta mode
    lda #30
    sta blast
    lda #0
    sta clock
    jsr Record
    jmp MakeStock
Pickups
    ldx #0
    lda pPhase
    beq AllActors
    inx
AllActors
    stx who
    lda cargo,x
    cmp Caps,x
    bcs Checkout
    ldy pos,x
    lda ItemAtTile,y
    bmi Checkout
    tay
    lda owners,y
    cmp #255
    bne Checkout
    txa
    sta owners,y
    inc cargo,x
    cpx #0
    bne Checkout
    lda #6
    sta fx
    lda #1
    sta fxKind
    lda #4
    sta $15
    lda #10
    sta $17

Checkout
    lda pos,x
    cmp #59
    bne NextActor
    lda cargo,x
    beq NextActor
    cpx #0
    bne RivalPay
    lda progress
    cmp #255
    beq NoProgress
    inc progress
NoProgress
    lda #12
    sta fx
    lda #2
    sta fxKind
    lda #4
    sta $15
    lda #5
    sta $17
    ; Sum the whole receipt in BCD once; release stock in the same pass.
    lda #0
    sta delta
    sta delta+1
    sed
    ldy #7
PayLoop
    lda owners,y
    bne SkipPay
    lda #255
    sta owners,y
    clc
    lda delta
    adc Prices,y
    sta delta
    lda delta+1
    adc PriceHi,y
    sta delta+1
SkipPay
    dey
    bpl PayLoop
    cld
    lda #1
    sta direction
    jsr Apply
    ldx who
    lda #0
    sta cargo,x
    lda #255
    sta targets,x
    jmp NextActor

RivalPay
    jsr Release
NextActor
    ldx who
    inx
    cpx #5
    beq ActorsDone
    jmp AllActors
ActorsDone
    lda pPhase
    bne MakeStockJump
    lda grace
    cmp #60
    beq MakeStock
    lda moneylife
    beq MakeStock
    lda money
    cmp pos
    bne MakeStock
    lda #0
    sta moneylife
    sta delta
    sta direction
    lda #8
    sta fx
    lda #3
    sta fxKind
    lda #7
    sta $15
    lda #18
    sta $17
    lda #1
    sta delta+1
    jsr Apply
    jmp MakeStock
MakeStockJump
    jmp MakeStock
RivalBlocked
    ldx #4
BlockedLoop
    cpx who
    beq BlockedNext
    lda pos,x
    cmp oldlo
    beq BlockedYes
BlockedNext
    dex
    bne BlockedLoop
    clc
    rts
BlockedYes
    sec
    rts

MakeStock
    lda #0
    ldx #7
ZeroStock
    sta stock,x
    dex
    bpl ZeroStock
    lda #8
    sta stock+7
    ldy #7
StockLoop
    lda owners,y
    cmp #255
    bne StockNext
    ldx SpawnRow,y
    lda SpawnBit,y
    ora stock,x
    sta stock,x
StockNext
    dey
    bpl StockLoop
    rts
Release
    ldx who
    lda #0
    sta cargo,x
    lda #255
    sta targets,x
    ldy #7
ReleaseLoop
    lda owners,y
    cmp who
    bne ReleaseNext
    lda #255
    sta owners,y
ReleaseNext
    dey
    bpl ReleaseLoop
    rts
; signed six-digit BCD magnitude, clamp at 999999.
Apply
    lda scorelo
    sta oldlo
    lda scorehi
    sta oldhi
    lda scoretop
    sta oldtop
    lda sign
    cmp direction
    bne Opposite
    sed
    clc
    lda scorelo
    adc delta
    sta scorelo
    lda scorehi
    adc delta+1
    sta scorehi
    lda scoretop
    adc #0
    sta scoretop
    bcc Applied
    lda #$99
    sta scorelo
    sta scorehi
    sta scoretop
    bne Applied
Opposite
    sed
    sec
    lda scorelo
    sbc delta
    sta scorelo
    lda scorehi
    sbc delta+1
    sta scorehi
    lda scoretop
    sbc #0
    sta scoretop
    bcs Applied
    sec
    lda delta
    sbc oldlo
    sta scorelo
    lda delta+1
    sbc oldhi
    sta scorehi
    lda #0
    sbc oldtop
    sta scoretop
    lda direction
    sta sign
Applied
    cld
    lda scorelo
    ora scorehi
    ora scoretop
    bne ApplyDone
    sta sign
ApplyDone
    rts
Record
    lda bestvalid
    beq SaveBest
    lda sign
    cmp bestsign
    bcc KeepBest
    bne SaveBest
    lda scoretop
    cmp besttop
    bne CompareBest
    lda scorehi
    cmp besthi
    bne CompareBest
    lda scorelo
    cmp bestlo
CompareBest
    beq KeepBest
    ldx sign
    beq PositiveBest
    bcs SaveBest
    rts
PositiveBest
    bcs KeepBest
SaveBest
    lda #1
    sta bestvalid
    lda scorelo
    sta bestlo
    lda scorehi
    sta besthi
    lda scoretop
    sta besttop
    lda sign
    sta bestsign
KeepBest
    rts
MakeHUD
    lda mode
    cmp #2
    bne NotTitle
    lda clock
    and #64
    bne TitlePrompt
    ldx #7
TitleCopy
    lda TitleText,x
    sta chars,x
    dex
    bpl TitleCopy
    jmp HUDStart
TitlePrompt
    ldx #7
PromptCopy
    lda PromptText,x
    sta chars,x
    dex
    bpl PromptCopy
    jmp HUDStart
NotTitle
    lda scorelo
    sta oldlo
    lda scorehi
    sta oldhi
    lda scoretop
    sta oldtop
    ldx sign
    lda mode
    beq ScoreHUD
    lda blast
    bne ScoreHUD
    lda clock
    and #192
    cmp #0
    bne NotBanner
    ldx #7
BannerCopy
    lda Banner,x
    sta chars,x
    dex
    bpl BannerCopy
    jmp HUDStart
NotBanner
    cmp #192
    bne NotBestBanner
    ldx #7
BestCopy
    lda BestText,x
    sta chars,x
    dex
    bpl BestCopy
    jmp HUDStart
NotBestBanner
    and #128
    beq ScoreHUD
    lda bestlo
    sta oldlo
    lda besthi
    sta oldhi
    lda besttop
    sta oldtop
    ldx bestsign
ScoreHUD
    lda #10
    cpx #0
    beq Plus
    lda #11
Plus
    sta chars
    lda oldtop
    lsr
    lsr
    lsr
    lsr
    sta chars+1
    lda oldtop
    and #15
    sta chars+2
    lda oldhi
    lsr
    lsr
    lsr
    lsr
    sta chars+3
    lda oldhi
    and #15
    sta chars+4
    lda oldlo
    lsr
    lsr
    lsr
    lsr
    sta chars+5
    lda oldlo
    and #15
    sta chars+6
    lda #12
    sta chars+7

HUDStart
    lda #0
    sta idx
HudRow
    ldx idx
    lda FontLo,x
    sta ptr
    lda FontHi,x
    sta ptr+1
    ldx #0
HudPair
    ldy chars,x
    lda (ptr),y
    asl
    asl
    asl
    asl
    sta left
    inx
    ldy chars,x
    lda (ptr),y
    ora left
    ldy idx
    pha
    tya
    and #1
    beq PlainHUD
    pla
    tay
    lda Reverse,y
    ldy idx
    bne StoreHUD
PlainHUD
    pla
StoreHUD
    sta hud,y
    inc idx
    inx
    cpx #8
    bne HudPair
    lda idx
    cmp #20
    bne HudRow
    rts
DrawHUD
    lda #$0e
    ldx mode
    beq HUDColor
    lda #$46
HUDColor
    sta $08
    lda #0
    sta $09
    sta $0d
    ldx #0
    jsr HudRaster
    jsr HudRaster
    ldx #4
    jsr HudRaster
    jsr HudRaster
    ldx #8
    jsr HudRaster
    jsr HudRaster
    ldx #12
    jsr HudRaster
    jsr HudRaster
    ldx #16
    jsr HudRaster
    jsr HudRaster
    lda #0
    sta $0e
    sta $0f
    rts
DrawStatus
    lda life
    asl
    asl
    clc
    adc life
    tax
    lda cargo
    asl
    asl
    clc
    adc cargo
    tay
    lda #5
    sta idx
StatusLoop
    sta $02
    lda #$46
    sta $08
    lda LifePF1,x
    sta $0e
    lda LifePF2,x
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    lda CargoPF1,y
    sta $0e
    lda #$2e
    sta $08
    lda CargoPF2,y
    sta $0f
    inx
    iny
    dec idx
    bne StatusLoop
    rts
HudRaster
    sta $02
    lda hud,x
    sta $0e
    lda hud+1,x
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    lda hud+2,x
    sta $0e
    lda hud+3,x
    sta $0f
    rts
'''
# Split the actual engine over two standard F6 banks. Identical reset and
# return gates at matching addresses are mandatory across all four banks.
header,code=A.split('    seg CODE\n    org $0000\n    rorg $f000\n',1)
boot,rest=code.split('\nFrame\n',1)
render,rest=rest.split('\nNewGame\n',1)
logic,hud=rest.split('\nMakeHUD\n',1)
boot=boot+'\n    jmp $ffd6'
render=render.replace('    jsr Logic','    jsr $ffc0')
A=header+'    seg LogicBank\n    org $0000\n    rorg $f000\n'+boot+'\nLogicEntry\n    jsr Logic\n    jmp $ffd2\nNewGame\n'+logic+'\n'
# Game logic tables.
for name,i in zip(['AdjU','AdjD','AdjL','AdjR'],range(4)):A+=table(name,[neighbors(p)[i] if p in walk else p for p in range(64)])
for i,t in enumerate(spawn+[checkout]):A+=table('Route'+str(i),route(t))
for part in ['Lo','Hi']:A+='Route'+part+'\n    .byte '+','.join(('<' if part=='Lo' else '>')+'Route'+str(i) for i in range(9))+'\n'
for i,t in enumerate(spawn):
    d=distances(t); A+=table('Dist'+str(i),[d.get(j,255) for j in range(64)])
for part in ['Lo','Hi']:A+='Dist'+part+'\n    .byte '+','.join(('<' if part=='Lo' else '>')+'Dist'+str(i) for i in range(8))+'\n'
A+=table('ValueOrder',[5,4,7,6,3,2,1,0])
A+=table('SoundControl',[0,4,4,7,8])
A+=table('SoundFrequency',[0,7,4,18,12])
for name,values in [('MoneySpawn',[1,6,16,23,33,38,48,54]),('LogicBits',[1<<i for i in range(8)]),('Spawn',spawn),('StartPos',[57,0,7,32,39]),('Caps',[4,1,2,3,4]),('Prices',[0x40,0x80,0,0x50,0,0x40,0x60,0x80]),('PriceHi',[0,0,1,1,2,2,1,1])]:A+=table(name,values)
A+=table('ItemAtTile',[spawn.index(i) if i in spawn else 255 for i in range(64)])
A+=table('SpawnRow',[i//8 for i in spawn])
A+=table('SpawnBit',[1<<(i%8) for i in spawn])
A=A.replace('lda Bits,y','lda LogicBits,y')
A+='LogicEnd = *\n    IF LogicEnd > $ffb0\n    ERR\n    ENDIF\n'
# All gates are at the same physical offsets in all four banks.
def gate(bank):
    p=bank*4096
    return f"""    org ${p+0xfb0:04x}
    rorg $ffb0
    bit $fff6
    jmp Start
    org ${p+0xfc0:04x}
    rorg $ffc0
    bit $fff6
    jmp LogicEntry
    org ${p+0xfc6:04x}
    rorg $ffc6
    bit $fff7
    jmp HUDEntry
    org ${p+0xfd2:04x}
    rorg $ffd2
    bit $fff8
    rts
    org ${p+0xfd6:04x}
    rorg $ffd6
    bit $fff8
    jmp Frame
    org ${p+0xffc:04x}
    rorg $fffc
    .word $ffb0,$ffb0
"""
hudbuild,huddraw=hud.split('\nDrawHUD\n',1)
render=render.replace('jsr MakeHUD','jsr $ffc6')
A+=gate(0)
A+='    seg HudBank\n    org $1000\n    rorg $f000\nHUDEntry\n    jsr MakeHUD\n    jmp $ffd2\nMakeHUD\n'+hudbuild+'\n' 
# HUD row pointers are indexed by byte offset 0,4,...,16.
font=['75557','22222','71747','71717','55711','74717','74757','71111','75757','75717','02720','00700','76737']
letters={'S':'74717','H':'55755','O':'75557','P':'75744','N':'57755','D':'65556','R':'75655','F':'74744','I':'72227','E':'74747','G':'74557','A':'25755','M':'57755','V':'55552','U':'55557','T':'72222','!':'22202',' ':'00000','B':'65656','L':'44447','Y':'55522'}
letter_index={k:i+len(font) for i,k in enumerate(letters)}
font+=list(letters.values())
for row in range(5): A+=table('Font'+str(row),[int(g[row])*2 for g in font])
A+='FontLo\n    .byte '+','.join('<Font'+str(i//4) for i in range(20))+'\nFontHi\n    .byte '+','.join('>Font'+str(i//4) for i in range(20))+'\n'
for name,label in [('TitleText','SHOPDROP'),('PromptText','FIREPLAY'),('Banner','GAMEOVER'),('BestText','BEST    ')]:
    A+=table(name,[letter_index[c] for c in label])
A+=table('BurstOffset',[i*5 for i in range(8)])
A+=table('BurstFrames',[0,0,0,0,0,0,0x81,0,0x24,0,0x81,0x24,0x42,0x18,0x81,0x81,0x42,0x24,0x42,0x81,0x24,0x5a,0xff,0x5a,0x24,0x18,0x7e,0xff,0x7e,0x18,0x18,0x3c,0x7e,0x3c,0x18,0,0x42,0x7e,0x3c,0x24])
A+=table('Reverse',[int(f'{i:08b}'[::-1],2) for i in range(256)])
A+='HUDEnd = *\n    IF HUDEnd > $ffb0\n    ERR\n    ENDIF\n'
A+=gate(1)
A+='    seg VideoBank\n    org $2000\n    rorg $f000\nFrame\n'+render+'\nDrawHUD\n'+huddraw+'\n'
# Regular left/right halves each span four 16-clock tiles. PF2 bit order is reversed.
for prefix,patterns in [('WallPF',[15]*4),('HeadPF',[8]*4),('BodyPF',[12]*4),('CartPF',[11]*4),('FeetPF',[10]*4),('StockTopPF',[6,2,2,7]),('StockMidPF',[6,6,7,5]),('StockBottomPF',[6,6,6,7]),('MoneyTopPF',[15]*4),('MoneyBottomPF',[9]*4)]:
    def half(mask,base,reverse):
        n=sum((patterns[base+i] << (4*(1-i))) if mask&(1<<(base+i)) else 0 for i in range(2))
        return int(f'{n:08b}'[::-1],2) if reverse else n
    A+='    align 16\n'+table(prefix+'1',[half(i,0,False) for i in range(16)])
    A+='    align 16\n'+table(prefix+'2',[half(i,2,True) for i in range(16)])
# Status pixel patterns. 3 hearts after L; four cargo boxes, filled if occupied.
heart=[0,5,7,2,0];box=[0,7,5,7,0];filled=[0,7,7,7,0];L=[4,4,4,4,7]
for name,rows,kind in [('LifePF1',4,'life'),('LifePF2',4,'life'),('CargoPF1',5,'cargo'),('CargoPF2',5,'cargo')]:
    out=[]
    for count in range(rows):
        for r in range(5):
            v=([L[r]]+[heart[r] if i<count else 0 for i in range(3)]) if kind=='life' else [filled[r] if i<count else box[r] for i in range(4)]
            j=0 if name.endswith('1') else 2
            n=(v[j]<<4)|v[j+1]
            out.append(n if j==0 else int(f'{n:08b}'[::-1],2))
    A+='    align 32\n'+table(name,out)
A+=table('StockColors',[0x2e,0x2e,0xae,0x2e,0x4e,0x2e,0x8e,0x0e])
A+=table('Walls',[sum(1<<x for x,c in enumerate(r) if c=='#') for r in MAP])
for name,values in [('XPos',[16,32,48,64,96,112,128,144]),('YPos',[i*21+7 for i in range(8)]),('XSteps',[i*2 for i in range(8)]),('YSteps',[round(i*21/8) for i in range(8)]),('Bits',[1<<i for i in range(8)])]:A+=table(name,values)
# Page-aligned sprite rows followed by zeros: a wrapped Y coordinate has
# no accidental pixels anywhere outside the 10-line silhouette.
for name,shape in [('HumanWalkA',[0x18,0x18,0x3c,0x3c,0x1e,0x18,0x18,0x24,0x22,0x42]),('HumanWalkB',[0x18,0x18,0x3c,0x3c,0x1e,0x18,0x18,0x24,0x24,0x18]),('CartEmpty',[0,0,0x40,0x7e,0x42,0x42,0x3c,0x18,0x24,0x24]),('CartFull',[0,0,0x58,0x7e,0x7e,0x42,0x3c,0x18,0x24,0x24]),('CartBurstA',[0x81,0x24,0x5a,0xff,0x7e,0x3c,0x5a,0x81,0x24,0]),('CartBurstB',[0x81,0,0x42,0x18,0x24,0x81,0,0x42,0,0x24]),('CartGone',[0])]:
    A+='    align 256\n'+table(name,shape+[0]*(256-len(shape)))
A+='VideoEnd = *\n    IF VideoEnd > $ffb0\n    ERR\n    ENDIF\n'
A+=gate(2)+gate(3)
Path('maze.asm').write_text(A)
