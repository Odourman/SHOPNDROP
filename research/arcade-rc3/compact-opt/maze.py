#!/usr/bin/env python3
"""Generate an experimental grid-based NTSC F6 ROM, not a production release."""
from collections import deque
from pathlib import Path
import os
PROFILE=os.environ.get("BALANCE","B")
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
rivalDestBase ds 4
rivalPhaseBase ds 4
rivalDest = rivalDestBase-1
rivalPhase = rivalPhaseBase-1
rivalFine = ptr
; chars: low 3 bits selected rival ID, bits 6/7 free-stock flags.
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
    lda mode
    cmp #2
    beq TitleVBlank
    cmp #1
    bne ArenaVBlank
    lda blast
    bne BlastVBlank
    lda #41
    bne SetVBlank
BlastVBlank
    lda #41
    bne SetVBlank
ArenaVBlank
    lda #43
    bne SetVBlank
TitleVBlank
    lda #43
SetVBlank
    sta $296
    lda #0
    sta $1b
    sta $1c
    sta $09
    sta $0d
    jsr MakeHUD
    lda mode
    cmp #2
    bne CheckResultScreen
    jmp SetupHUDColor
CheckResultScreen
    cmp #1
    bne PrepareArena
    lda blast
    bne PrepareArena
    jmp SetupHUDColor
PrepareArena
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
    lda SlotRowBase,x
    sta chars,x
    lda #0
    dex
    bpl ClearRivalMasks
    ; Stock flags only for even rows 0,2,4,6; row7 checkout is static.
    ldx #6
PrepStockFlags
    lda owners,x
    cmp #255
    bne NoStockFirst
    lda chars,x
    ora #8
    sta chars,x
NoStockFirst
    lda owners+1,x
    cmp #255
    bne NoStockSecond
    lda chars,x
    ora #16
    sta chars,x
NoStockSecond
    dex
    dex
    bpl PrepStockFlags
    lda #2
    sta rivalFine
    ldx #4
PrepRivals
    ; nearest contact tile is the mandatory PF fallback position.
    lda rivalPhase,x
    and #7
    cmp #4
    bcc PrepRivalOrigin
    lda rivalDest,x
    bne PrepRivalContact
    beq PrepRivalContact
PrepRivalOrigin
    lda pos,x
PrepRivalContact
    sta oldtop
    and #7
    tay
    lda Bits,y
    sta item
    lda oldtop
    lsr
    lsr
    lsr
    tay
    lda rivalMasks,y
    ora item
    sta rivalMasks,y
    lda chars,y
    and #$f8
    sta mask
    txa
    ora mask
    sta chars,y
    ; hardware detail X is interpolated at 2-clock resolution.
    lda pos,x
    and #7
    tay
    lda XPos,y
    sta mask
    lda rivalPhase,x
    beq FineXDone
    lda rivalDest,x
    sec
    sbc pos,x
    cmp #1
    beq FineRight
    cmp #$ff
    bne FineXDone
    lda XPos,y
    ldy rivalPhase,x
    sta mask
    lda XSteps,y
    sta item
    lda pos,x
    and #7
    cmp #4
    bne FineLeftNormal
    asl item
FineLeftNormal
    lda mask
    sec
    sbc item
    sta mask
    jmp FineXDone
FineRight
    ldy rivalPhase,x
    lda XSteps,y
    sta item
    lda pos,x
    and #7
    cmp #3
    bne FineRightNormal
    asl item
FineRightNormal
    lda mask
    clc
    adc item
    sta mask
FineXDone
    lda mask
    sta humanPtr-1,x
    lsr
    tay
    lda FinePosition,y
    sta rivalFine,x
    dex
    beq PrepRivalsDone
    jmp PrepRivals
PrepRivalsDone
    ; Exact-position pairs can share a NUSIZ copy only when the two art phases agree.
    ; hud[0..3] are numeric glyph pairs. hud[4..19] is now a phase-local arena display list.
    ldy #7
PrepareJoint
    lda rivalMasks,y
    and #15
    ora WallVariantL,y
    tax
    lda JointIndex,x
    sta hud+4,y
    lda rivalMasks,y
    lsr
    lsr
    lsr
    lsr
    ora WallVariantR,y
    tax
    lda JointIndex,x
    sta hud+12,y
    lda #0
    sta rivalMasks,y
    dey
    bpl PrepareJoint
    ldx #4
PairLoop
    lda rivalPhase,x
    and #7
    cmp #4
    bcc PairOrigin
    lda rivalDest,x
    jmp PairRow
PairOrigin
    lda pos,x
PairRow
    lsr
    lsr
    lsr
    tay
    sty row
    lda chars,y
    and #7
    sta who
    txa
    cmp who
    beq PairNext
    lda rivalMasks,y
    bne PairNext
    ldy who
    lda rivalPhase,x
    cmp rivalPhase,y
    bne PairNext
    lda #0
    sta spriteY
    lda humanPtr-1,x
    sec
    sbc humanPtr-1,y
    bcs PairDelta
    inc spriteY
    eor #$ff
    clc
    adc #1
PairDelta
    cmp #16
    beq PairClose
    cmp #32
    beq PairMedium
    cmp #64
    bne PairNext
    lda #4
    bne PairAccept
PairMedium
    lda #2
    bne PairAccept
PairClose
    lda #1
PairAccept
    ldy row
    sta rivalMasks,y
    lda spriteY
    beq PairMode
    ldy row
    lda chars,y
    and #$f8
    sta color
    txa
    ora color
    sta chars,y
PairMode
PairNext
    dex
    beq PairDone
    jmp PairLoop
PairDone
    ; One double-width P0 contains independent human and cart nibbles.
    ; P1 is available for vertically multiplexed rival detail.
    lda #0
    sta humanPtr
    lda mode
    cmp #1
    bne ActivePlayerArt
    ldx blast
    lda #>PlayerBurstA
    cpx #15
    bcs SetPlayerArt
    lda #>PlayerBurstB
    bne SetPlayerArt
ActivePlayerArt
    lda pPhase
    and #4
    beq HumanA
    lda #>PlayerWalkB
    bne SetPlayerArt
HumanA
    lda #>PlayerWalkA
SetPlayerArt
    sta humanPtr+1
    lda #5
    sta $04
    lda #0
    sta $05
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
    sta $02
    sta $2a
    sta $02
    sta $2b
    lda #0
    sta $20
    sta $21
    lda #$0e
    ldx mode
    cpx #1
    beq HumanColor
    ldx grace
    beq HumanColor
    lda clock
    and #8
    beq GraceWhite
    lda #$2e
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
    lda #4
    ldx mode
    cpx #1
    bne PriorityReady
    lda #0
PriorityReady
    sta reserve
SetupHUDColor
    lda #$0e
    ldx mode
    beq HUDColorReady
    lda #$46
HUDColorReady
    sta $08
WaitVB
    lda $284
    bne WaitVB
    sta $02
    sta $01
    lda mode
    cmp #2
    bne NotTitleScreen
    jmp $ffdc
NotTitleScreen
    cmp #1
    bne ArenaScreen
    lda blast
    bne ArenaScreen
    jsr $ffe8
    jmp $ffdc
ArenaScreen
    jsr $ffe8
    lda #0
    sta row
    sec
    sbc moveY
    tay
Band
    ; First prep line: choose a hardware P1 detail sprite in this row.
    ; Other actors retain independent PF silhouettes; no temporal flicker.
    jsr PrepLine
    ldx row
    lda rivalMasks,x
    sta $05
    lda chars,x
    and #7
    tax
    lda DetailColor,x
    sta $07
    lda rivalFine,x
    sta $21
    and #15
    tax
    jsr PositionRival
    ; The second reposition line has enough time to prepare the wall cap.
    ldx row
    lda WallLeft,x
    sta left
    lda WallRight,x
    sta right
    jsr StripWall
    jsr PrepareRivalArt
    jsr WallDetailLine
    jsr PrepArtLine
    ldx row
    lda StockColors,x
    sta color
    lda hud+4,x
    sta left
    lda hud+12,x
    sta right
    jsr StripHeadMarker
    jsr StripHead
    jsr StripBody
    jsr StripTorso
    jsr StripCart
    jsr StripCart
    jsr StripFeet
    jsr PrepStock
    ldx row
    lda chars,x
    lsr
    lsr
    lsr
    tax
    lda StockLeft,x
    sta left
    lda StockRight,x
    sta right
    jsr StripStockTop
    jsr StripStockMid
    jsr StripStockBottom
    jsr PrepArtLine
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
PrepareRivalArt
    sta $02
    lda (humanPtr),y
    sta $1b
    iny
    sty showplayer
    ldx row
    lda chars,x
    and #7
    tax
    beq NoRivalArt
    lda rivalPhase,x
    tax
    lda ArtOffset,x
    bne SetArtPointer
NoRivalArt
    lda #140
SetArtPointer
    sec
    sbc showplayer
    sta cartPtr
    lda #>RivalArtHigh
    sbc #0
    sta cartPtr+1
    rts
PrepArtLine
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
PrepStock
    sta $02
    lda #0
    sta $0a
    sta $0e
    sta $0f
    lda (humanPtr),y
    sta $1b
    lda (cartPtr),y
    sta $1c
    iny
    rts
PrepLine
    sta $02
    lda #0
PrepCommon
    sta $0e
    sta $0f
    lda (humanPtr),y
    sta $1b
    lda #0
    sta $1c
    iny
    rts
; Position P1 at selected tile. Delay table is independently calibrated.
; Two fixed lines, including late X positions. P0 is updated on both.
PositionRival
    sta $02
    lda (humanPtr),y
    sta $1b
DetailDelayLoop
    dex
    bne DetailDelayLoop
    sta $11
    sta $02
    sta $2a
    iny
    lda (humanPtr),y
    sta $1b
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
    sta $08
    ELSE
    IF {3} = $ff
    lda reserve
    sta $0a
    lda #$3e
    sta $08
    ELSE
    IF {3} = $fe
    lda #0
    sta $0a
    ELSE
    lda #{3}
    sta $08
    ENDIF
    ENDIF
    ENDIF
    ldx left
    lda {2}1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    IF {3} != $ff
    IF {4} = 0
    lda #0
    nop
    ELSE
    lda (cartPtr),y
    ENDIF
    sta $1c
    ENDIF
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
    STRIP StripWall,WallPF,$8a,0
    STRIP WallDetailLine,WallPF,$8a,1
    STRIP StripHeadMarker,HeadPF,$ff,0
    STRIP StripHead,HeadPF,$fe,$60
    STRIP StripBody,BodyPF,$8a,$60
    STRIP StripTorso,TorsoPF,$3e,$60
    STRIP StripCart,CartPF,$3e,$7f
    STRIP StripFeet,FeetPF,$3e,$96
    STRIP StripStockTop,StockTopPF,0,1
    STRIP StripStockMid,StockMidPF,0,1
    STRIP StripStockBottom,StockBottomPF,0,1
    STRIP StripMoneyTop,MoneyTopPF,$ce,1
    STRIP StripMoneyBottom,MoneyBottomPF,$ce,1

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
    cpx #0
    beq ResetActorNext
    lda pos,x
    sta rivalDest,x
    lda #0
    sta rivalPhase,x
ResetActorNext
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
    jsr AdvanceRivals
    jsr PlayerMove
    lda grace
    bne ScheduleRival
    ldx #4
EntryCollision
    jsr RivalContact
    cmp contactTile
    bne EntryNext
    jmp Hit
EntryNext
    dex
    bne EntryCollision
ScheduleRival
    lda clock
    and #31
    sta item
    lda progress
    cmp #4
    bcc SpeedEarly
    cmp #12
    bcc SpeedMid
    lda #64
    bne SpeedIndex
SpeedMid
    lda #32
    bne SpeedIndex
SpeedEarly
    lda #0
SpeedIndex
    ora item
    tax
    lda RivalSchedule,x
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
    beq SameTravel
    eor #1
    cmp travelDir
    bne OtherTurn
    ; reversal swaps origin/destination and complements the progress.
    lda pos
    ldx pDest
    stx pos
    sta pDest
    lda #8
    sec
    sbc pPhase
    sta pPhase
    lda travelDir
    eor #1
    sta travelDir
    jmp SameTravel
OtherTurn
    eor #1
    jmp BufferDirection
SameTravel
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
    ldx pPhase
    beq NearOrigin
    lda pos
    eor pDest
    and #$f8
    bne NearOrigin
    lda pos
    and #3
    cmp #3
    bne CheckGapReverse
    lda pDest
    and #7
    cmp #4
    beq GapContact
CheckGapReverse
    lda pos
    and #7
    cmp #4
    bne NearOrigin
    lda pDest
    and #7
    cmp #3
    bne NearOrigin
GapContact
    cpx #3
    bcc NearOrigin
    cpx #6
    bcs NearOrigin
    lda #255
    sta contactTile
    rts
NearOrigin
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
    lda rivalPhase,x
    beq RivalIdle
    jmp Collide
RivalIdle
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
    ; An occasional exploratory legal turn breaks cycles even when the
    ; preferred edge is unoccupied. Never explore while already at target.
    cmp pos,x
    beq CommitRival
    lda rng
    and #7
    beq ExploreRival
    jsr RivalBlocked
    bcc CommitRival
ExploreRival
    ; Break repeated reservation cycles: vary the first legal alternate
    ; with the long-period RNG, clock and actor identity, not a fixed order.
    lda rng
    eor clock
    eor who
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
    cmp pos,x
    beq Collide
    sta rivalDest,x
    sec
    sbc pos,x
    cmp #8
    beq BeginDown
    cmp #$f8
    beq BeginUp
    lda #1
    bne BeginRival
BeginDown
    lda #9
    bne BeginRival
BeginUp
    lda #17
BeginRival
    sta rivalPhase,x
Collide
    lda grace
    bne Pickups
    ldx #4
HitLoop
    jsr RivalContact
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
    cpx #0
    beq ActorAtCenter
    lda rivalPhase,x
    beq ActorAtCenter
    jmp NextActor
ActorAtCenter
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
    lda rivalPhase,x
    beq BlockedNext
    lda rivalDest,x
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
    rts
AdvanceRivals
    ldx #4
AdvanceOne
    lda rivalPhase,x
    beq AdvanceNext
    inc rivalPhase,x
    lda rivalPhase,x
    and #7
    bne AdvanceNext
    lda rivalDest,x
    sta pos,x
    lda #0
    sta rivalPhase,x
AdvanceNext
    dex
    bne AdvanceOne
    rts
RivalContact
    lda rivalPhase,x
    and #7
    cmp #4
    bcc RivalOrigin
    lda rivalDest,x
    rts
RivalOrigin
    lda pos,x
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
    rts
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
    cmp #128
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
    lda chars
    cmp #13
    bcs LabelHUD
    ; pack four character pairs and expand via page-aligned ROM tables.
    ldx #0
PackHud
    lda chars,x
    asl
    asl
    asl
    asl
    ora chars+1,x
    sta chars,x
    inx
    inx
    cpx #8
    bne PackHud
    jmp FastHUD
LabelHUD
    lda #1
    sta playerrow
    ldx #19
    lda clock
    and #128
    beq FinalLabel
BestLabelLoop
    lda BestMask,x
    sta hud,x
    dex
    bpl BestLabelLoop
    rts
FinalLabel
    lda FinalMask,x
    sta hud,x
    dex
    bpl FinalLabel
    rts

DrawHUD
    ; GRP0/1 and the HUD palette were prepared in VBLANK.
    lda playerrow
    beq NumericHUD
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
    jmp HUDRowsDone
NumericHUD
    jsr HudNumeric0
    jsr HudNumeric0
    jsr HudNumeric1
    jsr HudNumeric1
    jsr HudNumeric2
    jsr HudNumeric2
    jsr HudNumeric3
    jsr HudNumeric3
    jsr HudNumeric4
    jsr HudNumeric4
HUDRowsDone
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
schedules={"A":([4,12,20,28],[4,9,14,20,25,30],[2,4,10,14,18,22,26,30]),"B":([4,9,14,20,25,30],[0,4,8,12,16,20,24,28],[0,2,4,8,10,12,16,18,20,24,26,28]),"C":([4,15,26],[4,12,20,28],[2,4,10,15,21,26])}
A+=table('RivalSchedule',[0 if i in ticks else 1 for ticks in schedules[PROFILE] for i in range(32)])
A+=table('ValueOrder' ,[5,4,7,6,3,2,1,0])
A+=table('SoundControl',[0,4,4,7,8])
A+=table('SoundFrequency',[0,7,4,18,12])
for name,values in [('MoneySpawn',[1,6,16,23,33,38,48,54]),('LogicBits',[1<<i for i in range(8)]),('Spawn',spawn),('StartPos',[57,0,7,32,39]),('Caps',[4,1,2,3,4]),('Prices',[0x40,0x80,0,0x50,0,0x40,0x60,0x80]),('PriceHi',[0,0,1,1,2,2,1,1])]:A+=table(name,values)
A+=table('ItemAtTile',[spawn.index(i) if i in spawn else 255 for i in range(64)])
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
    org ${p+0xfdc:04x}
    rorg $ffdc
    bit $fff9
    jmp Presentation
    org ${p+0xfe2:04x}
    rorg $ffe2
    bit $fff8
    jmp VisibleEnd
    org ${p+0xfe8:04x}
    rorg $ffe8
    bit $fff7
    jmp HUDDrawEntry
    org ${p+0xffc:04x}
    rorg $fffc
    .word $ffb0,$ffb0
"""
hudbuild,huddraw=hud.split('\nDrawHUD\n',1)
render=render.replace('jsr MakeHUD','jsr $ffc6')
A+=gate(0)
A+='    seg HudBank\n    org $1000\n    rorg $f000\nHUDEntry\n    jsr MakeHUD\n    jmp $ffd2\nMakeHUD\n'+hudbuild+'\n'
A+='FastHUD\n    lda #0\n    sta playerrow\n'+''.join(f'    lda chars+{2*j}\n    sta hud+{j}\n' for j in range(4))+'    rts\n' 
# HUD row pointers are indexed by byte offset 0,4,...,16.
font=['75557','22222','71747','71717','55711','74717','74757','71111','75757','75717','02720','00700','76737']
letters={'S':'74717','H':'55755','O':'75557','P':'75744','N':'57755','D':'65556','R':'75655','F':'74744','I':'72227','E':'74747','G':'74557','A':'25755','M':'57755','V':'55552','U':'55557','T':'72222','!':'22202',' ':'00000','B':'65656','L':'44447','Y':'55522'}
letter_index={k:i+len(font) for i,k in enumerate(letters)}
font+=list(letters.values())
for name,label in [('TitleText','SHOPDROP'),('PromptText','FIREPLAY'),('Banner','FINAL   '),('BestText','BEST    ')]:
    A+=table(name,[letter_index[c] for c in label])
for name,label in [('FinalMask','FINAL   '),('BestMask','BEST    ')]:
    out=[]
    for r in range(5):
        for j in range(4):
            v=(int(font[letter_index[label[2*j]]][r])*2<<4)|(int(font[letter_index[label[2*j+1]]][r])*2)
            out.append(int(f'{v:08b}'[::-1],2) if j%2 else v)
    A+=table(name,out)
A+='HUDDrawEntry\n    jsr DrawHUD\n    lda mode\n    cmp #1\n    bne DrawNormalStatus\n    lda blast\n    beq HUDDrawDone\nDrawNormalStatus\n    jsr DrawStatus\nHUDDrawDone\n    jmp $ffd2\nDrawHUD\n'+huddraw+'\n'
# Compact numeric HUD: 10/20 then 44/54 cycles, page-aligned glyph LUTs.
for rr in range(5):
    A+=f'HudNumeric{rr}\n    sta $02\n    ldx hud\n    lda Pair{rr}L,x\n    sta $0e\n    ldx hud+1\n    lda Pair{rr}R,x\n    sta $0f\n'+('    nop\n'*7)+f'    ldx hud+2\n    lda Pair{rr}L,x\n    sta $0e\n    ldx hud+3\n    lda Pair{rr}R,x\n    sta $0f\n    rts\n'
for r in range(5):
    p=[(int(font[(i>>4)%13][r])*2<<4)|(int(font[(i&15)%13][r])*2) for i in range(256)]
    A+='    align 256\n'+table(f'Pair{r}L',p)
    A+='    align 256\n'+table(f'Pair{r}R',[int(f'{i:08b}'[::-1],2) for i in p])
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
A+='HUDEnd = *\n    IF HUDEnd > $ffb0\n    ERR\n    ENDIF\n'
A+=gate(1)
A+='    seg VideoBank\n    org $2000\n    rorg $f000\nFrame\n'+render+'\n'
# Regular left/right halves each span four 16-clock tiles. PF2 bit order is reversed.
for prefix,patterns in [('WallPF',[15]*4),('MoneyTopPF',[7]*4),('MoneyBottomPF',[14]*4)]:
    def half(mask,base,reverse):
        n=sum((patterns[base+i] << (4*(1-i))) if mask&(1<<(base+i)) else 0 for i in range(2))
        return int(f'{n:08b}'[::-1],2) if reverse else n
    A+='    align 16\n'+table(prefix+'1',[half(i,0,False) for i in range(16)])
    A+='    align 16\n'+table(prefix+'2',[half(i,2,True) for i in range(16)])
# Eight individually authored item silhouettes (three PF rows each), plus register.
item_art=[(2,6,6),(7,5,7),(2,7,6),(5,7,2),(6,15,7),(6,6,15),(3,7,7),(5,7,5)]
for ri,prefix in enumerate(['StockTopPF','StockMidPF','StockBottomPF']):
    for reg in range(2):
        vals=[]
        for side in range(2):
            for r in range(8):
                for present in range(2):
                    bits=0
                    if r==7 and side==0:
                        col=3;pat=(15,9,15)[ri]
                    elif r%2==0 and present:
                        j=r+side;col=spawn[j]%4;pat=item_art[j][ri]
                    else:col=0;pat=0
                    if col//2==reg:bits=pat << (4*(1-col%2))
                    vals.append(int(f'{bits:08b}'[::-1],2) if reg else bits)
        A+='    align 32\n'+table(prefix+str(reg+1),vals)
# Encode only legal combinations (rivals and shelves never share a tile).
walls=[sum(1<<i for i,c in enumerate(r) if c=='#') for r in MAP]
variants=sorted(set((w>>i)&15 for w in walls for i in [0,4]))
valid=[(w,r) for w in variants for r in range(16) if not w&r]
A+='    align 128\n'+table('JointIndex',[valid.index((w,r)) if not w&r else valid.index((w,r&~w)) for w in variants for r in range(16)])
A+=table('WallVariantL',[16*variants.index(w&15) for w in walls])
A+=table('WallVariantR',[16*variants.index(w>>4) for w in walls])
for prefix,pattern,shelf in [('HeadPF',8,0),('BodyPF',8,15),('TorsoPF',12,0),('CartPF',11,0),('FeetPF',5,0)]:
    for reg in range(2):
        def joint(w,r):
            v=sum(((shelf if w&(1<<i) else pattern if r&(1<<i) else 0) << (4*(1-i%2))) for i in range(reg*2,reg*2+2))
            return int(f'{v:08b}'[::-1],2) if reg else v
        A+='    align 64\n'+table(prefix+str(reg+1),[joint(w,r) for w,r in valid])
A+=table('StockColors',[0x2e,0x2e,0xae,0x2e,0x4e,0x2e,0x8e,0x0e])
A+=table('Walls',[sum(1<<x for x,c in enumerate(r) if c=='#') for r in MAP])
A+='    align 16\n'+table('WallLeft',[w&15 for w in walls])+table('WallRight',[w>>4 for w in walls])
for name,values in [('XPos',[16,32,48,64,96,112,128,144]),('YPos',[i*21+7 for i in range(8)]),('XSteps',[i*2 for i in range(8)]),('YSteps',[round(i*21/8) for i in range(8)]),('Bits',[1<<i for i in range(8)])]:A+=table(name,values)
# RESP1 timing: after P0 draw (8 cycles), loop n times, then RESP1.
# Approximate coarse X = 15*n-35; calibrate exact using emulator.
xs=[16,32,48,64,96,112,128,144]
ns=[round((x+35)/15) for x in xs]
A+=table('DetailColor',[0,0x4e,0x9e,0xce,0x6e])
A+=table('CopyMode',[0,1,2,4])
# Each index denotes 2 color clocks. Packed HMP high nibble, coarse delay low nibble.
A+=table('FinePosition',[(((15*max(1,round((x+35)/15))-35-x)&15)<<4)|max(1,round((x+35)/15)) for x in range(0,160,2)])
A+=table('SlotRowBase',[32*r for r in range(8)])
A+=table('StockLeft',[r*2+(v&1) for r in range(8) for v in range(4)])
A+=table('StockRight',[16+r*2+((v>>1)&1) for r in range(8) for v in range(4)])
# P1 art pointer offsets. Vertical phase shifts toward the actual contact band,
# capped at 4 raster lines to retain enough detail in the band. PF remains visible.
art_offsets=[]
for direction in range(3):
    for phase in range(8):
        shift=0 if direction==0 else [0,2,3,4,-4,-4,-3,-2][phase]*(1 if direction==1 else -1)
        art_offsets.append((96 if phase&4 else 32)-shift)
A+=table('ArtOffset',art_offsets)
# Page-aligned sprite rows followed by zeros: a wrapped Y coordinate has
# no accidental pixels anywhere outside the 10-line silhouette.
# 8-bit double-width P0, human occupies high nibble and cart low nibble.
# Human is unchanged between fatal burst phases; cart bits alone differ.
humanA=[6,6,6,2,6,7,4,4,4,4,5,5,9,9];humanB=humanA[:10]+[4,6,6,4]
cart=[0,0,0,0,0,8,15,9,9,15,0,5,0,0]
burstA=[1,4,10,15,6,15,5,9,2,8,4,1,0,0];burstB=[8,0,1,4,0,2,8,0,4,0,1,0,0,0]
for name,h,c in [('PlayerWalkA',humanA,cart),('PlayerWalkB',humanB,cart),('PlayerBurstA',humanA,burstA),('PlayerBurstB',humanA,burstB)]:
    shape=[(a<<4)|b for a,b in zip(h,c)]
    A+='    align 256\n'+table(name,shape+[0]*(256-len(shape)))
# Two identical sparse art pages; Y wrap jumps exactly 256 bytes, retaining data.
rivalart=[0]*176
ra=[0x60,0x60,0x60,0x20,0x60,0x78,0x4f,0x49,0x4f,0x45,0x50,0x90]
rb=ra[:9]+[0x45,0x60,0x40]
rivalart[32:44]=ra;rivalart[96:108]=rb
A+='    align 256\n'+table('RivalArtMirror',rivalart)
A+='    align 256\n'+table('RivalArtHigh',rivalart)
A+='VideoEnd = *\n    IF VideoEnd > $ffb0\n    ERR\n    ENDIF\n'
A+=gate(2)
A+='    seg PresentationBank\n    org $3000\n    rorg $f000\nPresentation\n    lda #0\n    sta $1b\n    sta $1c\n    sta $0a\n    ldx #0\n    lda mode\n    cmp #2\n    beq PresentationRows\n    ldx #96\nPresentationRows\n    ldy #2\nPresentationLine\n    sta $02\n    lda ScreenColor,x\n    sta $08\n    lda ScreenL0,x\n    sta $0d\n    lda ScreenL1,x\n    sta $0e\n    lda ScreenL2,x\n    sta $0f\n    nop\n    nop\n    nop\n    lda ScreenR0,x\n    sta $0d\n    lda ScreenR1,x\n    sta $0e\n    lda ScreenR2,x\n    sta $0f\n    dey\n    bne PresentationLine\n    inx\n    cpx #96\n    beq PresentationDone\n    cpx #187\n    bne PresentationRows\nPresentationDone\n    lda #0\n    sta $0d\n    sta $0e\n    sta $0f\n    jmp $ffe2\n'
# Original 40-cell bitmap title, readable full width; no external artwork.
FONT3={c:g for c,g in zip('0123456789',font[:10])};FONT3.update(letters);FONT3.update({'\'':'22000','-':'00700',':':'02020','C':'74447','K':'55655','W':'55575'})
def screen(title):
    rows=[[0]*40 for _ in range(96 if title else 91)]; colors=[0x8a]*len(rows)
    def text(t,y,color,scale=1):
        wide={'M':(17,27,21,17,17),'N':(17,25,21,19,17)}
        width=(sum((5 if c in wide else 3)+1 for c in t)-1)*scale;x=(40-width)//2
        off=0
        for c in t:
            g=wide.get(c,tuple(int(v) for v in FONT3.get(c,'00000')));w=5 if c in wide else 3
            for k,n in enumerate(g):
                for j in range(w):
                    if int(n)&((1<<(w-1))>>j):
                        for dy in range(scale):
                            for dx in range(scale):
                                yy=y+k*scale+dy;xx=x+(off+j)*scale+dx
                                if 0<=xx<40 and 0<=yy<len(rows):rows[yy][xx]=1;colors[yy]=color
            off+=w+1
    def rect(x,y,w,h,color,fill=True):
        for yy in range(y,y+h):
            colors[yy]=color
            for xx in range(x,x+w):
                if fill or yy in (y,y+h-1) or xx in (x,x+w-1):rows[yy][xx]=1
    if title:
        rect(2,2,36,2,0x8c);rect(2,88,36,2,0x8c)
        text('SHOP',8,0x2e,2);text("'N",22,0x0e,2);text('DROP!',36,0x2e,2)
        # cart graphic and wheels
        rect(11,51,2,8,0x3e);rect(13,57,16,2,0x3e);rect(15,50,14,7,0x3e,False);rect(17,61,3,3,0x3e);rect(26,61,3,3,0x3e)
        text('FIRE TO',70,0x0e);text('START',79,0xce)
    else:
        rect(2,3,36,2,0x46);text('GAME',14,0x46,2);text('OVER',30,0x46,2)
        text('FIRE TO',62,0x0e);text('RETRY',73,0xce);rect(2,87,36,2,0x46)
    return rows,colors
screens=[screen(True),screen(False)]
rows=[r for data,c in screens for r in data];colors=[v for data,c in screens for v in c]
for name,vals in [('ScreenColor',colors)]+[(n,[sum(r[o+j] << sh for j,sh in enumerate(shifts)) for r in rows]) for n,o,shifts in [('ScreenL0',0,[4,5,6,7]),('ScreenL1',4,list(range(7,-1,-1))),('ScreenL2',12,list(range(8))),('ScreenR0',20,[4,5,6,7]),('ScreenR1',24,list(range(7,-1,-1))),('ScreenR2',32,list(range(8)))]]:
    A+='    align 256\n'+table(name,vals)
A+='PresentationEnd = *\n    IF PresentationEnd > $ffb0\n    ERR\n    ENDIF\n'
A+=gate(3)

# RC3 bank move: move the complete pre-visible arena preparation and its exclusive tables to bank3.
start=A.index('\nPrepareArena\n',A.index('\nFrame\n',A.index('seg VideoBank')))
end=A.index('\nSetupHUDColor\n',start)
prep=A[start:end].replace('\nPrepareArena\n','\nPrepareArenaBank\n',1)+'\n    jmp $ffd2\n'
A=A[:start]+'\nPrepareArena\n    jsr $ffb6\n'+A[end:]
start=A.index('\nPosition\n',A.index('seg VideoBank')); end=A.index('    align 16\nWallPF1',start)
prep+=A[start:end]; A=A[:start]+'\n'+A[end:]
# Move only tables referenced exclusively by preparation; keep other tables in the visible bank.
for label in ['XPos','YPos','XSteps','YSteps','Bits','FinePosition','SlotRowBase','JointIndex','WallVariantL','WallVariantR']:
 start=A.index('\n'+label+'\n',A.index('seg VideoBank'))
 end=start+len(label)+2
 while A[end:].startswith('    .byte '):end=A.index('\n',end)+1
 prep+=A[start:end]; A=A[:start]+'\n'+A[end:]
# Gate at shared unused offset. Absolute common return uses the original video return stub.
for b in range(4):
 marker=f'    org ${b*4096+0xfc0:04x}\n'
 A=A.replace(marker,f'    org ${b*4096+0xfb6:04x}\n    rorg $ffb6\n    bit $fff9\n    jmp PrepareArenaBank\n'+marker,1)
prep+='\nCopyModePrep\n    .byte 0,1,2,4\n'
A=A.replace('PresentationEnd = *',prep+'\nPresentationEnd = *',1)

Path('maze.asm').write_text(A)
