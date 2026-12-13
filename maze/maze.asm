    processor 6502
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
    seg LogicBank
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
    jmp $ffd6
LogicEntry
    jsr Logic
    jmp $ffd2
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
    lda LogicBits,y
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
AdjU
    .byte 0,1,2,3,4,5,6,7,0,9,10,3,4,13,14,7
    .byte 8,17,18,11,12,21,22,15,16,25,18,27,20,29,22,31
    .byte 24,33,26,35,28,37,30,39,32,41,42,35,36,45,46,39
    .byte 40,49,50,51,44,53,54,55,56,49,50,59,60,53,54,63
AdjD
    .byte 8,1,2,11,12,5,6,15,16,9,10,19,20,13,14,23
    .byte 24,17,26,19,28,21,30,23,32,25,34,27,36,29,38,31
    .byte 40,33,34,43,44,37,38,47,48,41,42,43,52,45,46,47
    .byte 48,57,58,51,52,61,62,55,56,57,58,59,60,61,62,63
AdjL
    .byte 0,0,1,2,3,4,5,6,8,9,10,11,11,13,14,15
    .byte 16,16,17,18,19,20,21,22,24,25,26,27,28,29,30,31
    .byte 32,32,33,34,35,36,37,38,40,41,42,43,43,45,46,47
    .byte 48,48,49,51,52,52,53,55,56,57,57,58,60,61,61,62
AdjR
    .byte 1,2,3,4,5,6,7,7,8,9,10,12,12,13,14,15
    .byte 17,18,19,20,21,22,23,23,24,25,26,27,28,29,30,31
    .byte 33,34,35,36,37,38,39,39,40,41,42,44,44,45,46,47
    .byte 49,50,50,51,53,54,54,55,56,58,59,59,60,62,63,63
Route0
    .byte 0,0,1,2,3,4,5,6,0,9,10,3,4,13,14,7
    .byte 8,16,17,11,12,20,21,15,16,25,18,27,20,29,22,31
    .byte 24,32,26,34,28,36,30,38,32,41,42,35,36,45,46,39
    .byte 40,48,49,51,44,52,53,55,56,49,50,58,60,53,54,62
Route1
    .byte 1,2,3,4,5,6,7,7,0,9,10,3,4,13,14,7
    .byte 8,18,19,11,12,22,23,15,16,25,18,27,20,29,22,31
    .byte 24,34,26,36,28,38,30,38,32,41,42,35,36,45,46,39
    .byte 40,48,49,51,44,52,53,55,56,49,50,58,60,53,54,62
Route2
    .byte 8,0,3,11,12,4,5,15,16,9,10,19,20,13,14,23
    .byte 17,18,18,18,19,20,21,22,16,25,18,27,20,29,22,31
    .byte 24,34,26,34,28,36,30,38,32,41,42,35,36,45,46,39
    .byte 40,48,49,51,44,52,53,55,56,49,50,58,60,53,54,62
Route3
    .byte 8,2,3,11,12,4,5,15,16,9,10,19,20,13,14,23
    .byte 17,18,19,20,21,21,21,22,16,25,18,27,20,29,22,31
    .byte 24,34,26,36,28,36,30,38,32,41,42,35,36,45,46,39
    .byte 40,48,49,51,44,52,53,55,56,49,50,58,60,53,54,62
Route4
    .byte 8,0,1,11,12,4,5,15,16,9,10,19,20,13,14,23
    .byte 24,16,26,18,28,20,30,22,32,25,34,27,36,29,38,31
    .byte 32,32,33,34,35,36,37,38,32,41,42,35,36,45,46,39
    .byte 40,48,49,51,44,52,53,55,56,49,50,58,60,53,54,62
Route5
    .byte 8,2,3,11,12,4,7,15,16,9,10,19,20,13,14,23
    .byte 24,18,26,20,28,22,30,22,32,25,34,27,36,29,38,31
    .byte 33,34,35,36,37,38,39,39,32,41,42,35,36,45,46,39
    .byte 40,48,49,51,44,52,53,55,56,49,50,58,60,53,54,62
Route6
    .byte 8,0,1,11,12,4,5,15,16,9,10,19,20,13,14,23
    .byte 24,16,26,18,28,20,30,22,32,25,34,27,36,29,38,31
    .byte 40,32,33,34,35,36,37,38,48,41,42,35,36,45,46,39
    .byte 49,50,50,51,44,52,53,55,56,49,50,58,60,53,54,62
Route7
    .byte 8,2,3,11,12,4,5,15,16,9,10,19,20,13,14,23
    .byte 24,18,26,20,28,20,30,22,32,25,34,27,36,29,38,31
    .byte 33,34,35,43,44,36,37,38,32,41,42,44,52,45,46,39
    .byte 40,48,49,51,53,53,53,55,56,49,50,58,60,53,54,62
Route8
    .byte 8,0,1,11,12,4,5,15,16,9,10,19,20,13,14,23
    .byte 24,16,26,18,28,20,30,22,32,25,34,27,36,29,38,31
    .byte 40,32,33,34,35,36,37,38,48,41,42,35,36,45,46,39
    .byte 49,57,58,51,44,52,53,55,56,58,59,59,60,53,54,62
RouteLo
    .byte <Route0,<Route1,<Route2,<Route3,<Route4,<Route5,<Route6,<Route7,<Route8
RouteHi
    .byte >Route0,>Route1,>Route2,>Route3,>Route4,>Route5,>Route6,>Route7,>Route8
MoneySpawn
    .byte 1,6,16,23,33,38,48,54
LogicBits
    .byte 1,2,4,8,16,32,64,128
Spawn
    .byte 0,7,18,21,32,39,50,53
StartPos
    .byte 57,0,7,32,39
Caps
    .byte 4,1,2,3,4
Prices
    .byte 64,128,0,80,0,64,96,128
PriceHi
    .byte 0,0,1,1,2,2,1,1
LogicEnd = *
    IF LogicEnd > $ffb0
    ERR
    ENDIF
    org $0fb0
    rorg $ffb0
    bit $fff6
    jmp Start
    org $0fc0
    rorg $ffc0
    bit $fff6
    jmp LogicEntry
    org $0fd2
    rorg $ffd2
    bit $fff8
    rts
    org $0fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $0ffc
    rorg $fffc
    .word $ffb0,$ffb0
    org $1fb0
    rorg $ffb0
    bit $fff6
    jmp Start
    org $1fc0
    rorg $ffc0
    bit $fff6
    jmp LogicEntry
    org $1fd2
    rorg $ffd2
    bit $fff8
    rts
    org $1fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $1ffc
    rorg $fffc
    .word $ffb0,$ffb0
    seg VideoBank
    org $2000
    rorg $f000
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
    jsr $ffc0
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

Font0
    .byte 14,4,14,14,10,14,14,14,14,14,0,0,14,14,4,10
    .byte 14,14,10,12,0,12,14
Font1
    .byte 10,4,2,2,10,8,8,2,10,10,4,0,12,8,10,14
    .byte 8,10,10,10,0,10,8
Font2
    .byte 10,4,14,14,14,14,14,2,14,14,14,14,14,14,14,10
    .byte 14,10,10,14,0,14,14
Font3
    .byte 10,4,8,2,2,2,10,2,10,2,4,0,6,10,10,10
    .byte 8,10,10,12,0,10,8
Font4
    .byte 14,4,14,14,2,14,14,2,14,14,0,0,14,14,10,10
    .byte 14,14,4,10,0,12,8
FontLo
    .byte <Font0,<Font0,<Font0,<Font0,<Font1,<Font1,<Font1,<Font1,<Font2,<Font2,<Font2,<Font2,<Font3,<Font3,<Font3,<Font3,<Font4,<Font4,<Font4,<Font4
FontHi
    .byte >Font0,>Font0,>Font0,>Font0,>Font1,>Font1,>Font1,>Font1,>Font2,>Font2,>Font2,>Font2,>Font3,>Font3,>Font3,>Font3,>Font4,>Font4,>Font4,>Font4
Banner
    .byte 13,14,15,16,17,18,16,19
BurstOffset
    .byte 0,5,10,15,20,25,30,35
BurstFrames
    .byte 0,0,0,0,0,0,129,0,36,0,129,36,66,24,129,129
    .byte 66,36,66,129,36,90,255,90,36,24,126,255,126,24,24,60
    .byte 126,60,24,0,66,126,60,36
Reverse
    .byte 0,128,64,192,32,160,96,224,16,144,80,208,48,176,112,240
    .byte 8,136,72,200,40,168,104,232,24,152,88,216,56,184,120,248
    .byte 4,132,68,196,36,164,100,228,20,148,84,212,52,180,116,244
    .byte 12,140,76,204,44,172,108,236,28,156,92,220,60,188,124,252
    .byte 2,130,66,194,34,162,98,226,18,146,82,210,50,178,114,242
    .byte 10,138,74,202,42,170,106,234,26,154,90,218,58,186,122,250
    .byte 6,134,70,198,38,166,102,230,22,150,86,214,54,182,118,246
    .byte 14,142,78,206,46,174,110,238,30,158,94,222,62,190,126,254
    .byte 1,129,65,193,33,161,97,225,17,145,81,209,49,177,113,241
    .byte 9,137,73,201,41,169,105,233,25,153,89,217,57,185,121,249
    .byte 5,133,69,197,37,165,101,229,21,149,85,213,53,181,117,245
    .byte 13,141,77,205,45,173,109,237,29,157,93,221,61,189,125,253
    .byte 3,131,67,195,35,163,99,227,19,147,83,211,51,179,115,243
    .byte 11,139,75,203,43,171,107,235,27,155,91,219,59,187,123,251
    .byte 7,135,71,199,39,167,103,231,23,151,87,215,55,183,119,247
    .byte 15,143,79,207,47,175,111,239,31,159,95,223,63,191,127,255
    align 256
L1
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    align 256
L2
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    .byte 0,0,0,0,6,6,6,6,96,96,96,96,102,102,102,102
    align 256
R1
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
    align 256
R2
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 96,96,96,96,96,96,96,96,96,96,96,96,96,96,96,96
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
    .byte 102,102,102,102,102,102,102,102,102,102,102,102,102,102,102,102
Glyph0
    .byte 0,0,0,0,0,0,0,0,64,4,2,32,64,4,2,32
    .byte 32,2,4,64,32,2,4,64,96,6,6,96,96,6,6,96
    .byte 32,2,4,64,32,2,4,64
Glyph1
    .byte 0,0,0,0,0,0,0,0,64,4,2,32,64,4,2,32
    .byte 32,2,4,64,32,2,4,64,64,4,2,32,64,4,2,32
    .byte 96,6,6,96,96,6,6,96
Glyph2
    .byte 0,0,0,0,0,0,0,0,224,14,7,112,224,14,7,112
    .byte 112,7,14,224,112,7,14,224,224,14,7,112,224,14,7,112
    .byte 112,7,14,224,112,7,14,224
Glyph3
    .byte 0,0,0,0,0,0,0,0,96,6,6,96,96,6,6,96
    .byte 48,3,12,192,48,3,12,192,96,6,6,96,96,6,6,96
    .byte 48,3,12,192,48,3,12,192
Glyph4
    .byte 0,0,0,0,0,0,0,0,160,10,5,80,160,10,5,80
    .byte 80,5,10,160,80,5,10,160,160,10,5,80,160,10,5,80
    .byte 80,5,10,160,80,5,10,160
WallLeft1
    .byte 0,15,0,15,0,15,0,240
WallLeft2
    .byte 0,15,0,240,0,15,240,0
Walls
    .byte 0,102,0,170,0,102,136,17
XPos
    .byte 16,32,48,64,96,112,128,144
Human
    .byte 24,24,60,24,36,0,0,0,0,0
Cart
    .byte 0,66,126,60,36
Bits
    .byte 1,2,4,8,16,32,64,128
Colors
    .byte 14,70,134,198,54
VideoEnd = *
    IF VideoEnd > $ffb0
    ERR
    ENDIF
    org $2fb0
    rorg $ffb0
    bit $fff6
    jmp Start
    org $2fc0
    rorg $ffc0
    bit $fff6
    jmp LogicEntry
    org $2fd2
    rorg $ffd2
    bit $fff8
    rts
    org $2fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $2ffc
    rorg $fffc
    .word $ffb0,$ffb0
    org $3fb0
    rorg $ffb0
    bit $fff6
    jmp Start
    org $3fc0
    rorg $ffc0
    bit $fff6
    jmp LogicEntry
    org $3fd2
    rorg $ffd2
    bit $fff8
    rts
    org $3fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $3ffc
    rorg $fffc
    .word $ffb0,$ffb0
