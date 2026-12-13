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
rivalDestBase ds 4
rivalPhaseBase ds 4
rivalDest = rivalDestBase-1
rivalPhase = rivalPhaseBase-1
rivalFine = ptr
; Phase-local row codes reuse HUD and logic scratch; see RC3 research.
hud ds 20
rowCode0 = hud+4
rowCode1 = hud+12
rowCode2 = chars
rowCode3 = ptr
renderRow = moveX
cashRow = oldtop
cashMask = spriteY
stockFlags = playerrow
pfIndex1 = mask
pfIndex2 = left
pfIndex3 = idx
pfIndex4 = right
pfIndex5 = color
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
    jsr EntryContact
    bcc EntryNext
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
EntryContact
    ; First preserve existing nearest-contact-tile rule (including gap FF).
    lda rivalPhase,x
    and #7
    tay
    cmp #4
    bcc EntryOrigin
    lda rivalDest,x
    bcs EntryTile
EntryOrigin
    lda pos,x
EntryTile
    cmp contactTile
    beq EntryYes
    ; New edge rule: both moving on same edge. End positions equal or
    ; opposite traversal crossed since the previous frame. Old-only
    ; contact moving apart is not a new hit. PlayerMove may reverse.
    cpy #0
    beq EntryNo
    lda pPhase
    beq EntryNo
    lda pos,x
    cmp pos
    beq EntrySameOrigin
    cmp pDest
    bne EntryNo
    lda rivalDest,x
    cmp pos
    bne EntryNo
    tya
    clc
    adc pPhase
    and #$fe
    cmp #8
    beq EntryYes
EntryNo
    clc
    rts
EntrySameOrigin
    lda rivalDest,x
    cmp pDest
    bne EntryNo
    cpy pPhase
    bne EntryNo
EntryYes
    sec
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
RivalSchedule
    .byte 1,1,1,1,0,1,1,1,1,0,1,1,1,1,0,1
    .byte 1,1,1,1,0,1,1,1,1,0,1,1,1,1,0,1
    .byte 0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1
    .byte 0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1
    .byte 0,1,0,1,0,1,1,1,0,1,0,1,0,1,1,1
    .byte 0,1,0,1,0,1,1,1,0,1,0,1,0,1,1,1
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
    org $0fcc
    rorg $ffcc
    bit $fff9
    jmp PrepareArenaEntry
    org $0fd2
    rorg $ffd2
    bit $fff8
    rts
    org $0fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $0fdc
    rorg $ffdc
    bit $fff9
    jmp Presentation
    org $0fe2
    rorg $ffe2
    bit $fff8
    jmp VisibleEnd
    org $0fe8
    rorg $ffe8
    bit $fff7
    jmp HUDDrawEntry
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

FastHUD
    lda chars+0
    sta hud+0
    lda chars+2
    sta hud+1
    lda chars+4
    sta hud+2
    lda chars+6
    sta hud+3
    rts
TitleText
    .byte 13,14,15,16,18,19,15,16
PromptText
    .byte 20,21,19,22,16,32,24,33
Banner
    .byte 20,21,17,24,32,30,30,30
BestText
    .byte 31,22,13,28,30,30,30,30
FinalMask
    .byte 238,37,128,0,132,87,128,0,228,119,128,0,132,85,128,0
    .byte 142,85,224,0
BestMask
    .byte 206,119,0,0,168,33,0,0,206,39,0,0,168,36,0,0
    .byte 206,39,0,0
HUDDrawEntry
    jsr DrawHUD
    lda mode
    cmp #1
    bne DrawNormalStatus
    lda blast
    beq HUDDrawDone
DrawNormalStatus
    jsr DrawStatus
HUDDrawDone
    jmp $ffd2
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
    sta $1b
    sta $1c
    lda mode
    cmp #1
    bne DirectScore
    lda blast
    bne DirectScore
    lda clock
    and #64
    beq LabelRaster
DirectScore
    jsr DirectHud0
    jsr DirectHud0
    jsr DirectHud1
    jsr DirectHud1
    jsr DirectHud1
    jsr DirectHud2
    jsr DirectHud2
    jsr DirectHud2
    jsr DirectHud3
    jsr DirectHud3
    jsr DirectHud3
    jsr DirectHud4
    jsr DirectHud4
    jmp HudClear
LabelRaster
    ldx #0
    jsr HudRaster
    jsr HudRaster
    ldx #4
    jsr HudRaster
    jsr HudRaster
    jsr HudRaster
    ldx #8
    jsr HudRaster
    jsr HudRaster
    jsr HudRaster
    ldx #12
    jsr HudRaster
    jsr HudRaster
    jsr HudRaster
    ldx #16
    jsr HudRaster
    jsr HudRaster
HudClear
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

DirectHud0
    sta $02
    ldx hud+0
    lda Pair0L,x
    sta $0e
    ldx hud+1
    lda Pair0R,x
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    ldx hud+2
    lda Pair0L,x
    sta $0e
    ldx hud+3
    lda Pair0R,x
    sta $0f
    rts
DirectHud1
    sta $02
    ldx hud+0
    lda Pair1L,x
    sta $0e
    ldx hud+1
    lda Pair1R,x
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    ldx hud+2
    lda Pair1L,x
    sta $0e
    ldx hud+3
    lda Pair1R,x
    sta $0f
    rts
DirectHud2
    sta $02
    ldx hud+0
    lda Pair2L,x
    sta $0e
    ldx hud+1
    lda Pair2R,x
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    ldx hud+2
    lda Pair2L,x
    sta $0e
    ldx hud+3
    lda Pair2R,x
    sta $0f
    rts
DirectHud3
    sta $02
    ldx hud+0
    lda Pair3L,x
    sta $0e
    ldx hud+1
    lda Pair3R,x
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    ldx hud+2
    lda Pair3L,x
    sta $0e
    ldx hud+3
    lda Pair3R,x
    sta $0f
    rts
DirectHud4
    sta $02
    ldx hud+0
    lda Pair4L,x
    sta $0e
    ldx hud+1
    lda Pair4R,x
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    ldx hud+2
    lda Pair4L,x
    sta $0e
    ldx hud+3
    lda Pair4R,x
    sta $0f
    rts
    align 256
Pair0L
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 78,68,78,78,74,78,78,78,78,78,64,64,68,78,68,78
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 174,164,174,174,170,174,174,174,174,174,160,160,164,174,164,174
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 14,4,14,14,10,14,14,14,14,14,0,0,4,14,4,14
    .byte 14,4,14,14,10,14,14,14,14,14,0,0,4,14,4,14
    .byte 78,68,78,78,74,78,78,78,78,78,64,64,68,78,68,78
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    .byte 78,68,78,78,74,78,78,78,78,78,64,64,68,78,68,78
    .byte 238,228,238,238,234,238,238,238,238,238,224,224,228,238,228,238
    align 256
Pair0R
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 114,34,114,114,82,114,114,114,114,114,2,2,34,114,34,114
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 117,37,117,117,85,117,117,117,117,117,5,5,37,117,37,117
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 112,32,112,112,80,112,112,112,112,112,0,0,32,112,32,112
    .byte 112,32,112,112,80,112,112,112,112,112,0,0,32,112,32,112
    .byte 114,34,114,114,82,114,114,114,114,114,2,2,34,114,34,114
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    .byte 114,34,114,114,82,114,114,114,114,114,2,2,34,114,34,114
    .byte 119,39,119,119,87,119,119,119,119,119,7,7,39,119,39,119
    align 256
Pair1L
    .byte 170,164,162,162,170,168,168,162,170,170,164,160,174,170,164,162
    .byte 74,68,66,66,74,72,72,66,74,74,68,64,78,74,68,66
    .byte 42,36,34,34,42,40,40,34,42,42,36,32,46,42,36,34
    .byte 42,36,34,34,42,40,40,34,42,42,36,32,46,42,36,34
    .byte 170,164,162,162,170,168,168,162,170,170,164,160,174,170,164,162
    .byte 138,132,130,130,138,136,136,130,138,138,132,128,142,138,132,130
    .byte 138,132,130,130,138,136,136,130,138,138,132,128,142,138,132,130
    .byte 42,36,34,34,42,40,40,34,42,42,36,32,46,42,36,34
    .byte 170,164,162,162,170,168,168,162,170,170,164,160,174,170,164,162
    .byte 170,164,162,162,170,168,168,162,170,170,164,160,174,170,164,162
    .byte 74,68,66,66,74,72,72,66,74,74,68,64,78,74,68,66
    .byte 10,4,2,2,10,8,8,2,10,10,4,0,14,10,4,2
    .byte 234,228,226,226,234,232,232,226,234,234,228,224,238,234,228,226
    .byte 170,164,162,162,170,168,168,162,170,170,164,160,174,170,164,162
    .byte 74,68,66,66,74,72,72,66,74,74,68,64,78,74,68,66
    .byte 42,36,34,34,42,40,40,34,42,42,36,32,46,42,36,34
    align 256
Pair1R
    .byte 85,37,69,69,85,21,21,69,85,85,37,5,117,85,37,69
    .byte 82,34,66,66,82,18,18,66,82,82,34,2,114,82,34,66
    .byte 84,36,68,68,84,20,20,68,84,84,36,4,116,84,36,68
    .byte 84,36,68,68,84,20,20,68,84,84,36,4,116,84,36,68
    .byte 85,37,69,69,85,21,21,69,85,85,37,5,117,85,37,69
    .byte 81,33,65,65,81,17,17,65,81,81,33,1,113,81,33,65
    .byte 81,33,65,65,81,17,17,65,81,81,33,1,113,81,33,65
    .byte 84,36,68,68,84,20,20,68,84,84,36,4,116,84,36,68
    .byte 85,37,69,69,85,21,21,69,85,85,37,5,117,85,37,69
    .byte 85,37,69,69,85,21,21,69,85,85,37,5,117,85,37,69
    .byte 82,34,66,66,82,18,18,66,82,82,34,2,114,82,34,66
    .byte 80,32,64,64,80,16,16,64,80,80,32,0,112,80,32,64
    .byte 87,39,71,71,87,23,23,71,87,87,39,7,119,87,39,71
    .byte 85,37,69,69,85,21,21,69,85,85,37,5,117,85,37,69
    .byte 82,34,66,66,82,18,18,66,82,82,34,2,114,82,34,66
    .byte 84,36,68,68,84,20,20,68,84,84,36,4,116,84,36,68
    align 256
Pair2L
    .byte 170,164,174,174,174,174,174,162,174,174,174,174,164,170,164,174
    .byte 74,68,78,78,78,78,78,66,78,78,78,78,68,74,68,78
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 42,36,46,46,46,46,46,34,46,46,46,46,36,42,36,46
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    .byte 74,68,78,78,78,78,78,66,78,78,78,78,68,74,68,78
    .byte 170,164,174,174,174,174,174,162,174,174,174,174,164,170,164,174
    .byte 74,68,78,78,78,78,78,66,78,78,78,78,68,74,68,78
    .byte 234,228,238,238,238,238,238,226,238,238,238,238,228,234,228,238
    align 256
Pair2R
    .byte 85,37,117,117,117,117,117,69,117,117,117,117,37,85,37,117
    .byte 82,34,114,114,114,114,114,66,114,114,114,114,34,82,34,114
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 84,36,116,116,116,116,116,68,116,116,116,116,36,84,36,116
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    .byte 82,34,114,114,114,114,114,66,114,114,114,114,34,82,34,114
    .byte 85,37,117,117,117,117,117,69,117,117,117,117,37,85,37,117
    .byte 82,34,114,114,114,114,114,66,114,114,114,114,34,82,34,114
    .byte 87,39,119,119,119,119,119,71,119,119,119,119,39,87,39,119
    align 256
Pair3L
    .byte 170,164,168,162,162,162,170,162,170,162,164,160,174,170,164,168
    .byte 74,68,72,66,66,66,74,66,74,66,68,64,78,74,68,72
    .byte 138,132,136,130,130,130,138,130,138,130,132,128,142,138,132,136
    .byte 42,36,40,34,34,34,42,34,42,34,36,32,46,42,36,40
    .byte 42,36,40,34,34,34,42,34,42,34,36,32,46,42,36,40
    .byte 42,36,40,34,34,34,42,34,42,34,36,32,46,42,36,40
    .byte 170,164,168,162,162,162,170,162,170,162,164,160,174,170,164,168
    .byte 42,36,40,34,34,34,42,34,42,34,36,32,46,42,36,40
    .byte 170,164,168,162,162,162,170,162,170,162,164,160,174,170,164,168
    .byte 42,36,40,34,34,34,42,34,42,34,36,32,46,42,36,40
    .byte 74,68,72,66,66,66,74,66,74,66,68,64,78,74,68,72
    .byte 10,4,8,2,2,2,10,2,10,2,4,0,14,10,4,8
    .byte 234,228,232,226,226,226,234,226,234,226,228,224,238,234,228,232
    .byte 170,164,168,162,162,162,170,162,170,162,164,160,174,170,164,168
    .byte 74,68,72,66,66,66,74,66,74,66,68,64,78,74,68,72
    .byte 138,132,136,130,130,130,138,130,138,130,132,128,142,138,132,136
    align 256
Pair3R
    .byte 85,37,21,69,69,69,85,69,85,69,37,5,117,85,37,21
    .byte 82,34,18,66,66,66,82,66,82,66,34,2,114,82,34,18
    .byte 81,33,17,65,65,65,81,65,81,65,33,1,113,81,33,17
    .byte 84,36,20,68,68,68,84,68,84,68,36,4,116,84,36,20
    .byte 84,36,20,68,68,68,84,68,84,68,36,4,116,84,36,20
    .byte 84,36,20,68,68,68,84,68,84,68,36,4,116,84,36,20
    .byte 85,37,21,69,69,69,85,69,85,69,37,5,117,85,37,21
    .byte 84,36,20,68,68,68,84,68,84,68,36,4,116,84,36,20
    .byte 85,37,21,69,69,69,85,69,85,69,37,5,117,85,37,21
    .byte 84,36,20,68,68,68,84,68,84,68,36,4,116,84,36,20
    .byte 82,34,18,66,66,66,82,66,82,66,34,2,114,82,34,18
    .byte 80,32,16,64,64,64,80,64,80,64,32,0,112,80,32,16
    .byte 87,39,23,71,71,71,87,71,87,71,39,7,119,87,39,23
    .byte 85,37,21,69,69,69,85,69,85,69,37,5,117,85,37,21
    .byte 82,34,18,66,66,66,82,66,82,66,34,2,114,82,34,18
    .byte 81,33,17,65,65,65,81,65,81,65,33,1,113,81,33,17
    align 256
Pair4L
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 78,68,78,78,66,78,78,66,78,78,64,64,68,78,68,78
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 46,36,46,46,34,46,46,34,46,46,32,32,36,46,36,46
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 46,36,46,46,34,46,46,34,46,46,32,32,36,46,36,46
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 14,4,14,14,2,14,14,2,14,14,0,0,4,14,4,14
    .byte 14,4,14,14,2,14,14,2,14,14,0,0,4,14,4,14
    .byte 78,68,78,78,66,78,78,66,78,78,64,64,68,78,68,78
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    .byte 78,68,78,78,66,78,78,66,78,78,64,64,68,78,68,78
    .byte 238,228,238,238,226,238,238,226,238,238,224,224,228,238,228,238
    align 256
Pair4R
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 114,34,114,114,66,114,114,66,114,114,2,2,34,114,34,114
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 116,36,116,116,68,116,116,68,116,116,4,4,36,116,36,116
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 116,36,116,116,68,116,116,68,116,116,4,4,36,116,36,116
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 112,32,112,112,64,112,112,64,112,112,0,0,32,112,32,112
    .byte 112,32,112,112,64,112,112,64,112,112,0,0,32,112,32,112
    .byte 114,34,114,114,66,114,114,66,114,114,2,2,34,114,34,114
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    .byte 114,34,114,114,66,114,114,66,114,114,2,2,34,114,34,114
    .byte 119,39,119,119,71,119,119,71,119,119,7,7,39,119,39,119
    align 32
LifePF1
    .byte 64,64,64,64,112,69,71,71,66,112,69,71,71,66,112,69
    .byte 71,71,66,112
    align 32
LifePF2
    .byte 0,0,0,0,0,0,0,0,0,0,10,14,14,4,0,170
    .byte 238,238,68,0
    align 32
CargoPF1
    .byte 119,85,85,119,0,119,117,117,119,0,119,119,119,119,0,119
    .byte 119,119,119,0,119,119,119,119,0
    align 32
CargoPF2
    .byte 238,170,170,238,0,238,170,170,238,0,238,170,170,238,0,238
    .byte 174,174,238,0,238,238,238,238,0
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
    org $1fcc
    rorg $ffcc
    bit $fff9
    jmp PrepareArenaEntry
    org $1fd2
    rorg $ffd2
    bit $fff8
    rts
    org $1fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $1fdc
    rorg $ffdc
    bit $fff9
    jmp Presentation
    org $1fe2
    rorg $ffe2
    bit $fff8
    jmp VisibleEnd
    org $1fe8
    rorg $ffe8
    bit $fff7
    jmp HUDDrawEntry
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
    lda mode
    cmp #2
    beq TitleVBlank
    cmp #1
    bne ArenaVBlank
    lda blast
    bne BlastVBlank
    lda #38
    bne SetVBlank
BlastVBlank
    lda #38
    bne SetVBlank
ArenaVBlank
    lda #38
    bne SetVBlank
TitleVBlank
    lda #43
SetVBlank
    sta $296
    lda #0
    sta $0d
    sta $0e
    sta $0f
    sta $1b
    sta $1c
    jsr $ffc6
    lda mode
    cmp #2
    bne CheckResultScreen
    jmp WaitVB
CheckResultScreen
    cmp #1
    bne PrepareArena
    lda blast
    bne PrepareArena
    jmp WaitVB
PrepareArena
    jsr $ffcc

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
    lda #0
    sta renderRow
    sec
    sbc moveY
    tay
Band
    ; Exact logical contact markers remain independent of fine-X glyphs.
    sta $02
    lda (humanPtr),y
    sta $1b
    iny
    lda #0
    sta $0d
    sta $0e
    sta $0f
    sta $1c
    ldx renderRow
    lda rivalMasks,x
    SETMASK
    jsr StripHeadMarker
    ; Decode four base-9 pair indices (seven low bits) and PF0-right state.
    sta $02
    lda (humanPtr),y
    sta $1b
    iny
    lda #0
    sta $0a
    sta $0e
    sta $0f
    ldx renderRow
    lda rowCode0,x
    and #$7f
    sta pfIndex1
    lda rowCode1,x
    and #$7f
    sta pfIndex2
    lda rowCode2,x
    and #$7f
    sta pfIndex4
    lda rowCode3,x
    sta pfIndex5
    lda AccentLo,x
    sta wallmask
    lda AccentHi,x
    sta showplayer
    sta $02
    lda (humanPtr),y
    sta $1b
    iny
    ldx renderRow
    lda StockColors,x
    sta who
    lda #0
    cpx cashRow
    bne CashFlag
    lda #255
CashFlag
    sta cashMask
    lda rowCode2,x
    asl
    lda #0
    rol
    sta item
    lda rowCode1,x
    asl
    lda item
    rol
    sta item
    lda rowCode0,x
    asl
    lda item
    rol
    sta pfIndex3
    sta $02
    lda (humanPtr),y
    sta $1b
    iny
    ldx pfIndex1
    lda HeadGlyphL,x
    sta hud
    ldx pfIndex2
    lda HeadGlyphR,x
    sta hud+1
    ldx pfIndex3
    lda HeadGlyphG,x
    sta hud+2
    ldx pfIndex4
    lda HeadGlyphL,x
    sta hud+3
    ldx pfIndex5
    lda HeadGlyphR,x
    sta cartPtr
    lda #0
    sta cartPtr+1
    ldx #$a8
    jmp (wallmask)
AccentContinuation
    ; Template has already issued WSYNC; this line starts at cycle 3.
    lda #0
    sta $0d
    lda #$a8
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    lda hud+1
    sta $0f
    lda hud+2
    sta $0d
    lda hud+3
    sta $0e
    lda cartPtr
    sta $0f
    lda #0
    sta $0d
    lda cartPtr+1
    bne AccentCartDone
    inc cartPtr+1
    jmp AfterHead
AccentCartDone
    jmp AfterBasket
AfterHead
    sta $02
    lda #$a8
    sta $08
    ldx pfIndex1
    lda ShoulderGlyphL,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    ldx pfIndex2
    lda ShoulderGlyphR,x
    sta $0f
    ldx pfIndex3
    lda ShoulderGlyphG,x
    sta $0d
    ldx pfIndex4
    lda ShoulderGlyphL,x
    sta $0e
    ldx pfIndex5
    lda ShoulderGlyphR,x
    sta $0f
    lda #0
    sta $0d
    iny
    sta $02
    lda #$a8
    sta $08
    ldx pfIndex1
    lda ShoulderGlyphL,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    ldx pfIndex2
    lda ShoulderGlyphR,x
    sta $0f
    ldx pfIndex3
    lda ShoulderGlyphG,x
    sta $0d
    ldx pfIndex4
    lda ShoulderGlyphL,x
    sta $0e
    ldx pfIndex5
    lda ShoulderGlyphR,x
    sta $0f
    lda #0
    sta $0d
    iny
    sta $02
    ; A is zero from preceding torso line. Clear stale PF before staging cart.
    sta $0e
    sta $0f
    lda (humanPtr),y
    sta $1b
    iny
    ; X still holds pfIndex5 from the previous art line.
    lda BasketGlyphR,x
    sta cartPtr
    ldx pfIndex1
    lda BasketGlyphL,x
    sta hud
    ldx pfIndex2
    lda BasketGlyphR,x
    sta hud+1
    ldx pfIndex3
    lda BasketGlyphG,x
    sta hud+2
    ldx pfIndex4
    lda BasketGlyphL,x
    sta hud+3
    ldx #$a8
    jmp (wallmask)
AfterBasket
    sta $02
    lda #$ac
    sta $08
    ldx pfIndex1
    lda ShoulderGlyphL,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    ldx pfIndex2
    lda ShoulderGlyphR,x
    sta $0f
    ldx pfIndex3
    lda ShoulderGlyphG,x
    sta $0d
    ldx pfIndex4
    lda ShoulderGlyphL,x
    sta $0e
    ldx pfIndex5
    lda ShoulderGlyphR,x
    sta $0f
    lda #0
    sta $0d
    iny
    sta $02
    lda #$a8
    sta $08
    ldx pfIndex1
    lda WheelGlyphL,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    ldx pfIndex2
    lda WheelGlyphR,x
    sta $0f
    ldx pfIndex3
    lda WheelGlyphG,x
    sta $0d
    ldx pfIndex4
    lda WheelGlyphL,x
    sta $0e
    ldx pfIndex5
    lda WheelGlyphR,x
    sta $0f
    lda #0
    sta $0d
    iny
    sta $02
    lda #$a8
    sta $08
    ldx pfIndex1
    lda WheelGlyphL,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    ldx pfIndex2
    lda WheelGlyphR,x
    sta $0f
    ldx pfIndex3
    lda WheelGlyphG,x
    sta $0d
    ldx pfIndex4
    lda WheelGlyphL,x
    sta $0e
    ldx pfIndex5
    lda WheelGlyphR,x
    sta $0f
    lda #0
    sta $0d
    iny
    ; Stock flags precomputed during VBLANK, never modify live inventory.
    sta $02
    lda (humanPtr),y
    sta $1b
    iny
    ldx renderRow
    txa
    and #1
    bne OddStock
    lda stockFlags
    and #3
    sta item
    lsr stockFlags
    lsr stockFlags
    txa
    asl
    asl
    ora item
    tax
    jmp StockReady
OddStock
    cpx #7
    bne NormalOdd
    lda #$2e
    sta $07
    lda #5
    sta $05
    lda #255
    sta cashMask
    sta $11
NormalOdd
    txa
    asl
    asl
    tax
StockReady
    lda StockLeft,x
    sta left
    lda StockRight,x
    sta right
    sta $02
    lda who
    sta $08
    ldx left
    lda StockTopPF1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    lda #126
    and cashMask
    sta $1c
    lda StockTopPF2,x
    sta $0f
    ldx right
    lda StockTopPF1,x
    sta $0e
    lda StockTopPF2,x
    sta $0f
    iny
    sta $02
    lda who
    sta $08
    ldx left
    lda StockTopPF1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    lda #126
    and cashMask
    sta $1c
    lda StockTopPF2,x
    sta $0f
    ldx right
    lda StockTopPF1,x
    sta $0e
    lda StockTopPF2,x
    sta $0f
    iny
    sta $02
    lda who
    sta $08
    ldx left
    lda StockMidPF1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    lda #66
    and cashMask
    sta $1c
    lda StockMidPF2,x
    sta $0f
    ldx right
    lda StockMidPF1,x
    sta $0e
    lda StockMidPF2,x
    sta $0f
    iny
    sta $02
    lda who
    sta $08
    ldx left
    lda StockMidPF1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    lda #90
    and cashMask
    sta $1c
    lda StockMidPF2,x
    sta $0f
    ldx right
    lda StockMidPF1,x
    sta $0e
    lda StockMidPF2,x
    sta $0f
    iny
    sta $02
    lda who
    sta $08
    ldx left
    lda StockBottomPF1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    lda #66
    and cashMask
    sta $1c
    lda StockBottomPF2,x
    sta $0f
    ldx right
    lda StockBottomPF1,x
    sta $0e
    lda StockBottomPF2,x
    sta $0f
    iny
    inc renderRow
    sta $02
    lda who
    sta $08
    ldx left
    lda StockBottomPF1,x
    sta $0e
    lda (humanPtr),y
    sta $1b
    lda #126
    and cashMask
    sta $1c
    lda StockBottomPF2,x
    sta $0f
    ldx right
    lda StockBottomPF1,x
    sta $0e
    lda StockBottomPF2,x
    sta $0f
    iny
    jmp BandTail
BandTail
    lda renderRow
    cmp #8
    bne MoreBands
    jmp VisibleEnd
MoreBands
    jmp Band

    MAC STRIP
{1}
    sta $02
    IF {3} = 0
    lda who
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
    lda #{4}
    and cashMask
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
    IF {4} = $7f
    jmp BandTail
    ELSE
    rts
    ENDIF
    ENDM
    STRIP StripHeadMarker,HeadPF,$ff,0

    align 16
AccentLo
    .byte <Accent0,<Accent1,<Accent2,<Accent3,<Accent4,<Accent5,<Accent6,<Accent7
AccentHi
    .byte >Accent0,>Accent1,>Accent2,>Accent3,>Accent4,>Accent5,>Accent6,>Accent7
Accent0
    sta $02
    lda #0
    sta $0d
    lda #$3e
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    lda hud+1
    sta $0f
    lda hud+2
    sta $0d
    nop
    stx $08
    lda hud+3
    sta $0e
    bit $80
    nop
    lda #$3e
    sta $08
    lda cartPtr
    sta $0f
    sta $02
    jmp AccentContinuation
Accent1
    sta $02
    lda #0
    sta $0d
    lda #$3e
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    bit $80
    stx $08
    lda hud+1
    sta $0f
    lda #$3e
    sta $08
    lda hud+2
    sta $0d
    lda hud+3
    sta $0e
    lda cartPtr
    sta $0f
    stx $08
    nop
    lda #$3e
    sta $08
    sta $02
    jmp AccentContinuation
Accent2
    sta $02
    lda #0
    sta $0d
    lda #$3e
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    lda hud+1
    sta $0f
    lda hud+2
    sta $0d
    lda hud+3
    sta $0e
    lda cartPtr
    sta $0f
    sta $02
    jmp AccentContinuation
Accent3
    sta $02
    lda #0
    sta $0d
    lda #$3e
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    lda hud+1
    sta $0f
    stx $08
    lda #$3e
    sta $08
    lda hud+2
    sta $0d
    lda hud+3
    sta $0e
    stx $08
    lda cartPtr
    sta $0f
    lda #$3e
    sta $08
    stx $08
    sta $02
    jmp AccentContinuation
Accent4
    sta $02
    lda #0
    sta $0d
    lda #$3e
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    lda hud+1
    sta $0f
    lda hud+2
    sta $0d
    stx $08
    lda #$3e
    sta $08
    lda hud+3
    sta $0e
    lda cartPtr
    sta $0f
    stx $08
    lda #$3e
    sta $08
    sta $02
    jmp AccentContinuation
Accent5
    sta $02
    lda #0
    sta $0d
    lda #$3e
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    lda hud+1
    sta $0f
    stx $08
    lda hud+2
    sta $0d
    lda #$3e
    sta $08
    lda hud+3
    sta $0e
    lda cartPtr
    sta $0f
    stx $08
    lda #$3e
    sta $08
    sta $02
    jmp AccentContinuation
Accent6
    sta $02
    lda #0
    sta $0d
    lda #$3e
    sta $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    lda hud+1
    sta $0f
    lda hud+2
    sta $0d
    lda hud+3
    sta $0e
    lda cartPtr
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
    stx $08
    sta $02
    jmp AccentContinuation
Accent7
    sta $02
    lda #0
    sta $0d
    stx $08
    lda hud
    sta $0e
    lda (humanPtr),y
    sta $1b
    iny
    nop
    nop
    lda #$3e
    sta $08
    lda hud+1
    sta $0f
    lda hud+2
    sta $0d
    lda hud+3
    sta $0e
    lda cartPtr
    sta $0f
    bit $80
    nop
    nop
    nop
    nop
    stx $08
    sta $02
    jmp AccentContinuation

VisibleEnd
    lda #2
    sta $01
    lda #36
    sta $296
    lda mode
    cmp #2
    beq EndTimerDone
    lda #34
    sta $296
EndTimerDone
    jsr $ffc0
WaitOS
    lda $284
    bne WaitOS
    sta $02
    jmp Frame

    align 16
HeadPF1
    .byte 0,128,8,136,0,128,8,136,0,128,8,136,0,128,8,136
    align 16
HeadPF2
    .byte 0,0,0,0,1,1,1,1,16,16,16,16,17,17,17,17
    align 32
StockTopPF1
    .byte 0,32,15,15,0,0,15,15,0,64,15,15,0,0,240,240
    .byte 240,240,0,0,0,7,255,255,15,15,15,15,0,5,0,0
    align 32
StockTopPF2
    .byte 240,240,15,15,0,4,0,0,15,15,15,15,0,12,96,96
    .byte 0,96,15,15,0,0,240,240,0,96,0,0,240,240,240,240
    align 32
StockMidPF1
    .byte 0,32,15,15,0,0,15,15,0,224,15,15,0,0,240,240
    .byte 240,240,0,0,0,5,255,255,15,15,15,15,0,7,0,0
    align 32
StockMidPF2
    .byte 240,240,15,15,0,14,0,0,15,15,15,15,0,6,240,240
    .byte 0,240,15,15,0,0,240,240,0,96,0,0,240,240,240,240
    align 32
StockBottomPF1
    .byte 0,112,15,15,0,0,15,15,0,112,15,15,0,0,240,240
    .byte 240,240,0,0,0,2,255,255,15,15,15,15,0,5,0,0
    align 32
StockBottomPF2
    .byte 240,240,15,15,0,14,0,0,15,15,15,15,0,3,144,144
    .byte 0,144,15,15,0,0,240,240,0,240,0,0,240,240,240,240
StockLeft
    .byte 0,1,0,1,2,3,2,3,4,5,4,5,6,7,6,7
    .byte 8,9,8,9,10,11,10,11,12,13,12,13,14,15,14,15
StockRight
    .byte 16,16,17,17,18,18,19,19,20,20,21,21,22,22,23,23
    .byte 24,24,25,25,26,26,27,27,28,28,29,29,30,30,31,31
    align 256
HeadGlyphL
    .byte 0,128,64,32,16,0,0,0,240,8,136,72,40,24,8,8
    .byte 8,248,4,132,68,36,20,4,4,4,244,2,130,66,34,18
    .byte 2,2,2,242,1,129,65,33,17,1,1,1,241,0,128,64
    .byte 32,16,0,0,0,240,0,128,64,32,16,0,0,0,240,0
    .byte 128,64,32,16,0,0,0,240,15,143,79,47,31,15,15,15
    .byte 255
HeadGlyphR
    .byte 0,1,2,4,8,0,0,0,15,16,17,18,20,24,16,16
    .byte 16,31,32,33,34,36,40,32,32,32,47,64,65,66,68,72
    .byte 64,64,64,79,128,129,130,132,136,128,128,128,143,0,1,2
    .byte 4,8,0,0,0,15,0,1,2,4,8,0,0,0,15,0
    .byte 1,2,4,8,0,0,0,15,240,241,242,244,248,240,240,240
    .byte 255
ShoulderGlyphL
    .byte 0,224,112,48,16,0,128,192,240,14,238,126,62,30,14,142
    .byte 206,254,7,231,119,55,23,7,135,199,247,3,227,115,51,19
    .byte 3,131,195,243,1,225,113,49,17,1,129,193,241,0,224,112
    .byte 48,16,0,128,192,240,8,232,120,56,24,8,136,200,248,12
    .byte 236,124,60,28,12,140,204,252,15,239,127,63,31,15,143,207
    .byte 255
    align 256
ShoulderGlyphR
    .byte 0,7,14,12,8,0,1,3,15,112,119,126,124,120,112,113
    .byte 115,127,224,231,238,236,232,224,225,227,239,192,199,206,204,200
    .byte 192,193,195,207,128,135,142,140,136,128,129,131,143,0,7,14
    .byte 12,8,0,1,3,15,16,23,30,28,24,16,17,19,31,48
    .byte 55,62,60,56,48,49,51,63,240,247,254,252,248,240,241,243
    .byte 255
BasketGlyphL
    .byte 0,176,80,32,16,128,192,96,240,11,187,91,43,27,139,203
    .byte 107,251,5,181,85,37,21,133,197,101,245,2,178,82,34,18
    .byte 130,194,98,242,1,177,81,33,17,129,193,97,241,8,184,88
    .byte 40,24,136,200,104,248,12,188,92,44,28,140,204,108,252,6
    .byte 182,86,38,22,134,198,102,246,15,191,95,47,31,143,207,111
    .byte 255
BasketGlyphR
    .byte 0,13,10,4,8,1,3,6,15,208,221,218,212,216,209,211
    .byte 214,223,160,173,170,164,168,161,163,166,175,64,77,74,68,72
    .byte 65,67,70,79,128,141,138,132,136,129,131,134,143,16,29,26
    .byte 20,24,17,19,22,31,48,61,58,52,56,49,51,54,63,96
    .byte 109,106,100,104,97,99,102,111,240,253,250,244,248,241,243,246
    .byte 255
    align 256
WheelGlyphL
    .byte 0,80,32,16,0,128,64,160,240,5,85,37,21,5,133,69
    .byte 165,245,2,82,34,18,2,130,66,162,242,1,81,33,17,1
    .byte 129,65,161,241,0,80,32,16,0,128,64,160,240,8,88,40
    .byte 24,8,136,72,168,248,4,84,36,20,4,132,68,164,244,10
    .byte 90,42,26,10,138,74,170,250,15,95,47,31,15,143,79,175
    .byte 255
WheelGlyphR
    .byte 0,10,4,8,0,1,2,5,15,160,170,164,168,160,161,162
    .byte 165,175,64,74,68,72,64,65,66,69,79,128,138,132,136,128
    .byte 129,130,133,143,0,10,4,8,0,1,2,5,15,16,26,20
    .byte 24,16,17,18,21,31,32,42,36,40,32,33,34,37,47,80
    .byte 90,84,88,80,81,82,85,95,240,250,244,248,240,241,242,245
    .byte 255
    align 8
HeadGlyphG
    .byte 0,16,32,64,128,0,0,0
    align 8
ShoulderGlyphG
    .byte 0,112,224,192,128,0,16,48
    align 8
BasketGlyphG
    .byte 0,208,160,64,128,16,48,96
    align 8
WheelGlyphG
    .byte 0,160,64,128,0,16,32,80
StockColors
    .byte 42,168,42,168,42,168,42,14
Walls
    .byte 24,70,0,178,36,38,128,129
    align 256
PlayerWalkA
    .byte 96,96,96,32,96,120,79,73,73,79,80,85,144,144,0,0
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
PlayerWalkB
    .byte 96,96,96,32,96,120,79,73,73,79,64,101,96,64,0,0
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
PlayerBurstA
    .byte 97,100,106,47,102,127,69,73,66,72,84,81,144,144,0,0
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
PlayerBurstB
    .byte 104,96,97,36,96,114,72,64,68,64,81,80,144,144,0,0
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
    org $2fcc
    rorg $ffcc
    bit $fff9
    jmp PrepareArenaEntry
    org $2fd2
    rorg $ffd2
    bit $fff8
    rts
    org $2fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $2fdc
    rorg $ffdc
    bit $fff9
    jmp Presentation
    org $2fe2
    rorg $ffe2
    bit $fff8
    jmp VisibleEnd
    org $2fe8
    rorg $ffe8
    bit $fff7
    jmp HUDDrawEntry
    org $2ffc
    rorg $fffc
    .word $ffb0,$ffb0
    seg PresentationBank
    org $3000
    rorg $f000
Presentation
    lda #0
    sta $1b
    sta $1c
    sta $0a
    ldx #0
    lda mode
    cmp #2
    beq PresentationRows
    ldx #96
PresentationRows
    ldy #2
PresentationLine
    sta $02
    lda ScreenColor,x
    sta $08
    lda ScreenL0,x
    sta $0d
    lda ScreenL1,x
    sta $0e
    lda ScreenL2,x
    sta $0f
    nop
    nop
    nop
    lda ScreenR0,x
    sta $0d
    lda ScreenR1,x
    sta $0e
    lda ScreenR2,x
    sta $0f
    dey
    bne PresentationLine
    inx
    cpx #96
    beq PresentationDone
    cpx #187
    bne PresentationRows
PresentationDone
    lda #0
    sta $0d
    sta $0e
    sta $0f
    jmp $ffe2
    align 256
ScreenColor
    .byte 138,138,168,138,138,62,62,62,138,138,138,46,46,46,46,46
    .byte 46,46,46,46,46,46,46,46,46,138,138,138,138,14,14,14
    .byte 14,14,138,138,138,46,46,46,46,46,46,46,46,46,46,46
    .byte 46,46,46,138,138,138,138,138,62,62,62,62,62,62,62,62
    .byte 62,62,62,62,138,138,62,62,62,138,138,138,138,138,138,14
    .byte 14,14,14,14,138,138,206,206,206,206,206,138,168,138,138,138
    .byte 138,138,138,70,70,138,138,138,138,138,138,138,138,70,70,70
    .byte 70,70,70,70,70,70,70,70,70,70,70,138,138,138,138,138
    .byte 138,138,138,70,70,70,70,70,70,70,70,70,70,70,70,70
    .byte 70,138,138,138,138,138,138,138,140,138,138,138,138,138,138,138
    .byte 14,14,14,14,14,138,138,138,138,138,138,138,138,206,206,206
    .byte 206,206,138,138,138,138,138,138,70,138,138
    align 256
ScreenL0
    .byte 0,0,192,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,192,0,0,0
    .byte 0,0,0,192,192,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,192,0,0
    align 256
ScreenL1
    .byte 0,0,255,0,0,51,51,51,0,0,0,7,7,8,8,8
    .byte 8,7,7,0,0,0,0,15,15,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,121,121,69,69,69,69,69,69,69,69,69
    .byte 69,121,121,0,0,0,0,0,15,15,1,1,1,1,1,1
    .byte 1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,59
    .byte 33,57,33,35,0,0,3,2,3,0,3,0,255,0,0,0
    .byte 0,0,0,255,255,0,0,0,0,0,0,0,0,7,7,8
    .byte 8,8,8,11,11,8,8,8,8,7,7,0,0,0,0,0
    .byte 0,0,0,7,7,8,8,8,8,8,8,8,8,8,8,7
    .byte 7,0,0,0,0,0,0,0,15,0,0,0,0,0,0,0
    .byte 59,33,57,33,35,0,0,0,0,0,0,0,0,3,2,3
    .byte 2,2,0,0,0,0,0,0,255,0,0
    align 256
ScreenL2
    .byte 0,0,255,0,0,204,204,204,0,0,0,69,69,68,68,68
    .byte 68,124,124,69,69,69,69,68,68,0,0,0,0,144,144,128
    .byte 128,128,0,0,0,199,199,40,40,40,40,39,39,34,34,36
    .byte 36,200,200,0,0,0,0,0,0,254,255,141,141,141,141,141
    .byte 141,13,253,249,0,0,56,56,56,0,0,0,0,0,0,221
    .byte 84,204,84,213,0,0,157,72,201,73,73,0,255,0,0,0
    .byte 0,0,0,255,255,0,0,0,0,0,0,0,0,56,56,69
    .byte 69,68,68,125,125,69,69,69,69,69,69,0,0,0,0,0
    .byte 0,0,0,68,68,69,69,69,69,69,69,69,69,41,41,16
    .byte 16,0,0,0,0,0,0,0,255,0,0,0,0,0,0,0
    .byte 221,84,204,84,213,0,0,0,0,0,0,0,0,221,133,156
    .byte 133,157,0,0,0,0,0,0,255,0,0
    align 256
ScreenR0
    .byte 0,0,240,0,0,192,192,192,0,0,0,224,224,16,16,16
    .byte 16,16,16,16,16,16,16,224,224,0,0,0,0,128,144,160
    .byte 192,128,0,0,0,144,144,160,160,160,160,160,160,160,160,160
    .byte 160,144,144,0,0,0,0,0,0,240,240,0,0,0,0,0
    .byte 0,0,240,240,0,0,0,0,0,0,0,0,0,0,0,16
    .byte 0,16,0,16,0,0,192,80,208,80,80,0,240,0,0,0
    .byte 0,0,0,240,240,0,0,0,0,0,0,0,0,16,16,176
    .byte 176,80,80,80,80,16,16,16,16,16,16,0,0,0,0,0
    .byte 0,0,0,240,240,16,16,16,16,240,240,16,16,16,16,240
    .byte 240,0,0,0,0,0,0,0,240,0,0,0,0,0,0,0
    .byte 16,0,16,0,16,0,0,0,0,0,0,0,0,208,64,192
    .byte 64,64,0,0,0,0,0,0,240,0,0
    align 256
ScreenR1
    .byte 0,0,255,0,0,51,51,51,0,0,0,60,60,162,162,162
    .byte 162,188,188,160,160,160,160,32,32,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,225,225,17,17,17,17,225,225,1,1,0
    .byte 0,1,1,0,0,0,0,0,0,255,255,65,65,65,65,65
    .byte 65,0,254,254,0,0,28,28,28,0,0,0,0,0,0,59
    .byte 18,18,18,19,0,0,184,144,16,144,144,0,255,0,0,0
    .byte 0,0,0,255,255,0,0,0,0,0,0,0,0,190,190,160
    .byte 160,160,160,188,188,160,160,160,160,190,190,0,0,0,0,0
    .byte 0,0,0,188,188,34,34,34,34,60,60,40,40,36,36,162
    .byte 162,0,0,0,0,0,0,0,255,0,0,0,0,0,0,0
    .byte 59,18,18,18,19,0,0,0,0,0,0,0,0,168,168,40
    .byte 144,144,0,0,0,0,0,0,255,0,0
    align 256
ScreenR2
    .byte 0,0,63,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1
    .byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1
    .byte 1,1,1,1,0,0,0,0,0,0,0,0,63,0,0,0
    .byte 0,0,0,63,63,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,63,0,0

PrepareArenaEntry
    ; four row-code arrays use 32 bytes. rowCode3 is dead game-logic scratch.
    ldx #7
InitRowCodes
    lda WallCode0,x
    sta rowCode0,x
    lda WallCode1,x
    sta rowCode1,x
    lda WallCode2,x
    sta rowCode2,x
    lda WallCode3,x
    sta rowCode3,x
    lda #0
    sta rivalMasks,x
    dex
    bpl InitRowCodes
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
    tya
    sta who
    ; PF detail X uses 2-clock intermediate values, quantized to 4 clocks.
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
    lsr
    lsr
    tay
    stx showplayer
    ldx who
    clc
    lda Contribution0,y
    adc rowCode0,x
    sta rowCode0,x
    clc
    lda Contribution1,y
    adc rowCode1,x
    sta rowCode1,x
    clc
    lda Contribution2,y
    adc rowCode2,x
    sta rowCode2,x
    clc
    lda Contribution3,y
    adc rowCode3,x
    sta rowCode3,x
    ldx showplayer
    dex
    beq PrepRivalsDone
    jmp PrepRivals
PrepRivalsDone
    lda #0
    sta stockFlags
    lda owners+7
    cmp #255
    rol stockFlags
    lda owners+6
    cmp #255
    rol stockFlags
    lda owners+5
    cmp #255
    rol stockFlags
    lda owners+4
    cmp #255
    rol stockFlags
    lda owners+3
    cmp #255
    rol stockFlags
    lda owners+2
    cmp #255
    rol stockFlags
    lda owners+1
    cmp #255
    rol stockFlags
    lda owners+0
    cmp #255
    rol stockFlags
    lda #255
    sta cashRow
    lda moneylife
    beq NoMoneyPrep
    lda money
    lsr
    lsr
    lsr
    sta cashRow
    lda money
    and #7
    tay
    lda Bits,y
    sta cashMask
NoMoneyPrep
    ; One double-width P0 contains independent human and cart nibbles.
    ; P1 is reserved for the green banknote in this kernel.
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
    lda moneylife
    beq NoCashPosition
    lda money
    and #7
    tax
    lda XPos,x
    clc
    adc #4
    ldx #1
    jsr Position
NoCashPosition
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
    lda #$ce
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
    jmp $ffd2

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
XPos
    .byte 16,32,48,64,96,112,128,144
YPos
    .byte 7,29,51,73,95,117,139,161
XSteps
    .byte 0,2,4,6,8,10,12,14
YSteps
    .byte 0,3,6,8,11,14,16,19
Bits
    .byte 1,2,4,8,16,32,64,128
WallCode0
    .byte 0,72,0,72,0,72,0,8
WallCode1
    .byte 72,8,0,0,8,8,0,0
WallCode2
    .byte 8,0,0,80,72,72,0,0
WallCode3
    .byte 0,8,0,72,0,0,72,72
    align 64
Contribution0
    .byte 0,5,6,7,1,47,57,67,9,18,27,36,0,0,0,0
    .byte 0,128,0,128,128,0,128,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0
    align 64
Contribution1
    .byte 0,0,0,0,0,0,0,0,0,5,6,7,1,47,57,67
    .byte 9,18,155,164,0,128,128,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0
    align 64
Contribution2
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,128,128,128,0,5,6,135,1,47,57,67,9,18,27,36
    .byte 0,0,0,0,0,0,0,0
    align 64
Contribution3
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,5,6,7
    .byte 1,47,57,67,9,18,27,36
PresentationEnd = *
    IF PresentationEnd > $ffb0
    ERR
    ENDIF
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
    org $3fcc
    rorg $ffcc
    bit $fff9
    jmp PrepareArenaEntry
    org $3fd2
    rorg $ffd2
    bit $fff8
    rts
    org $3fd6
    rorg $ffd6
    bit $fff8
    jmp Frame
    org $3fdc
    rorg $ffdc
    bit $fff9
    jmp Presentation
    org $3fe2
    rorg $ffe2
    bit $fff8
    jmp VisibleEnd
    org $3fe8
    rorg $ffe8
    bit $fff7
    jmp HUDDrawEntry
    org $3ffc
    rorg $fffc
    .word $ffb0,$ffb0
