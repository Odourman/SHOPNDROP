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
    lda #2
    sta mode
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
AdjU
    .byte 0,1,2,3,4,5,6,7,0,9,10,11,12,5,14,7
    .byte 8,17,18,11,12,13,22,15,16,25,18,19,28,29,22,31
    .byte 24,33,34,27,36,37,30,39,32,41,42,35,36,45,38,39
    .byte 40,49,50,43,44,53,46,55,56,49,50,51,52,53,54,63
AdjD
    .byte 8,1,2,3,4,13,6,15,16,9,10,19,20,21,14,23
    .byte 24,17,26,27,20,21,30,23,32,25,26,35,28,29,38,31
    .byte 40,33,34,43,44,37,46,47,48,41,42,51,52,45,54,47
    .byte 48,57,58,59,60,61,62,55,56,57,58,59,60,61,62,63
AdjL
    .byte 0,0,1,3,4,5,5,6,8,9,10,11,11,12,14,15
    .byte 16,16,17,18,19,20,21,22,24,25,26,26,28,29,30,31
    .byte 32,32,34,35,35,37,38,38,40,41,42,43,43,45,46,46
    .byte 48,48,49,50,51,52,53,55,56,57,57,58,59,60,61,63
AdjR
    .byte 1,2,2,3,4,6,7,7,8,9,10,12,13,13,14,15
    .byte 17,18,19,20,21,22,23,23,24,25,27,27,28,29,30,31
    .byte 33,33,34,36,36,37,39,39,40,41,42,44,44,45,47,47
    .byte 49,50,51,52,53,54,54,55,56,58,59,60,61,62,62,63
Route0
    .byte 0,0,1,3,4,13,5,15,0,9,10,19,20,21,14,23
    .byte 8,16,17,18,19,20,21,22,16,25,18,19,28,29,22,31
    .byte 24,32,34,27,35,37,30,38,32,41,42,35,36,45,38,39
    .byte 40,48,49,43,44,52,46,55,56,49,50,51,52,53,54,63
Route1
    .byte 8,0,1,3,4,6,7,7,16,9,10,12,13,5,14,7
    .byte 17,18,19,11,12,13,23,15,16,25,18,19,28,29,22,31
    .byte 24,32,34,27,35,37,30,38,32,41,42,35,36,45,38,39
    .byte 40,50,51,43,53,54,46,55,56,49,50,51,52,53,54,63
Route2
    .byte 8,0,1,3,4,13,5,15,16,9,10,19,20,21,14,23
    .byte 17,18,18,18,19,20,21,22,16,25,18,19,28,29,22,31
    .byte 24,32,34,27,35,37,30,38,32,41,42,35,36,45,38,39
    .byte 40,48,51,43,44,52,46,55,56,49,50,51,52,53,54,63
Route3
    .byte 8,0,1,3,4,13,5,15,16,9,10,19,20,21,14,23
    .byte 17,18,19,20,21,21,21,22,16,25,18,19,28,29,22,31
    .byte 24,32,34,27,35,37,30,38,32,41,42,35,36,45,38,39
    .byte 40,50,51,43,44,54,46,55,56,49,50,51,52,53,54,63
Route4
    .byte 8,0,1,3,4,13,5,15,16,9,10,19,20,21,14,23
    .byte 24,16,17,18,19,20,21,22,32,25,18,19,28,29,22,31
    .byte 32,32,34,27,44,37,30,47,32,41,42,51,52,45,54,46
    .byte 40,48,49,50,51,52,53,55,56,49,50,51,52,53,54,63
Route5
    .byte 8,0,1,3,4,13,5,15,16,9,10,19,20,21,14,23
    .byte 17,18,19,20,21,22,30,22,16,25,18,19,28,29,38,31
    .byte 24,32,34,27,44,37,39,39,48,41,42,51,52,45,38,39
    .byte 49,50,51,52,53,54,46,55,56,49,50,51,52,53,54,63
Route6
    .byte 8,0,1,3,4,13,5,15,16,9,10,19,20,21,14,23
    .byte 24,16,26,27,19,20,30,22,32,25,27,35,28,29,38,31
    .byte 40,32,34,43,44,37,46,47,48,41,42,51,52,45,54,46
    .byte 49,50,50,50,51,52,53,55,56,49,50,51,52,53,54,63
Route7
    .byte 8,0,1,3,4,13,5,15,16,9,10,19,20,21,14,23
    .byte 24,18,26,27,19,22,30,22,32,25,27,35,28,29,38,31
    .byte 40,32,34,43,44,37,46,47,48,41,42,51,52,45,54,46
    .byte 49,50,51,52,53,53,53,55,56,49,50,51,52,53,54,63
Route8
    .byte 8,0,1,3,4,13,5,15,16,9,10,19,20,21,14,23
    .byte 24,18,26,27,19,20,30,22,32,25,27,35,28,29,38,31
    .byte 40,32,34,43,44,37,46,47,48,41,42,51,52,45,54,46
    .byte 49,57,58,59,60,61,62,55,56,58,59,59,59,60,61,63
RouteLo
    .byte <Route0,<Route1,<Route2,<Route3,<Route4,<Route5,<Route6,<Route7,<Route8
RouteHi
    .byte >Route0,>Route1,>Route2,>Route3,>Route4,>Route5,>Route6,>Route7,>Route8
Dist0
    .byte 0,1,2,255,255,9,10,11,1,255,255,6,7,8,255,10
    .byte 2,3,4,5,6,7,8,9,3,255,5,6,255,255,9,255
    .byte 4,5,255,7,8,255,10,11,5,255,255,8,9,255,11,12
    .byte 6,7,8,9,10,11,12,255,255,8,9,10,11,12,13,255
Dist1
    .byte 11,12,13,255,255,2,1,0,10,255,255,5,4,3,255,1
    .byte 9,8,7,6,5,4,3,2,10,255,8,7,255,255,4,255
    .byte 11,12,255,8,9,255,5,6,12,255,255,9,10,255,6,7
    .byte 13,12,11,10,9,8,7,255,255,13,12,11,10,9,8,255
Dist2
    .byte 4,5,6,255,255,5,6,7,3,255,255,2,3,4,255,6
    .byte 2,1,0,1,2,3,4,5,3,255,1,2,255,255,5,255
    .byte 4,5,255,3,4,255,6,7,5,255,255,4,5,255,7,8
    .byte 6,7,6,5,6,7,8,255,255,8,7,6,7,8,9,255
Dist3
    .byte 7,8,9,255,255,2,3,4,6,255,255,3,2,1,255,3
    .byte 5,4,3,2,1,0,1,2,6,255,4,3,255,255,2,255
    .byte 7,8,255,4,5,255,3,4,8,255,255,5,6,255,4,5
    .byte 9,8,7,6,7,6,5,255,255,9,8,7,8,7,6,255
Dist4
    .byte 4,5,6,255,255,9,10,11,3,255,255,6,7,8,255,10
    .byte 2,3,4,5,6,7,8,9,1,255,5,6,255,255,9,255
    .byte 0,1,255,7,8,255,10,11,1,255,255,6,7,255,9,10
    .byte 2,3,4,5,6,7,8,255,255,4,5,6,7,8,9,255
Dist5
    .byte 11,12,13,255,255,6,7,6,10,255,255,7,6,5,255,5
    .byte 9,8,7,6,5,4,3,4,10,255,8,7,255,255,2,255
    .byte 11,12,255,8,7,255,1,0,10,255,255,7,6,255,2,1
    .byte 9,8,7,6,5,4,3,255,255,9,8,7,6,5,4,255
Dist6
    .byte 8,9,10,255,255,9,10,11,7,255,255,6,7,8,255,10
    .byte 6,7,6,5,6,7,8,9,5,255,5,4,255,255,7,255
    .byte 4,5,255,3,4,255,6,7,3,255,255,2,3,255,5,6
    .byte 2,1,0,1,2,3,4,255,255,2,1,2,3,4,5,255
Dist7
    .byte 11,12,13,255,255,8,9,8,10,255,255,7,8,7,255,7
    .byte 9,8,7,6,7,6,5,6,8,255,6,5,255,255,4,255
    .byte 7,8,255,4,3,255,3,4,6,255,255,3,2,255,2,3
    .byte 5,4,3,2,1,0,1,255,255,5,4,3,2,1,2,255
DistLo
    .byte <Dist0,<Dist1,<Dist2,<Dist3,<Dist4,<Dist5,<Dist6,<Dist7
DistHi
    .byte >Dist0,>Dist1,>Dist2,>Dist3,>Dist4,>Dist5,>Dist6,>Dist7
ValueOrder
    .byte 5,4,7,6,3,2,1,0
SoundControl
    .byte 0,4,4,7,8
SoundFrequency
    .byte 0,7,4,18,12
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
ItemAtTile
    .byte 0,255,255,255,255,255,255,1,255,255,255,255,255,255,255,255
    .byte 255,255,2,255,255,3,255,255,255,255,255,255,255,255,255,255
    .byte 4,255,255,255,255,255,255,5,255,255,255,255,255,255,255,255
    .byte 255,255,6,255,255,7,255,255,255,255,255,255,255,255,255,255
SpawnRow
    .byte 0,0,2,2,4,4,6,6
SpawnBit
    .byte 1,128,4,32,1,128,4,32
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
    org $0fc6
    rorg $ffc6
    bit $fff7
    jmp HUDEntry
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
    seg HudBank
    org $1000
    rorg $f000
HUDEntry
    jsr MakeHUD
    jmp $ffd2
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
Font0
    .byte 14,4,14,14,10,14,14,14,14,14,0,0,14,14,10,14
    .byte 14,10,12,14,14,14,14,14,4,10,10,10,14,4,0,12
    .byte 8,10
Font1
    .byte 10,4,2,2,10,8,8,2,10,10,4,0,12,8,10,10
    .byte 10,14,10,10,8,4,8,8,10,14,10,10,4,4,0,10
    .byte 8,10
Font2
    .byte 10,4,14,14,14,14,14,2,14,14,14,14,14,14,14,10
    .byte 14,14,10,12,14,4,14,10,14,14,10,10,4,4,0,12
    .byte 8,10
Font3
    .byte 10,4,8,2,2,2,10,2,10,2,4,0,6,2,10,10
    .byte 8,10,10,10,8,4,8,10,10,10,10,10,4,0,0,10
    .byte 8,4
Font4
    .byte 14,4,14,14,2,14,14,2,14,14,0,0,14,14,10,14
    .byte 8,10,12,10,8,14,14,14,10,10,4,14,4,4,0,12
    .byte 14,4
FontLo
    .byte <Font0,<Font0,<Font0,<Font0,<Font1,<Font1,<Font1,<Font1,<Font2,<Font2,<Font2,<Font2,<Font3,<Font3,<Font3,<Font3,<Font4,<Font4,<Font4,<Font4
FontHi
    .byte >Font0,>Font0,>Font0,>Font0,>Font1,>Font1,>Font1,>Font1,>Font2,>Font2,>Font2,>Font2,>Font3,>Font3,>Font3,>Font3,>Font4,>Font4,>Font4,>Font4
TitleText
    .byte 13,14,15,16,18,19,15,16
PromptText
    .byte 20,21,19,22,16,32,24,33
Banner
    .byte 23,24,25,22,15,26,22,19
BestText
    .byte 31,22,13,28,30,30,30,30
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
HUDEnd = *
    IF HUDEnd > $ffb0
    ERR
    ENDIF
    org $1fb0
    rorg $ffb0
    bit $fff6
    jmp Start
    org $1fc0
    rorg $ffc0
    bit $fff6
    jmp LogicEntry
    org $1fc6
    rorg $ffc6
    bit $fff7
    jmp HUDEntry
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
    jsr $ffc6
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
    jsr $ffc0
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

    align 16
WallPF1
    .byte 0,240,15,255,0,240,15,255,0,240,15,255,0,240,15,255
    align 16
WallPF2
    .byte 0,0,0,0,15,15,15,15,240,240,240,240,255,255,255,255
    align 16
HeadPF1
    .byte 0,128,8,136,0,128,8,136,0,128,8,136,0,128,8,136
    align 16
HeadPF2
    .byte 0,0,0,0,1,1,1,1,16,16,16,16,17,17,17,17
    align 16
BodyPF1
    .byte 0,192,12,204,0,192,12,204,0,192,12,204,0,192,12,204
    align 16
BodyPF2
    .byte 0,0,0,0,3,3,3,3,48,48,48,48,51,51,51,51
    align 16
CartPF1
    .byte 0,176,11,187,0,176,11,187,0,176,11,187,0,176,11,187
    align 16
CartPF2
    .byte 0,0,0,0,13,13,13,13,208,208,208,208,221,221,221,221
    align 16
FeetPF1
    .byte 0,160,10,170,0,160,10,170,0,160,10,170,0,160,10,170
    align 16
FeetPF2
    .byte 0,0,0,0,5,5,5,5,80,80,80,80,85,85,85,85
    align 16
StockTopPF1
    .byte 0,96,2,98,0,96,2,98,0,96,2,98,0,96,2,98
    align 16
StockTopPF2
    .byte 0,0,0,0,4,4,4,4,224,224,224,224,228,228,228,228
    align 16
StockMidPF1
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    align 16
StockMidPF2
    .byte 0,0,0,0,14,14,14,14,160,160,160,160,174,174,174,174
    align 16
StockBottomPF1
    .byte 0,96,6,102,0,96,6,102,0,96,6,102,0,96,6,102
    align 16
StockBottomPF2
    .byte 0,0,0,0,6,6,6,6,224,224,224,224,230,230,230,230
    align 16
MoneyTopPF1
    .byte 0,240,15,255,0,240,15,255,0,240,15,255,0,240,15,255
    align 16
MoneyTopPF2
    .byte 0,0,0,0,15,15,15,15,240,240,240,240,255,255,255,255
    align 16
MoneyBottomPF1
    .byte 0,144,9,153,0,144,9,153,0,144,9,153,0,144,9,153
    align 16
MoneyBottomPF2
    .byte 0,0,0,0,9,9,9,9,144,144,144,144,153,153,153,153
    align 32
LifePF1
    .byte 64,64,64,64,112,64,69,71,66,112,64,69,71,66,112,64
    .byte 69,71,66,112
    align 32
LifePF2
    .byte 0,0,0,0,0,0,0,0,0,0,0,10,14,4,0,0
    .byte 170,238,68,0
    align 32
CargoPF1
    .byte 0,119,85,119,0,0,119,117,119,0,0,119,119,119,0,0
    .byte 119,119,119,0,0,119,119,119,0
    align 32
CargoPF2
    .byte 0,238,170,238,0,0,238,170,238,0,0,238,170,238,0,0
    .byte 238,174,238,0,0,238,238,238,0
StockColors
    .byte 46,46,174,46,78,46,142,14
Walls
    .byte 24,70,0,178,36,38,128,129
XPos
    .byte 16,32,48,64,96,112,128,144
YPos
    .byte 7,28,49,70,91,112,133,154
XSteps
    .byte 0,2,4,6,8,10,12,14
YSteps
    .byte 0,3,5,8,10,13,16,18
Bits
    .byte 1,2,4,8,16,32,64,128
    align 256
HumanWalkA
    .byte 24,24,60,60,30,24,24,36,34,66,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    align 256
HumanWalkB
    .byte 24,24,60,60,30,24,24,36,36,24,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    align 256
CartEmpty
    .byte 0,0,64,126,66,66,60,24,36,36,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    align 256
CartFull
    .byte 0,0,88,126,126,66,60,24,36,36,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    align 256
CartBurstA
    .byte 129,36,90,255,126,60,90,129,36,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    align 256
CartBurstB
    .byte 129,0,66,24,36,129,0,66,0,36,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    align 256
CartGone
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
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
    org $2fc6
    rorg $ffc6
    bit $fff7
    jmp HUDEntry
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
    org $3fc6
    rorg $ffc6
    bit $fff7
    jmp HUDEntry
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
