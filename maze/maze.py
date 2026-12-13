#!/usr/bin/env python3
"""Generate an experimental grid-based NTSC F6 ROM, not a production release."""
from collections import deque
from pathlib import Path
# 8x8, symmetrical maze with loops and junctions. # = shelf.
MAP=['........','.##..##.','........','.#.##.#.','........','.##..##.','........','..#..#..']
walk={y*8+x for y,r in enumerate(MAP) for x,c in enumerate(r) if c=='.'}
spawn=[0,7,18,21,32,39,50,53]
checkout=59
assert set(spawn+[checkout])<=walk

def neighbors(p):
    x,y=p%8,p//8
    return [q if q in walk else p for q in (p-8 if y else -1,p+8 if y<7 else -1,p-1 if x else -1,p+1 if x<7 else -1)]
def route(target):
    d={target:0}; q=deque([target])
    while q:
        p=q.popleft()
        for n in neighbors(p):
            if n not in d:d[n]=d[p]+1;q.append(n)
    assert set(d)==walk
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
    lda pos
    lsr
    lsr
    lsr
    sta playerrow
    lda pos
    and #7
    tax
    lda XPos,x
    ldx #0
    jsr Position
    lda pos
    and #7
    tax
    lda XPos,x
    clc
    adc #8
    ldx #1
    jsr Position
    sta $02
    sta $2a
    sta $02
    sta $2b
    lda #$0e
    ldx grace
    beq HumanColor
    lda #$3e
HumanColor
    sta $06
    lda #$2e
    ldx mode
    beq CartColor
    lda #$46
CartColor
    sta $07
    lda #$00
    sta $09
    lda #0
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
    lda #0
    sta row
Band
    lda #$00
    sta $09
    sta $02
    ldx row
    lda Walls,x
    sta wallmask
    sta mask
    lda #0
    sta $1b
    sta $1c
    cpx playerrow
    bne HidePlayer
    lda #5
HidePlayer
    sta showplayer
    lda #$ae
    sta $08
    jsr DrawMask
    ; Each actor owns a distinct raster strip, all five visible each frame.
    ldx #0
Actor
    sta $02
    stx who
    lda showplayer
    beq NoPlayerDraw
    lda Human,x
    sta $1b
    lda mode
    beq NormalCart
    lda blast
    beq ClearCart
    and #7
    tay
    lda Burst,y
    bne SetCart
ClearCart
    lda #0
    beq SetCart
NormalCart
    lda Cart,x
SetCart
    sta $1c
    sta $02
NoPlayerDraw
    ldx who
    lda pos,x
    lsr
    lsr
    lsr
    cmp row
    bne NoActor
    cpx #0
    beq NoActor
    lda pos,x
    and #7
    tay
    lda Bits,y
    sta mask
    lda Colors,x
    bne ActorColor
NoActor
    lda wallmask
    sta mask
    lda #$ae
ActorColor
    sta $08
    jsr DrawMask
    jsr DrawMask
    ldx who
    inx
    cpx #5
    bne Actor
    sta $02
    ldx row
    lda stock,x
    sta mask
    cpx #7
    bne NormalStock
    ora #8
    sta mask
    lda #$0e
    bne StockColor
NormalStock
    lda mask
    bne HasStock
    lda wallmask
    sta mask
    lda #$ae
    bne StockColor
HasStock
    lda #$2e
StockColor
    sta $08
    jsr DrawMask
    sta $02
    lda wallmask
    sta mask
    lda moneylife
    beq NoMoney
    lda money
    lsr
    lsr
    lsr
    cmp row
    bne NoMoney
    lda money
    and #7
    tay
    lda Bits,y
    sta mask
    lda #$ce
    bne MoneyColor
NoMoney
    lda #$ae
MoneyColor
    sta $08
    jsr DrawMask
    sta $02
    lda #0
    sta $1b
    sta $1c
    inc row
    lda row
    cmp #8
    beq VisibleEnd
    jmp Band
VisibleEnd
    lda #2
    sta $01
    lda #34
    sta $296
    jsr Logic
WaitOS
    lda $284
    bne WaitOS
    sta $02
    jmp Frame
; draw one scanline, asym PF1/PF2. PF0 is empty; 8 x 16 pixel cells.
DrawMask
    ldx mask
    sta $02
    lda L1,x
    sta $0e
    lda L2,x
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
    nop
    lda R1,x
    sta $0e
    lda R2,x
    sta $0f
    rts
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
    sta moneylife
    sta blast
    sta fx
    sta progress
    sta stepcount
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
    lda blast
    beq Restart
    dec blast
    lda #8
    sta $15
    lda blast
    lsr
    sta $19
    rts
Restart
    lda #0
    sta $19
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
    jmp AudioDone
Quiet
    sta $19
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
    lda clock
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
    lda progress
    cmp #8
    bcc SlowRivals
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
    lda clock
    and #7
    bne RivalMove
    ldx pos
    lda $280
    and #$10
    beq Up
    lda $280
    and #$20
    beq Down
    lda $280
    and #$40
    beq Left
    lda $280
    and #$80
    bne RivalMove
    lda AdjR,x
    bpl StorePlayer
Up
    lda AdjU,x
    bpl StorePlayer
Down
    lda AdjD,x
    bpl StorePlayer
Left
    lda AdjL,x
StorePlayer
    sta pos
    lda grace
    bne RivalMove
    ldx #4
EntryCollision
    lda pos,x
    cmp pos
    bne EntryNext
    jmp Hit
EntryNext
    dex
    bne EntryCollision
RivalMove
    lda stepcount
    and #3
    clc
    adc #1
    sta who
    tax
    lda cargo,x
    cmp Caps,x
    bcs ToCash
    ldy targets,x
    cpy #8
    bcs SelectTarget
    lda owners,y
    cmp #255
    beq Target
SelectTarget
    lda stepcount
    clc
    adc who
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
    sta pos,x
Collide
    lda grace
    bne Pickups
    ldx #4
HitLoop
    lda pos,x
    cmp pos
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
    jsr Record
    jmp MakeStock
Pickups
    ldx #0
AllActors
    stx who
    lda cargo,x
    cmp Caps,x
    bcs Checkout
    ldy #0
PickupLoop
    lda owners,y
    cmp #255
    bne NextItem
    lda Spawn,y
    cmp pos,x
    bne NextItem
    txa
    sta owners,y
    inc cargo,x
    cpx #0
    bne Checkout
    lda #4
    sta fx
    lda #4
    sta $15
    lda #10
    sta $17
    jmp Checkout
NextItem
    iny
    cpy #8
    bne PickupLoop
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
    lda #4
    sta $15
    lda #5
    sta $17
    ldy #0
PayLoop
    sty item
    lda owners,y
    bne SkipPay
    lda Prices,y
    sta delta
    lda PriceHi,y
    sta delta+1
    lda #1
    sta direction
    jsr Apply
SkipPay
    ldy item
    iny
    cpy #8
    bne PayLoop
RivalPay
    jsr Release
NextActor
    ldx who
    inx
    cpx #5
    beq ActorsDone
    jmp AllActors
ActorsDone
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
    lda #7
    sta $15
    lda #18
    sta $17
    lda #1
    sta delta+1
    jsr Apply
MakeStock
    lda #0
    ldx #7
ZeroStock
    sta stock,x
    dex
    bpl ZeroStock
    ldy #7
StockLoop
    lda owners,y
    cmp #255
    bne StockNext
    lda Spawn,y
    lsr
    lsr
    lsr
    tax
    lda Spawn,y
    and #7
    sty item
    tay
    lda Bits,y
    ora stock,x
    sta stock,x
    ldy item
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
; signed BCD magnitude, clamp at 9999.
Apply
    lda scorelo
    sta oldlo
    lda scorehi
    sta oldhi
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
    bcc Applied
    lda #$99
    sta scorelo
    sta scorehi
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
    bcs Applied
    sec
    lda delta
    sbc oldlo
    sta scorelo
    lda delta+1
    sbc oldhi
    sta scorehi
    lda direction
    sta sign
Applied
    cld
    lda scorelo
    ora scorehi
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
    lda sign
    sta bestsign
KeepBest
    rts
MakeHUD
    lda scorelo
    sta oldlo
    lda scorehi
    sta oldhi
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
    and #128
    beq ScoreHUD
    lda bestlo
    sta oldlo
    lda besthi
    sta oldhi
    ldx bestsign
ScoreHUD
    lda #10
    beq Plus
    lda #11
Plus
    sta chars
    lda oldhi
    lsr
    lsr
    lsr
    lsr
    sta chars+1
    lda oldhi
    and #15
    sta chars+2
    lda oldlo
    lsr
    lsr
    lsr
    lsr
    sta chars+3
    lda oldlo
    and #15
    sta chars+4
    lda #12
    sta chars+5
    lda life
    sta chars+6
    lda cargo
    sta chars+7
    lda mode
    beq HUDStart
    lda blast
    bne HUDStart
    lda #20
    sta chars+7
    lda clock
    and #128
    beq FinalTag
    lda #21
    bne ResultTag
FinalTag
    lda #22
ResultTag
    sta chars+6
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
    ldx #3
HUDPad
    sta $02
    lda #0
    sta $0e
    sta $0f
    dex
    bne HUDPad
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
# HUD row pointers are indexed by byte offset 0,4,...,16.
font=['75557','22222','71747','71717','55711','74717','74757','71111','75757','75717','02720','00700','72727','74757','25755','57555','74747','75557','55552','65765','00000','65756','74744']
# 3-bit glyphs are padded by one zero bit.
for row in range(5): A+=table('Font'+str(row),[int(g[row])*2 for g in font])
A+='FontLo\n    .byte '+','.join('<Font'+str(i//4) for i in range(20))+'\nFontHi\n    .byte '+','.join('>Font'+str(i//4) for i in range(20))+'\n'
A+=table('MoneySpawn',[1,6,16,23,33,38,48,55])
A+=table('Banner',[13,14,15,16,17,18,16,19])
A+=table('Reverse',[int(f'{i:08b}'[::-1],2) for i in range(256)])
for name,shift,reverse in [('L1',0,False),('L2',2,True),('R1',4,False),('R2',6,True)]:
    A+='    align 256\n'
    A+=table(name,[((6 if reverse else 0x60) if n&(1<<shift) else 0)|((0x60 if reverse else 6) if n&(1<<(shift+1)) else 0) for n in range(256)])
A+=table('Walls',[sum(1<<x for x,c in enumerate(r) if c=='#') for r in MAP])
for name,i in zip(['AdjU','AdjD','AdjL','AdjR'],range(4)):A+=table(name,[neighbors(p)[i] if p in walk else p for p in range(64)])
for i,t in enumerate(spawn+[checkout]):A+=table('Route'+str(i),route(t))
for part in ['Lo','Hi']:A+='Route'+part+'\n    .byte '+','.join(('<' if part=='Lo' else '>')+'Route'+str(i) for i in range(9))+'\n'
for name,values in [('XPos',[16,32,48,64,96,112,128,144]),('Human',[0x18,0x3c,0x18,0x3c,0x24]),('Cart',[0,0x42,0x7e,0x3c,0x24]),('Burst',[0x81,0x24,0x5a,0xff,0x3c,0x66,0x18,0x42]),('Bits',[1<<i for i in range(8)]),('Spawn',spawn),('StartPos',[56,0,7,32,39]),('Caps',[4,1,2,3,4]),('Colors',[14,70,134,198,54]),('Prices',[0x40,0x80,0,0x50,0,0x40,0x60,0x80]),('PriceHi',[0,0,1,1,2,2,1,1])]:A+=table(name,values)
A+='''CodeEnd = *
    IF CodeEnd > $ffb0
    ERR
    ENDIF
    org $0ff0
    rorg $fff0
ResetGate
    bit $fff6
    jmp Start
    org $0ffc
    rorg $fffc
    .word ResetGate,ResetGate
'''
for bank in range(1,4):A+=f'''    org ${bank*4096+0xff0:04x}
    rorg $fff0
    bit $fff6
    jmp $f000
    org ${bank*4096+0xffc:04x}
    rorg $fffc
    .word $fff0,$fff0
'''
Path('maze.asm').write_text(A)
