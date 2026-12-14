    processor 6502
    seg.u RAM
    org $80
px ds 1
py ds 1
r1x ds 1
r1y ds 1
r2x ds 1
r2y ds 1
r1dir ds 1
r2dir ds 1
face ds 1
lives ds 1
grace ds 1
clock ds 1
next0 ds 1
next1 ds 1
oldpx ds 1
oldpy ds 1
switchY ds 1
routePhase ds 1
lowerPos ds 1
n1 ds 1
n2 ds 1
cargo1 ds 1
cargo2 ds 1
paid1 ds 1
paid2 ds 1
goal1 ds 1
goal2 ds 1
owner ds 4
moveActive ds 1
ptr ds 2
scratch ds 1
pick1 ds 1
pick2 ds 1
contention ds 1
moves1 ds 1
moves2 ds 1
dest1 ds 1
dest2 ds 1
pairid ds 1
oldr1x ds 1
oldr1y ds 1
oldr2x ds 1
oldr2y ds 1
pose ds 1
score ds 1
cashRng = score
pcargo ds 1
ppaid ds 1
ppick ds 1
lost ds 1
event ds 1
audioTime ds 1
hud0 ds 5
hud1 ds 5
hudload ds 5
hudlife ds 5
mode ds 1
temp ds 1
moneyTaken ds 1
timerFault ds 1
minTimer ds 1
fatalAge ds 1
p0ptr ds 2
p1ptr ds 2
p2ptr ds 2
pfL ds 2
pfR ds 2
pf2ptr ds 2
scoreBCD ds 3
scoreSign ds 1
scoreDelta ds 1
scoreWant ds 1
stage = scoreWant
glyph ds 8
audioEvent ds 1
playerColor ds 1
hudColor ds 1
hudCueTop ds 1
hudCueBottom ds 1
recordBCD ds 3
recordFlag ds 1
fatalbuf = p0ptr
dx = p0ptr
dy = p0ptr+1
collisionActor = p1ptr
collisionPtr = p2ptr
bitmask = p1ptr+1
endX = pfL
endY = pfL+1
stepX = pfR
stepY = pfR+1
    seg CODE
    org $f000
    jmp LogicEntry
    jmp Init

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
    ldy clock
    lda #0
    ldx #27
ClearGame
    sta $80,x
    sta $9c,x
    sta $b8,x
    sta $d4,x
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
    sta $1a
    tya
    eor #$a7
    bne SeedReady
    lda #$a7
SeedReady
    sta cashRng
    lda #24
    sta moneyTaken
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
    bmi ResultAdvance
    jmp ResetGame
ResultAdvance
    inc fatalAge
    lda fatalAge
    cmp #168
    bcc DeadWait
    lda #48
    sta fatalAge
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
    jsr CashTick
    lda clock
    bne StageReady
    lda stage
    cmp #2
    bcs StageReady
    inc stage
StageReady
    lda stage
    cmp #2
    bcs FullSpeed
    tax
    lda clock
    and SpeedMask,x
    beq NoRivalStep
FullSpeed
    jsr Rivals
NoRivalStep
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
    jsr RecordResult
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
CashTick
    lda clock
    and #3
    bne CashTickDone
    lda moneyTaken
    bmi CashAge
    beq CashSpawn
    dec moneyTaken
    rts
CashAge
    and #$3f
    cmp #1
    beq CashCooldown
    dec moneyTaken
CashTickDone
    rts
CashCooldown
    ldx stage
    lda cashRng
    and #15
    clc
    adc WaitBase,x
    sta moneyTaken
    rts
CashSpawn
    lda cashRng
    lsr
    bcc CashNoFeedback
    eor #$b8
CashNoFeedback
    sta cashRng
    and #1
    tay
    lda px
    sec
    sbc #48
    cmp #48
    bcs CashFar
    lda py
    sec
    sbc CashMinY,y
    cmp #48
    bcc CashTickDone
CashFar
    lda cashRng
    and #15
    ora #$90
    ora CashSite,y
    sta moneyTaken
    rts
CashMinY
    .byte 50,90
CashSite
    .byte 0,$40
WaitBase
    .byte 44,36,28
SpeedMask
    .byte 3,7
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

ChooseGoal
    lda cargo1,x
    cmp Capacity,x
    bcs SetCheckout
    lda goal1,x
    cmp #4
    bcs NewGoal
    tay
    lda owner,y
    beq KeepGoal
NewGoal
    lda paid1,x
    and #3
    tay
    lda #4
    sta scratch
ScanRotating
    lda owner,y
    beq SetGoal
    iny
    tya
    and #3
    tay
    dec scratch
    bne ScanRotating

NoStock
    lda cargo1,x
    bne SetCheckout
    ldy #5
    bne SetGoal
SetCheckout
    ldy #4
SetGoal
    tya
    sta goal1,x
KeepGoal
    rts
; inventory transaction on arriving at a stock or checkout node
Transact
    lda n1,x
    cmp #8
    beq Checkout
    ldy #0
FindStock
    cmp TargetNode,y
    beq AtStock
    iny
    cpy #4
    bne FindStock
    rts
AtStock
    tya
    cmp goal1,x
    beq GoalStock
    lda goal1,x
    cmp #4
    bcs GoalStock
    lda cargo1,x
    clc
    adc #1
    cmp Capacity,x
    bcs NoTxn
GoalStock
    lda owner,y
    beq TryPickup
    inc contention
    rts
TryPickup
    lda cargo1,x
    cmp Capacity,x
    bcs NoTxn
    txa
    clc
    adc #1
    sta owner,y
    inc cargo1,x
    inc pick1,x
NoTxn
    rts
Checkout
    lda cargo1,x
    beq NoTxn
    inc paid1,x
    lda #0
    sta cargo1,x
    txa
    clc
    adc #1
    sta scratch
    ldy #3
ReleaseLoop
    lda owner,y
    cmp scratch
    bne NoRelease
    lda #0
    sta owner,y
NoRelease
    dey
    bpl ReleaseLoop
    rts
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
    lda moneyTaken
    bpl TryStock
    and #$40
    beq CashCheckFirst
    lda py
    cmp #114
    bne TryStock
    beq TakeCash
CashCheckFirst
    lda py
    cmp #74
    bne TryStock
TakeCash
    jsr CashCooldown
    lda #5
    ldx #0
    jsr ScoreChange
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
    sta pcargo
    sta scoreDelta
    ldy #3
PayLoop
    lda owner,y
    cmp #3
    bne PayNext
    lda #0
    sta owner,y
    lda scoreDelta
    sed
    clc
    adc Prices,y
    cld
    sta scoreDelta
PayNext
    dey
    bpl PayLoop
    lda scoreDelta
    ldx #1
    jsr ScoreChange
    lda #5
    sta event
    rts

ScoreChange
    sta scoreDelta
    lda scoreBCD
    ora scoreBCD+1
    ora scoreBCD+2
    bne ScoreNonzero
    stx scoreSign
ScoreNonzero
    cpx scoreSign
    bne ScoreSubtract
    sed
    clc
    lda scoreBCD
    adc scoreDelta
    sta scoreBCD
    lda scoreBCD+1
    adc #0
    sta scoreBCD+1
    lda scoreBCD+2
    adc #0
    sta scoreBCD+2
    cld
    bcc ScoreDone
    lda #$99
    sta scoreBCD
    sta scoreBCD+1
    sta scoreBCD+2
    rts
ScoreSubtract
    lda scoreBCD+1
    ora scoreBCD+2
    bne ScoreSubBCD
    lda scoreBCD
    cmp scoreDelta
    bcs ScoreSubBCD
    lda scoreDelta
    sed
    sec
    sbc scoreBCD
    cld
    sta scoreBCD
    stx scoreSign
    rts
ScoreSubBCD
    sed
    sec
    lda scoreBCD
    sbc scoreDelta
    sta scoreBCD
    lda scoreBCD+1
    sbc #0
    sta scoreBCD+1
    lda scoreBCD+2
    sbc #0
    sta scoreBCD+2
    cld
    lda scoreBCD
    ora scoreBCD+1
    ora scoreBCD+2
    bne ScoreDone
    sta scoreSign
ScoreDone
    rts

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
    cmp #2
    bcs ContactPose
    ldx pcargo
    beq ContactPose
    clc
    adc #4
ContactPose
    asl
    clc
    adc temp
    tax
    lda CanonPair,x
    tay
    lda SweepLo,y
    sta collisionPtr
    lda SweepHi,y
    sta collisionPtr+1
    lda FlipX,x
    beq NormalX
    lda #0
    sec
    sbc endX
    sta endX
    lda #0
    sec
    sbc dx
    sta dx
NormalX
    lda endX
    clc
    adc #20
    cmp #40
    bcc InX
    jmp NextContact
InX
    lsr
    sta bitmask
    lda endX
    sec
    sbc dx
    clc
    adc #4
    lsr
    tax
    lda endY
    sec
    sbc dy
    clc
    adc #4
    lsr
    clc
    adc VxBase,x
    tax
    lda endY
    clc
    adc #16
    lsr
    clc
    adc VelocityOffset,x
    tay
    lda (collisionPtr),y
    tay
    ldx bitmask
    cpx #8
    bcc LowMask
    cpx #16
    bcc MidMask
    lda SweepHigh,y
    jmp TestBit
MidMask
    lda SweepMiddle,y
    jmp TestBit
LowMask
    lda SweepLow,y
TestBit
    and XBits,x
    bne HitDone
NextContact
    ldx collisionActor
    inx
    cpx #2
    beq NoHit
    jmp ContactLoop
NoHit
    clc
    rts
HitDone
    sec
    rts
Sound
    lda event
    beq DecSound
    tax
    lda audioTime
    beq NewSound
    ldy audioEvent
    lda EventPriority,x
    cmp EventPriority,y
    bcc DecSound
NewSound
    stx audioEvent
    lda EventLength,x
    sta audioTime
DecSound
    lda audioTime
    beq Mute
    dec audioTime
    ldx audioEvent
    lda EventTone,x
    sta $15
    lda EventFreq,x
    clc
    adc audioTime
    and #31
    sta $17
    lda audioTime
    lsr
    clc
    adc #2
    cmp #12
    bcc SoundVolume
    lda #12
SoundVolume
    sta $19
    lda SecondaryTone,x
    sta $16
    beq MuteSecond
    lda SecondaryFreq,x
    sec
    sbc audioTime
    and #31
    sta $18
    lda audioTime
    lsr
    lsr
    clc
    adc #1
    sta $1a
    rts
Mute
    sta $19
MuteSecond
    lda #0
    sta $1a
    rts
Prepare
    lda grace
    beq NormalPlayerColor
    and #8
    beq GraceBright
    lda #$2c
    bne StorePlayerColor
GraceBright
    lda #$2e
    bne StorePlayerColor
NormalPlayerColor
    lda #$0e
StorePlayerColor
    sta playerColor
    ldx #0
    lda audioTime
    beq CueIndex
    ldx audioEvent
CueIndex
    lda CueColor,x
    sta hudColor
    lda CueTop,x
    sta hudCueTop
    lda CueBottom,x
    sta hudCueBottom
    lda r2x
    sec
    sbc #36
    sta lowerPos
    lda r1y
    lsr
    tax
    lda SwitchTable,x
    sta switchY
    ldx pose
    cpx #2
    bcs DrawPose
    lda pcargo
    bne DrawLoaded
    lda px
    and #4
    beq DrawPose
    ldx #6
    bne DrawPose
DrawLoaded
    lda px
    and #4
    beq LoadedStill
    ldx #7
    bne DrawPose
LoadedStill
    txa
    clc
    adc #4
    tax
DrawPose
    lda PoseLo,x
    sec
    sbc py
    sta p0ptr
    lda PoseHi,x
    sbc #0
    sta p0ptr+1
    ldx #0
    lda cargo1
    beq R1ArtIndex
    inx
R1ArtIndex
    lda RivalLo,x
    sec
    sbc r1y
    sta p1ptr
    lda RivalHi,x
    sbc #0
    sta p1ptr+1
    ldx #0
    lda cargo2
    beq R2ArtIndex
    inx
R2ArtIndex
    lda RivalLo,x
    sec
    sbc r2y
    sta p2ptr
    lda RivalHi,x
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
    ldx #0
    lda moneyTaken
    bpl CashVisible
    and #$40
    beq CashFirst
    inx
CashFirst
    inx
CashVisible
    lda PF2Lo,x
    sta pf2ptr
    lda PF2Hi,x
    sta pf2ptr+1
    jmp ToHUD
PoseLo
    .byte $46,$46,$d4,$8a,$e4,$e4,$82,$20
PoseHi
    .byte $f9,$f9,$fb,$fc,$f9,$f9,$fa,$fb
RivalLo
    .byte $40,$f6
RivalHi
    .byte $fd,$fd
PFLo
    .byte $9e,$40,$e2,$84,$26,$c8,$6a,$0c
PFHi
    .byte $f3,$f4,$f4,$f5,$f6,$f6,$f7,$f8
PF2Lo
    .byte $78,$30,$e8
PF2Hi
    .byte $f1,$f2,$f2
NodeX
    .byte $24,$48,$70,$24,$48,$70,$24,$48,$70,$24,$48,$70,$48,$48
NodeY
    .byte $22,$22,$22,$4a,$4a,$4a,$72,$72,$72,$98,$98,$98,$0a,$b0
TargetNode
    .byte $00,$02,$09,$0b,$08
ParkTarget
    .byte $0c,$0d
Capacity
    .byte $01,$02
Prices
    .byte $01,$02,$03,$04
RowOffset
    .byte $00,$0e,$1c,$2a,$38,$46,$54,$62,$70,$7e,$8c,$9a,$a8,$b6
PairIndex
    .byte $00,$00,$00,$00,$01,$02,$03,$04,$05,$06,$07,$08,$00,$09,$00,$00
    .byte $00,$0a,$0b,$0c,$0d,$0e,$0f,$10,$11,$12,$00,$13,$00,$00,$00,$14
    .byte $15,$16,$17,$18,$19,$1a,$1b,$1c,$00,$1d,$00,$00,$00,$00,$00,$00
    .byte $1e,$1f,$20,$21,$22,$23,$00,$24,$00,$00,$00,$00,$00,$00,$25,$26
    .byte $27,$28,$29,$2a,$00,$2b,$00,$00,$00,$00,$00,$00,$2c,$2d,$2e,$2f
    .byte $30,$31,$00,$32,$00,$00,$00,$00,$00,$00,$00,$00,$00,$33,$34,$35
    .byte $00,$36,$00,$00,$00,$00,$00,$00,$00,$00,$00,$37,$38,$39,$00,$3a
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$3b,$3c,$3d,$00,$3e,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$3f,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$40,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$41,$42,$43,$44,$45,$46,$47,$48,$49
    .byte $4a,$4b,$4c,$4d,$00,$4e,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00
SwitchTable
    .byte $18,$18,$18,$18,$18,$16,$18,$1a,$1c,$21,$21,$22,$2b,$2b,$2b,$2b
    .byte $2c,$2e,$31,$32,$35,$36,$38,$3b,$3c,$3f,$40,$42,$45,$46,$49,$4a
    .byte $53,$53,$53,$53,$54,$56,$59,$5a,$5d,$5e,$60,$63,$64,$67,$68,$6a
    .byte $6d,$6e,$71,$72,$7b,$7b,$7b,$7b,$7c,$7e,$81,$82,$85,$86,$88,$8b
    .byte $8c,$8f,$90,$93,$94,$97,$98,$a1,$a1,$a1,$a1,$a2,$a4

EventLength
    .byte $00,$05,$0c,$10,$2a,$0c
EventFreq
    .byte $00,$02,$0d,$10,$15,$05
EventTone
    .byte $00,$04,$06,$08,$08,$04
EventPriority
    .byte $00,$01,$03,$04,$05,$02
SecondaryTone
    .byte $00,$00,$04,$00,$08,$04
SecondaryFreq
    .byte $00,$00,$19,$00,$1f,$10
CanonPair
    .byte $00,$01,$01,$00,$02,$02,$03,$03,$04,$05,$05,$04
FlipX
    .byte $00,$00,$01,$01,$00,$01,$00,$01,$00,$00,$01,$01
VxBase
    .byte $00,$05,$0a,$0f,$14
VelocityOffset
    .byte $00,$00,$00,$00,$00,$00,$10,$20,$30,$00,$40,$50,$60,$70,$80,$00
    .byte $90,$a0,$b0,$00,$00,$00,$c0,$00,$00
XBits
    .byte $01,$02,$04,$08,$10,$20,$40,$80,$01,$02,$04,$08,$10,$20,$40,$80
    .byte $01,$02,$04,$08
SweepLo
    .byte <Sweep0,<Sweep1,<Sweep2,<Sweep3,<Sweep4,<Sweep5
SweepHi
    .byte >Sweep0,>Sweep1,>Sweep2,>Sweep3,>Sweep4,>Sweep5
Sweep0
    .byte $00,$00,$00,$01,$02,$03,$03,$03,$04,$03,$04,$04,$05,$06,$00,$00
    .byte $00,$00,$07,$08,$09,$09,$09,$03,$03,$03,$03,$03,$06,$0a,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$09,$03,$03,$06,$0a,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$03,$03,$03,$03,$06,$0a,$00
    .byte $00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$09,$0a,$0e,$00,$00
    .byte $00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$0a,$0e,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$0d,$09,$09,$0a,$0e,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$0a,$0e,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$09,$0a,$0e
    .byte $00,$00,$0c,$0f,$10,$10,$10,$11,$11,$11,$11,$11,$12,$13,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$10,$11,$11,$12,$13,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$11,$11,$11,$11,$12,$13,$00
    .byte $00,$00,$00,$0f,$14,$15,$15,$15,$16,$15,$16,$16,$17,$18,$00,$00
Sweep1
    .byte $00,$00,$00,$01,$02,$03,$03,$03,$04,$03,$03,$03,$02,$01,$00,$00
    .byte $00,$00,$07,$08,$09,$09,$09,$03,$03,$09,$09,$03,$08,$01,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$09,$09,$09,$08,$07,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$03,$09,$09,$03,$08,$01,$00
    .byte $00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$0d,$09,$09,$08,$07,$00,$00
    .byte $00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$0d,$0d,$09,$0c,$07,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$19,$0d,$09,$0d,$19,$0d,$0c,$0b,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$0d,$0d,$09,$0c,$07,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$0d,$09,$09,$08,$07
    .byte $00,$00,$0c,$0f,$10,$10,$10,$11,$11,$10,$10,$11,$0f,$08,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$10,$10,$10,$0f,$0c,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$11,$10,$10,$11,$0f,$08,$00
    .byte $00,$00,$00,$0f,$14,$15,$15,$15,$16,$15,$15,$15,$14,$0f,$00,$00
Sweep2
    .byte $00,$00,$00,$1a,$1a,$1b,$1a,$1c,$1a,$1a,$1d,$1d,$1e,$1f,$00,$00
    .byte $00,$00,$1c,$1c,$1c,$1c,$1c,$1c,$1c,$1c,$14,$20,$1f,$21,$00,$00
    .byte $00,$00,$00,$1c,$1c,$1d,$1c,$20,$1c,$1c,$14,$14,$22,$21,$00,$00
    .byte $00,$00,$00,$1c,$1c,$1c,$1c,$1c,$1c,$1c,$1c,$14,$20,$1f,$21,$00
    .byte $00,$20,$20,$20,$20,$20,$20,$20,$20,$20,$23,$23,$21,$24,$00,$00
    .byte $00,$00,$20,$20,$20,$20,$20,$20,$20,$20,$25,$23,$21,$24,$00,$00
    .byte $00,$00,$00,$20,$20,$14,$20,$23,$20,$20,$25,$25,$26,$24,$00,$00
    .byte $00,$00,$00,$20,$20,$20,$20,$20,$20,$20,$20,$25,$23,$21,$24,$00
    .byte $00,$00,$00,$20,$20,$20,$20,$20,$20,$20,$20,$20,$23,$23,$21,$24
    .byte $00,$00,$0d,$0d,$0d,$0d,$0d,$0d,$0d,$0d,$23,$05,$27,$28,$00,$00
    .byte $00,$00,$00,$0d,$0d,$20,$0d,$05,$0d,$0d,$23,$23,$21,$28,$00,$00
    .byte $00,$00,$00,$0d,$0d,$0d,$0d,$0d,$0d,$0d,$0d,$23,$05,$27,$28,$00
    .byte $00,$00,$00,$10,$10,$0d,$10,$29,$10,$10,$05,$05,$27,$2a,$00,$00
Sweep3
    .byte $00,$00,$00,$1d,$1a,$1d,$1a,$1a,$1b,$1b,$1a,$1d,$2b,$1f,$00,$00
    .byte $00,$00,$14,$1c,$1c,$1c,$1c,$1c,$1d,$1c,$1c,$20,$2c,$21,$00,$00
    .byte $00,$00,$00,$14,$1c,$14,$1c,$1c,$1d,$1d,$1c,$14,$2c,$21,$00,$00
    .byte $00,$00,$00,$14,$1c,$1c,$1c,$1c,$1c,$1d,$1c,$1c,$20,$2c,$21,$00
    .byte $00,$25,$20,$20,$20,$20,$20,$20,$20,$20,$20,$23,$27,$24,$00,$00
    .byte $00,$00,$25,$20,$20,$20,$20,$20,$14,$20,$20,$23,$27,$24,$00,$00
    .byte $00,$00,$00,$25,$2d,$25,$20,$20,$14,$14,$20,$25,$27,$24,$00,$00
    .byte $00,$00,$00,$25,$20,$20,$20,$20,$20,$14,$20,$20,$23,$27,$24,$00
    .byte $00,$00,$00,$25,$20,$20,$20,$20,$20,$20,$20,$20,$20,$23,$27,$24
    .byte $00,$00,$23,$0d,$0d,$0d,$0d,$0d,$20,$0d,$0d,$05,$2e,$28,$00,$00
    .byte $00,$00,$00,$23,$0d,$23,$0d,$0d,$20,$20,$0d,$23,$2e,$28,$00,$00
    .byte $00,$00,$00,$23,$0d,$0d,$0d,$0d,$0d,$20,$0d,$0d,$05,$2e,$28,$00
    .byte $00,$00,$00,$05,$10,$05,$10,$10,$0d,$0d,$10,$05,$2f,$2a,$00,$00
Sweep4
    .byte $00,$00,$00,$01,$02,$03,$03,$03,$04,$03,$04,$04,$05,$06,$00,$00
    .byte $00,$00,$07,$08,$09,$09,$09,$03,$03,$03,$03,$03,$06,$0a,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$09,$03,$03,$06,$0a,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$03,$03,$03,$03,$06,$0a,$00
    .byte $00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$09,$0a,$0e,$00,$00
    .byte $00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$0a,$0e,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$0d,$09,$09,$0a,$0e,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$0a,$0e,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$09,$09,$09,$0a,$0e
    .byte $00,$00,$0c,$0f,$10,$10,$10,$11,$11,$11,$11,$11,$12,$13,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$10,$11,$11,$12,$13,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$11,$11,$11,$11,$12,$13,$00
    .byte $00,$00,$00,$0f,$14,$15,$15,$15,$16,$15,$16,$16,$17,$18,$00,$00
Sweep5
    .byte $00,$00,$00,$01,$02,$03,$03,$03,$04,$03,$03,$03,$02,$01,$00,$00
    .byte $00,$00,$07,$08,$09,$09,$09,$03,$03,$09,$09,$03,$08,$01,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$09,$09,$09,$08,$07,$00,$00
    .byte $00,$00,$00,$07,$08,$09,$09,$09,$03,$03,$09,$09,$03,$08,$01,$00
    .byte $00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$0d,$09,$09,$08,$07,$00,$00
    .byte $00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$0d,$0d,$09,$0c,$07,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$0d,$19,$0d,$0c,$0b,$00,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$0d,$0d,$09,$0c,$07,$00
    .byte $00,$00,$00,$0b,$0c,$0d,$0d,$0d,$09,$09,$09,$0d,$09,$09,$08,$07
    .byte $00,$00,$0c,$0f,$10,$10,$10,$11,$11,$10,$10,$11,$0f,$08,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$10,$10,$10,$0f,$0c,$00,$00
    .byte $00,$00,$00,$0c,$0f,$10,$10,$10,$11,$11,$10,$10,$11,$0f,$08,$00
    .byte $00,$00,$00,$0f,$14,$15,$15,$15,$16,$15,$15,$15,$14,$0f,$00,$00
SweepLow
    .byte $00,$fc,$fc,$fc,$fe,$e0,$c0,$f8,$f8,$f8,$80,$f0,$f0,$f0,$00,$f0
    .byte $f0,$f8,$80,$00,$f0,$f0,$f8,$80,$00,$f0,$fc,$fc,$f8,$f8,$80,$00
    .byte $f0,$00,$00,$e0,$00,$e0,$00,$00,$00,$e0,$00,$80,$00,$f0,$00,$00
SweepMiddle
    .byte $00,$1f,$3f,$ff,$ff,$ff,$ff,$1f,$3f,$ff,$ff,$1f,$3f,$ff,$ff,$7f
    .byte $ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$ff,$7f,$ff
    .byte $ff,$fe,$7f,$ff,$fc,$ff,$7e,$fe,$fc,$ff,$fc,$ff,$ff,$7f,$fe,$fe
SweepHigh
    .byte $00,$00,$00,$03,$03,$03,$03,$00,$00,$03,$03,$00,$00,$03,$03,$00
    .byte $07,$07,$07,$07,$00,$0f,$0f,$0f,$0f,$02,$01,$00,$01,$00,$00,$00
    .byte $01,$00,$00,$01,$00,$00,$00,$01,$01,$07,$03,$01,$01,$01,$03,$07
CueColor
    .byte $0e,$0e,$46,$2e,$2e,$c8
CueTop
    .byte $00,$10,$3c,$24,$18,$20
CueBottom
    .byte $00,$38,$24,$18,$3c,$18
RecordResult
    lda recordFlag
    beq SaveRecord
    lda scoreSign
    clc
    adc #1
    cmp recordFlag
    bcc RecordDone
    bne SaveRecord
    ldx #2
RecordCompare
    lda scoreBCD,x
    cmp recordBCD,x
    bne RecordDifferent
    dex
    bpl RecordCompare
    rts
RecordDifferent
    bcs RecordGreater
    lda scoreSign
    beq SaveRecord
    rts
RecordGreater
    lda scoreSign
    beq RecordDone
SaveRecord
    lda scoreSign
    clc
    adc #1
    sta recordFlag
CopyRecord
    lda scoreBCD
    sta recordBCD
    lda scoreBCD+1
    sta recordBCD+1
    lda scoreBCD+2
    sta recordBCD+2
RecordDone
    rts
    echo "LOGIC_END ",*
    org $ff80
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
ToHUD
    lda $1ff8
    jmp $fa00
HUDReturn
    lda $1ff6
    rts
ToTerminal
    lda $1ff9
    jmp $fa00
    org $fffc
    .word ToInit,ToInit
