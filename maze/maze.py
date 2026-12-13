#!/usr/bin/env python3
"""Generate an experimental grid-based NTSC F6 ROM, not a production release."""
from collections import deque
from pathlib import Path
# 8x8, symmetrical maze with loops and junctions. # = shelf.
MAP=['........','.##..##.','........','.#.#.#.#','........','.##..##.','...#...#','#...#...']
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
rivalRow ds 5
rivalShape ds 5
rivalReg ds 5
cartRender ds 10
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
    ldx #4
PrepRivals
    lda pos,x
    lsr
    lsr
    lsr
    sta rivalRow,x
    lda pos,x
    and #7
    sta item
    lsr
    sta rivalReg,x
    txa
    asl
    asl
    asl
    ora item
    sta rivalShape,x
    dex
    bne PrepRivals
    ldx #4
PrepCart
    lda mode
    beq PrepNormalCart
    lda blast
    beq PrepEmptyCart
    lsr
    lsr
    and #7
    tay
    lda BurstOffset,y
    sta item
    txa
    clc
    adc item
    tay
    lda BurstFrames,y
    jmp PrepCartStore
PrepEmptyCart
    lda #0
    beq PrepCartStore
PrepNormalCart
    lda Cart,x
PrepCartStore
    sta cartRender,x
    lda #0
    sta cartRender+5,x
    dex
    bpl PrepCart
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
    sta $02
    lda #0
    sta $1b
    sta $1c
    ldx row
    lda WallLeft1,x
    sta $0e
    lda WallLeft2,x
    sta $0f
    lda #$8a
    sta $08
    lda #0
    sta hud
    sta hud+1
    sta hud+2
    sta hud+3
    sta hud+4
    sta hud+5
    sta hud+6
    sta hud+7
    sta $02
    sta hud+8
    sta hud+9
    sta hud+10
    sta hud+11
    sta hud+12
    sta hud+13
    sta hud+14
    sta hud+15
    sta hud+16
    sta hud+17
    sta hud+18
    sta hud+19
    lda #5
    cpx playerrow
    bne SpriteOffset
    lda #0
SpriteOffset
    sta showplayer
    ldx #1
ComposeRival
    sta $02
    stx who
    lda rivalRow,x
    cmp row
    bne RivalAbsent
    ldy rivalReg,x
    lda rivalShape,x
    tax
    lda Glyph0,x
    ora hud,y
    sta hud,y
    lda Glyph1,x
    ora hud+4,y
    sta hud+4,y
    sta $02
    lda Glyph2,x
    ora hud+8,y
    sta hud+8,y
    lda Glyph3,x
    ora hud+12,y
    sta hud+12,y
    lda Glyph4,x
    ora hud+16,y
    sta hud+16,y
    jmp RivalNext
RivalAbsent
    sta $02
RivalNext
    ldx who
    inx
    cpx #5
    bne ComposeRival
    ; All four silhouettes share the same logical tile-center Y.
    lda #$3e
    sta $08
    ldy showplayer
    ldx #0
    jsr DrawGlyph
    iny
    ldx #4
    jsr DrawGlyph
    jsr DrawGlyph
    iny
    ldx #8
    jsr DrawGlyph
    jsr DrawGlyph
    iny
    ldx #12
    jsr DrawGlyph
    jsr DrawGlyph
    iny
    ldx #16
    jsr DrawGlyph
    ; stock and checkout occupy a distinct lower stripe.
    sta $02
    lda #0
    sta $1b
    sta $1c
    ldx row
    lda WallLeft1,x
    sta $0e
    lda WallLeft2,x
    sta $0f
    lda #$8a
    sta $08
    lda stock,x
    sta mask
    cpx #7
    bne StockColor
    lda #8
    sta mask
    lda #$0e
    bne DrawStock
StockColor
    lda #$2e
DrawStock
    sta color
    jsr DrawMask
    sta $02
    ldx row
    lda WallLeft1,x
    sta $0e
    lda WallLeft2,x
    sta $0f
    lda #$8a
    sta $08
    lda #0
    sta mask
    cpx oldlo
    bne MoneyColor
    lda oldhi
    sta mask
MoneyColor
    lda #$ce
    sta color
    jsr DrawMask
    inc row
    lda row
    cmp #8
    beq VisibleEnd
    jmp Band
DrawGlyph
    sta $02
    lda hud,x
    sta $0e
    lda hud+1,x
    sta $0f
    lda Human,y
    sta $1b
    lda cartRender,y
    sta $1c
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

VisibleEnd
    lda #2
    sta $01
    lda #33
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
    lda color
    sta $08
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
    cpx #0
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
    lda #0
    sta $0e
    sta $0f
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
boot=boot.replace('    jsr NewGame','    jsr NewGame\n    jmp $ffd6')
render=render.replace('    jsr Logic','    jsr $ffc0')
A=header+'    seg LogicBank\n    org $0000\n    rorg $f000\n'+boot+'\nLogicEntry\n    jsr Logic\n    jmp $ffd2\nNewGame\n'+logic+'\n'
# Game logic tables.
for name,i in zip(['AdjU','AdjD','AdjL','AdjR'],range(4)):A+=table(name,[neighbors(p)[i] if p in walk else p for p in range(64)])
for i,t in enumerate(spawn+[checkout]):A+=table('Route'+str(i),route(t))
for part in ['Lo','Hi']:A+='Route'+part+'\n    .byte '+','.join(('<' if part=='Lo' else '>')+'Route'+str(i) for i in range(9))+'\n'
for name,values in [('MoneySpawn',[1,6,16,23,33,38,48,54]),('LogicBits',[1<<i for i in range(8)]),('Spawn',spawn),('StartPos',[57,0,7,32,39]),('Caps',[4,1,2,3,4]),('Prices',[0x40,0x80,0,0x50,0,0x40,0x60,0x80]),('PriceHi',[0,0,1,1,2,2,1,1])]:A+=table(name,values)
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
A+=gate(0)+gate(1)
A+='    seg VideoBank\n    org $2000\n    rorg $f000\nFrame\n'+render+'\nMakeHUD\n'+hud+'\n'
# HUD row pointers are indexed by byte offset 0,4,...,16.
font=['75557','22222','71747','71717','55711','74717','74757','71111','75757','75717','02720','00700','76737','74757','25755','57555','74747','75557','55552','65765','00000','65756','74744']
for row in range(5): A+=table('Font'+str(row),[int(g[row])*2 for g in font])
A+='FontLo\n    .byte '+','.join('<Font'+str(i//4) for i in range(20))+'\nFontHi\n    .byte '+','.join('>Font'+str(i//4) for i in range(20))+'\n'
A+=table('Banner',[13,14,15,16,17,18,16,19])
A+=table('BurstOffset',[i*5 for i in range(8)])
A+=table('BurstFrames',[0,0,0,0,0,0,0x81,0,0x24,0,0x81,0x24,0x42,0x18,0x81,0x81,0x42,0x24,0x42,0x81,0x24,0x5a,0xff,0x5a,0x24,0x18,0x7e,0xff,0x7e,0x18,0x18,0x3c,0x7e,0x3c,0x18,0,0x42,0x7e,0x3c,0x24])
A+=table('Reverse',[int(f'{i:08b}'[::-1],2) for i in range(256)])
for name,shift,reverse in [('L1',0,False),('L2',2,True),('R1',4,False),('R2',6,True)]:
    A+='    align 256\n'
    A+=table(name,[((6 if reverse else 0x60) if n&(1<<shift) else 0)|((0x60 if reverse else 6) if n&(1<<(shift+1)) else 0) for n in range(256)])
# 4-bit glyph in each tile. PF1 shifts normal, PF2 reverses bit order.
def nibble_pattern(value,col):
    reverse=(col//2)%2
    if reverse:value=int(f'{value:04b}'[::-1],2)
    shift=4 if ((col%2)==0) != bool(reverse) else 0
    return value<<shift
patterns=[[0]*5,[4,4,14,6,10],[2,2,7,3,5],[6,4,14,6,10],[2,6,7,3,5]]
for glyph in range(5):
    A+=table('Glyph'+str(glyph),[nibble_pattern(patterns[actor][glyph],col) for actor in range(5) for col in range(8)])
A+=table('WallLeft1',[sum(nibble_pattern(15,col) for col in (0,1) if r[col]=='#') for r in MAP])
A+=table('WallLeft2',[sum(nibble_pattern(15,col) for col in (2,3) if r[col]=='#') for r in MAP])
A+=table('Walls',[sum(1<<x for x,c in enumerate(r) if c=='#') for r in MAP])
for name,values in [('XPos',[16,32,48,64,96,112,128,144]),('Human',[0x18,0x18,0x3c,0x18,0x24,0,0,0,0,0]),('Cart',[0,0x42,0x7e,0x3c,0x24]),('Bits',[1<<i for i in range(8)]),('Colors',[14,70,134,198,54])]:A+=table(name,values)
A+='VideoEnd = *\n    IF VideoEnd > $ffb0\n    ERR\n    ENDIF\n'
A+=gate(2)+gate(3)
Path('maze.asm').write_text(A)
