    processor 6502
    seg.u RAM
    org $80
px ds 3
py ds 3
route ds 3
phase ds 3
dir ds 3
cargo ds 3
owner ds 3
scoreLo ds 1
scoreHi ds 1
bestLo ds 1
bestHi ds 1
bestValid ds 1
lives ds 1
ready ds 1
fireHeld ds 1
zone ds 1
mode ds 1
actorID ds 1
load ds 1
amount ds 1
target ds 1
scratch ds 1
newEvent ds 1
lastEvent ds 1
frame ds 1
minTimer ds 1
timerFault ds 1
runFlag ds 1
demo ds 1
fireInject ds 1
profile ds 1
actorIndex ds 1
endNode ds 1
stock ds 1
pPtr ds 2
aPtr ds 2
bPtr ds 2
lPtr ds 2
rPtr ds 2
upper ds 1
lower ds 1
switchY ds 1
renderMode ds 1
next0 ds 1
next1 ds 1
hybEnable ds 1
chars ds 10
hud0 ds 5
hud1 ds 5
hud2 ds 5
hud3 ds 5
hud4 ds 5
hud5 ds 5
grace ds 1
latched ds 1
hitNow ds 1
contactDuring ds 1
soundTime ds 1
turnReq ds 1
turnTime ds 1
moving ds 1
cpuCue ds 1
RAMEnd
    seg CODE
    org $f000
Start
    sei
    cld
    ldx #$ff
    txs
    lda #0
    ldx #$7f
ClearRAM
    sta $80,x
    dex
    bpl ClearRAM
    ldx #$2c
ClearTIA
    sta $00,x
    dex
    bpl ClearTIA
    lda #$ff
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
    sta cpuCue
    sta lastEvent
    lda frame
    and #3
    sta profile
    lda #0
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
ComputeZone
    lda px
    cmp #14
    bcc ZoneEnd
    cmp #27
    bcc ZoneStereo
    cmp #54
    bcc ZoneEnd
    cmp #67
    bcc ZoneTill
    cmp #134
    bcc ZoneEnd
    cmp #147
    bcs ZoneEnd
    ldy #0
    lda py
    cmp #80
    bcc ZoneCheck
    ldy #2
    bne ZoneCheck
ZoneStereo
    ldy #1
    bne ZoneCheck
ZoneTill
    ldy #3
ZoneCheck
    ldx Targets,y
    lda NY,x
    sec
    sbc py
    jsr Abs
    cmp #9
    bcs ZoneEnd
    lda NX,x
    cmp px
    beq ZoneFound
    lda NY,x
    cmp py
    bne ZoneEnd
ZoneFound
    sty zone
ZoneEnd
    rts
    org $f100
Update
    ; Renderer returns at first blank overscan line, 30-ish lines total.
    lda #26
    sta $296
    inc frame
    lda #0
    sta newEvent
    sta contactDuring
    lda mode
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
    lda $285
    and #$80
    beq TimerOK
    inc timerFault
TimerOK
    lda $284
    beq WaitEnd
    cmp minTimer
    bcs Wait
    sta minTimer
Wait
    lda $284
    bne Wait
WaitEnd
    sta $02
    sta $02
    sta $02
    jmp FrameStart
FrameStart
    sta $02
    lda #2
    sta $01
    sta $00
    sta $02
    sta $02
    sta $02
    lda #0
    sta $00
    lda #46
    sta $296
    jsr AudioTick
    jsr BuildHUD
    lda mode
    cmp #1
    bne NormalRender
    jmp ToTitle
NormalRender
    lda stock
    and #1
    bne TVPresent
    jmp ToRender
TVPresent
    jmp ToRender2
; Active-low SWCHA, generated maze centerline graph, bounded turn correction.
MovePlayer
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
    beq ActorSameX
    jmp TravelH
ActorSameX
    lda NY,y
    cmp py,x
    beq ActorAtNode
    jmp TravelV
ActorAtNode
    ; reached graph node. resolve current shelf/checkout and choose next hop.
    txa
    clc
    adc #1
    sta actorID
    jsr CountLoad
    ldx actorIndex
    ldy route,x
    ; nearest-stock rank including the till, with separate price preferences.
    lda load
    cmp #2
    bcs ChooseTill
    ldx actorIndex
    cpx #1
    beq RankHigh
    lda profile
    and #2
    beq RankLowStrong
    lda RankLowNear,y
    bne RankStore
RankLowStrong
    lda RankLow,y
    bne RankStore
RankHigh
    lda profile
    and #1
    beq RankHighStrong
    lda RankHighNear,y
    bne RankStore
RankHighStrong
    lda RankHighTable,y
RankStore
    sta scratch
    lda #4
    sta target
RankScan
    lda scratch
    and #3
    tax
    cpx #3
    bne RankItem
    lda load
    bne PickGoal
    beq RankNext
RankItem
    lda owner,x
    beq PickGoal
RankNext
    lsr scratch
    lsr scratch
    dec target
    bne RankScan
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
    ; load is already counted in ActorAtNode; tail call preserves exact transaction.
    jmp TransactKnown
PlanHop
    lda GoalOffset,x
    sta scratch
    tya
    clc
    adc scratch
    tax
    lda actorIndex
    cmp #2
    bne HopOne
    lda NextHop2,x
    jmp SaveHop
HopOne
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
Abs
    bpl AbsDone
    eor #$ff
    clc
    adc #1
AbsDone
    rts
ReadFire
    lda #$ff
    sta zone
    bit $0c
    bmi Released
Pressed
    lda fireHeld
    bne FireDone
    lda #1
    sta fireHeld
    sta actorID
    lda hitNow
    bne FireDone
    jsr ComputeZone
    lda zone
    cmp #4
    bcs FireDone
    sta target
    jmp Transact
Released
    lda #0
    sta fireHeld
FireDone
    rts
ComputeStock
    lda #0
    sta stock
    sta cargo
    sta cargo+1
    sta cargo+2
    ldx #2
StockLoop
    ldy owner,x
    bne OwnedStock
    lda StockBits,x
    ora stock
    sta stock
    jmp StockNext
OwnedStock
    lda cargo-1,y
    clc
    adc #1
    sta cargo-1,y
StockNext
    dex
    bpl StockLoop
    rts

CountLoad
    ldy #0
    lda owner
    cmp actorID
    bne CountOne
    iny
CountOne
    lda owner+1
    cmp actorID
    bne CountTwo
    iny
CountTwo
    lda owner+2
    cmp actorID
    bne CountDone
    iny
CountDone
    sty load
    rts

Transact
    jsr CountLoad
TransactKnown
    lda target
    cmp #3
    beq Pay
    lda load
    cmp #2
    bcs Full
    ldx target
    lda owner,x
    bne Unavailable
    lda actorID
    sta owner,x
    cmp #1
    bne TxDone
    lda #1
    sta newEvent
TxDone
    rts
Full
    lda #5
    bne Reject
Unavailable
    lda #6
    bne Reject
Pay
    lda load
    beq EmptyPay
    lda #0
    sta amount
    ldx #2
PayLoop
    lda owner,x
    cmp actorID
    bne PayNext
    lda #0
    sta owner,x
    lda amount
    clc
    adc Prices,x
    sta amount
PayNext
    dex
    bpl PayLoop
    lda actorID
    cmp #1
    bne CPUPayCue
    jsr ScoreAdd
    jsr UpdateBest
    lda #2
    sta newEvent
    rts
CPUPayCue
    lda #3
    sta cpuCue
    ldx actorIndex
    lda profile
    eor CPUProfileBits,x
    sta profile
    rts
EmptyPay
    lda #8
Reject
    ldx actorID
    cpx #1
    bne TxDone
    sta newEvent
    rts
; C15 simultaneous swept core contact, exact within bounded one-cardinal-step domain.
; Old X/Y membership captured separately per rival. If both axes change, one actor
; moves horizontally (relative dx <= 1) and the other vertically (quantized dy <= 2).
; Thus any X interval enters/leaves at an endpoint, and the two open intervals overlap
; iff both axes have at least one endpoint inside. If only one axis changes, it cannot
; traverse the entire core interval in one frame. No player-first ordering bias.
; pPtr bytes are renderer-only and rebuilt unconditionally in next Render.
CaptureOldAxes
    ldx #1
OldAxesLoop
    jsr AxisProbe
    sta pPtr-1,x
    inx
    cpx #3
    bne OldAxesLoop
    rts
AxisProbe
    ldy #0
    lda py
    and #$fe
    sta scratch
    lda py,x
    and #$fe
    cpx #2
    bne AxisY
    clc
    adc #1
AxisY
    sec
    sbc scratch
    clc
    adc #5
    cmp #11
    bcs AxisX
    iny
    iny
AxisX
    lda px,x
    sec
    sbc px
    cpx #2
    beq AxisBall
    clc
    adc #5
    cmp #11
    bcc AxisInside
    bcs AxisDone
AxisBall
    clc
    adc #6
    cmp #13
    bcs AxisDone
AxisInside
    iny
AxisDone
    tya
    rts
CheckContact
    lda #0
    sta hitNow
    sta contactDuring
    lda grace
    beq NoGraceTick
    dec grace
NoGraceTick
    ldx #1
SweepRival
    jsr AxisProbe
    ora pPtr-1,x
    cmp #3
    beq SweepTouch
    inx
    cpx #3
    bne SweepRival
    lda #0
    sta latched
    rts
SweepTouch
    lda #1
    sta contactDuring

TouchCore
    lda grace
    ora latched
    bne NoNewHit
    lda lives
    beq NoNewHit
    dec lives
    lda #1
    sta hitNow
    sta latched
    lda #90
    sta grace
    lda #0
    ldx #2
ReturnCargo
    ldy owner,x
    cpy #1
    bne ReturnNext
    sta owner,x
ReturnNext
    dex
    bpl ReturnCargo
    lda lives
    beq FatalCue
    lda cargo
    beq EmptyHit
    lda #7
    bne StoreHitCue
EmptyHit
    lda #3
    bne StoreHitCue
FatalCue
    lda #4
StoreHitCue
    sta newEvent
NoNewHit
    rts
; packed BCD hundreds, exact old saturation -999999 via reserved high sentinel A0/00.
; All ordinary scores <=0 so sign derived from magnitude; positive scores unreachable in redesign.
ScoreAdd
    lda scoreHi
    cmp #$a0
    beq ScoreDone
    sed
    clc
    lda scoreLo
    adc amount
    sta scoreLo
    lda scoreHi
    adc #0
    sta scoreHi
    cld
    bcc ScoreDone
    lda #$a0
    sta scoreHi
    lda #0
    sta scoreLo
ScoreDone
    rts
UpdateBest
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
    bne CPUAudio
AudioMute
    sta $19
CPUAudio
    lda cpuCue
    beq CPUQuiet
    dec cpuCue
    lda #4
    sta $16
    lda #20
    sta $18
    lda #2
    sta $1a
    rts
CPUQuiet
    sta $1a
    rts
CuePriority
    .byte 0,2,3,5,6,1,1,5,1
CueCtrl
    .byte 0,4,4,8,8,4,4,15,4
CueFreq
    .byte 0,10,3,23,29,25,24,15,24
CueLen
    .byte 0,7,12,16,42,3,3,20,3
BuildHUD
    lda mode
    cmp #1
    bne BuildScoreHUD
    lda #0
    ldx #29
TitleClearHUD
    sta hud0,x
    dex
    bpl TitleClearHUD
    rts
BuildScoreHUD
    lda #88
    sta chars
    lda #120
    sta chars+1
    lda scoreHi
    sta scratch
    lda scoreLo
    sta amount
    lda mode
    beq Digits
    lda frame
    bpl Digits
    lda bestHi
    sta scratch
    lda bestLo
    sta amount
Digits
    lda scratch
    ora amount
    beq PositiveZero
    lda #80
    sta chars
PositiveZero
    lda scratch
    cmp #$a0
    bne OrdinaryDigits
    lda #72
    ldx #7
CapLoop
    sta chars,x
    dex
    cpx #1
    bne CapLoop
    jmp StatusDigits
OrdinaryDigits
    lda scratch
    and #$f0
    lsr
    sta chars+2
    lda scratch
    and #15
    asl
    asl
    asl
    sta chars+3
    lda amount
    and #$f0
    lsr
    sta chars+4
    lda amount
    and #15
    asl
    asl
    asl
    sta chars+5
    lda #0
    sta chars+6
    sta chars+7
StatusDigits
    ldx #2
LeadBlank
    lda chars,x
    bne LeadDone
    lda #88
    sta chars,x
    inx
    cpx #7
    bne LeadBlank
LeadDone
    lda #88
    sta chars+1
    dex
    lda #120
    sta chars,x
    lda chars
    cmp #80
    bne SignDone
    lda #88
    sta chars
    dex
    lda #80
    sta chars,x
SignDone
    ; X marks first printable currency/sign glyph. Shift only the number,
    ; then blank the gap before fixed life pips and cart in slots 8,9.
    ldy #0
AlignScore
    lda chars,x
    sta chars,y
    inx
    iny
    cpx #8
    bne AlignScore
    lda #88
AlignGap
    cpy #8
    beq ScoreAligned
    sta chars,y
    iny
    bne AlignGap
ScoreAligned
    lda lives
    beq NoLifeInk
    asl
    asl
    asl
    clc
    adc #224
    bne LifeInk
NoLifeInk
    lda #88
LifeInk
    sta chars+8
    lda cargo
    asl
    asl
    asl
    clc
    adc #96
    sta chars+9
HudRows
    lda mode
    cmp #2
    beq ReadyHUD
    cmp #3
    bne NormalHUD
    lda frame
    cmp #64
    bcc OverHUD
    and #$e0
    cmp #$40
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
    ldy #0
RowLoop
    tya
    ora chars+0
    tax
    lda GRH,x
    sta hud0,y
    tya
    ora chars+1
    tax
    lda GF,x
    and #$f0
    sta scratch
    tya
    ora chars+2
    tax
    lda GF,x
    and #$0f
    ora scratch
    sta hud1,y
    tya
    ora chars+3
    tax
    lda GR,x
    sta scratch
    tya
    ora chars+4
    tax
    lda GRH,x
    ora scratch
    sta hud2,y
    tya
    ora chars+5
    tax
    lda GRH,x
    sta hud3,y
    tya
    ora chars+6
    tax
    lda GF,x
    and #$f0
    sta scratch
    tya
    ora chars+7
    tax
    lda GF,x
    and #$0f
    ora scratch
    sta hud4,y
    tya
    ora chars+8
    tax
    lda GR,x
    sta scratch
    tya
    ora chars+9
    tax
    lda GRH,x
    ora scratch
    sta hud5,y
    iny
    cpy #5
    beq HUDReturn
    jmp RowLoop
HUDReturn
    rts
Prices
    .byte 5,3,2
GF
    .byte $ee,$aa,$aa,$aa,$ee,$00,$00,$00,$44,$cc,$44,$44,$ee,$00,$00,$00
    .byte $ee,$22,$ee,$88,$ee,$00,$00,$00,$ee,$22,$ee,$22,$ee,$00,$00,$00
    .byte $aa,$aa,$ee,$22,$22,$00,$00,$00,$ee,$88,$ee,$22,$ee,$00,$00,$00
    .byte $ee,$88,$ee,$aa,$ee,$00,$00,$00,$ee,$22,$44,$44,$44,$00,$00,$00
    .byte $ee,$aa,$ee,$aa,$ee,$00,$00,$00,$ee,$aa,$ee,$22,$ee,$00,$00,$00
    .byte $00,$00,$ee,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$aa,$aa,$ee,$aa,$00,$00,$00,$44,$ee,$aa,$ee,$aa,$00,$00,$00
    .byte $aa,$ee,$aa,$ee,$aa,$00,$00,$00,$44,$ee,$cc,$66,$ee,$00,$00,$00
    .byte $cc,$aa,$cc,$aa,$cc,$00,$00,$00,$ee,$88,$cc,$88,$ee,$00,$00,$00
    .byte $cc,$aa,$cc,$aa,$aa,$00,$00,$00,$44,$aa,$ee,$aa,$aa,$00,$00,$00
    .byte $cc,$aa,$aa,$aa,$cc,$00,$00,$00,$aa,$aa,$44,$44,$44,$00,$00,$00
    .byte $ee,$88,$aa,$aa,$ee,$00,$00,$00,$aa,$ee,$ee,$aa,$aa,$00,$00,$00
    .byte $ee,$aa,$aa,$aa,$ee,$00,$00,$00,$aa,$aa,$aa,$aa,$44,$00,$00,$00
    .byte $ee,$88,$ee,$22,$ee,$00,$00,$00,$ee,$88,$88,$88,$ee,$00,$00,$00
    .byte $ee,$44,$44,$44,$44,$00,$00,$00,$00,$00,$ee,$00,$00,$00,$00,$00
    .byte $00,$ee,$00,$ee,$00,$00,$00,$00,$ee,$00,$ee,$00,$ee,$00,$00,$00
GR
    .byte $07,$05,$05,$05,$07,$00,$00,$00,$02,$03,$02,$02,$07,$00,$00,$00
    .byte $07,$04,$07,$01,$07,$00,$00,$00,$07,$04,$07,$04,$07,$00,$00,$00
    .byte $05,$05,$07,$04,$04,$00,$00,$00,$07,$01,$07,$04,$07,$00,$00,$00
    .byte $07,$01,$07,$05,$07,$00,$00,$00,$07,$04,$02,$02,$02,$00,$00,$00
    .byte $07,$05,$07,$05,$07,$00,$00,$00,$07,$05,$07,$04,$07,$00,$00,$00
    .byte $00,$00,$07,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$05,$05,$07,$05,$00,$00,$00,$02,$07,$05,$07,$05,$00,$00,$00
    .byte $05,$07,$05,$07,$05,$00,$00,$00,$02,$07,$03,$06,$07,$00,$00,$00
    .byte $06,$05,$06,$05,$06,$00,$00,$00,$07,$04,$06,$04,$07,$00,$00,$00
    .byte $06,$05,$06,$05,$05,$00,$00,$00,$02,$05,$07,$05,$05,$00,$00,$00
    .byte $06,$05,$05,$05,$06,$00,$00,$00,$05,$05,$02,$02,$02,$00,$00,$00
    .byte $07,$04,$05,$05,$07,$00,$00,$00,$05,$07,$07,$05,$05,$00,$00,$00
    .byte $07,$05,$05,$05,$07,$00,$00,$00,$05,$05,$05,$05,$02,$00,$00,$00
    .byte $07,$04,$07,$01,$07,$00,$00,$00,$07,$04,$04,$04,$07,$00,$00,$00
    .byte $07,$02,$02,$02,$02,$00,$00,$00,$00,$00,$07,$00,$00,$00,$00,$00
    .byte $00,$07,$00,$07,$00,$00,$00,$00,$07,$00,$07,$00,$07,$00,$00,$00
GRH
    .byte $70,$50,$50,$50,$70,$00,$00,$00,$20,$30,$20,$20,$70,$00,$00,$00
    .byte $70,$40,$70,$10,$70,$00,$00,$00,$70,$40,$70,$40,$70,$00,$00,$00
    .byte $50,$50,$70,$40,$40,$00,$00,$00,$70,$10,$70,$40,$70,$00,$00,$00
    .byte $70,$10,$70,$50,$70,$00,$00,$00,$70,$40,$20,$20,$20,$00,$00,$00
    .byte $70,$50,$70,$50,$70,$00,$00,$00,$70,$50,$70,$40,$70,$00,$00,$00
    .byte $00,$00,$70,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$50,$50,$70,$50,$00,$00,$00,$20,$70,$50,$70,$50,$00,$00,$00
    .byte $50,$70,$50,$70,$50,$00,$00,$00,$20,$70,$30,$60,$70,$00,$00,$00
    .byte $60,$50,$60,$50,$60,$00,$00,$00,$70,$40,$60,$40,$70,$00,$00,$00
    .byte $60,$50,$60,$50,$50,$00,$00,$00,$20,$50,$70,$50,$50,$00,$00,$00
    .byte $60,$50,$50,$50,$60,$00,$00,$00,$50,$50,$20,$20,$20,$00,$00,$00
    .byte $70,$40,$50,$50,$70,$00,$00,$00,$50,$70,$70,$50,$50,$00,$00,$00
    .byte $70,$50,$50,$50,$70,$00,$00,$00,$50,$50,$50,$50,$20,$00,$00,$00
    .byte $70,$40,$70,$10,$70,$00,$00,$00,$70,$40,$40,$40,$70,$00,$00,$00
    .byte $70,$20,$20,$20,$20,$00,$00,$00,$00,$00,$70,$00,$00,$00,$00,$00
    .byte $00,$70,$00,$70,$00,$00,$00,$00,$70,$00,$70,$00,$70,$00,$00,$00
StartNode
    .byte $11,$00,$13
NX
    .byte $14,$3c,$64,$8c,$14,$3c,$64,$8c,$14,$3c,$64,$8c,$14,$3c,$64,$8c
    .byte $14,$3c,$64,$8c
NY
    .byte $1a,$1a,$1a,$1a,$3e,$3e,$3e,$3e,$62,$62,$62,$62,$86,$86,$86,$86
    .byte $ae,$ae,$ae,$ae
Targets
    .byte $03,$08,$0f,$11
StockBits
    .byte $01,$02,$04
SlowRates
    .byte $08,$08,$0b,$0b
Rival1Rates
    .byte $05,$05,$08,$08
Rival2Rates
    .byte $04,$04,$07,$07
StickBits
    .byte $80,$40,$10,$20
RowY
    .byte $1a,$3e,$62,$86,$ae
ColX
    .byte $14,$3c,$64,$8c
HMask
    .byte $07,$05,$07,$02,$07
VMask
    .byte $0f,$0b,$0e,$0f
XMask
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$01,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11
    .byte $11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11
    .byte $11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$12,$22,$22,$22
    .byte $22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22
    .byte $22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22
    .byte $22,$22,$22,$22,$24,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44
    .byte $44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44
    .byte $44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$40,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
YMask
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$01,$11,$11,$11,$11,$11
    .byte $11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11
    .byte $11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$12,$22
    .byte $22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22
    .byte $22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22,$22
    .byte $22,$22,$24,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44
    .byte $44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44,$44
    .byte $44,$44,$44,$44,$44,$44,$48,$88,$88,$88,$88,$88,$88,$88,$88,$88
    .byte $88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88
    .byte $88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$88,$80,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
NearX
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$40,$40
    .byte $40,$40,$40,$40,$00,$50,$50,$50,$50,$50,$50,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$41,$41,$41,$41,$41,$41,$01,$51,$51,$51
    .byte $51,$51,$51,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$42,$42
    .byte $42,$42,$42,$42,$02,$52,$52,$52,$52,$52,$52,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$43,$43,$43,$43,$43,$43,$03,$53,$53,$53
    .byte $53,$53,$53,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
NearY
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$40,$40,$40,$40,$40,$40,$40,$40,$00,$50,$50,$50,$50,$50
    .byte $50,$50,$50,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$41,$41,$41,$41,$41,$41,$41,$41,$01,$51
    .byte $51,$51,$51,$51,$51,$51,$51,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$42,$42,$42,$42,$42,$42
    .byte $42,$42,$02,$52,$52,$52,$52,$52,$52,$52,$52,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$43,$43
    .byte $43,$43,$43,$43,$43,$43,$03,$53,$53,$53,$53,$53,$53,$53,$53,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$44,$44,$44,$44,$44,$44,$44,$44,$04,$54
    .byte $54,$54,$54,$54,$54,$54,$54,$80,$80,$80,$80,$80,$80,$80,$80,$80
GoalOffset
    .byte $00,$14,$28,$3c
NextHop
    .byte $01,$02,$03,$03,$00,$01,$07,$03,$04,$05,$06,$07,$08,$0e,$0a,$0b
    .byte $0c,$0d,$0e,$0f,$04,$00,$01,$02,$08,$04,$0a,$06,$08,$08,$09,$0a
    .byte $08,$0e,$0a,$0b,$0c,$10,$0e,$0f,$01,$02,$03,$07,$05,$09,$07,$0b
    .byte $09,$0a,$0b,$0f,$08,$0e,$0a,$0f,$11,$12,$13,$0f,$04,$00,$01,$07
    .byte $08,$04,$0a,$06,$0c,$08,$0e,$0a,$10,$11,$0d,$13,$11,$11,$11,$12
NextHop2
    .byte $01,$02,$03,$03,$05,$01,$07,$03,$09,$0a,$0b,$07,$08,$0e,$0a,$0b
    .byte $11,$12,$13,$0f,$04,$05,$01,$07,$08,$09,$0a,$0b,$08,$08,$09,$0a
    .byte $08,$11,$0a,$0b,$0c,$10,$11,$12,$04,$05,$03,$07,$08,$09,$0a,$0b
    .byte $09,$0a,$0b,$0f,$08,$0e,$0a,$0f,$11,$12,$13,$0f,$04,$05,$03,$07
    .byte $08,$09,$0a,$0b,$0c,$0a,$0e,$0f,$10,$11,$12,$13,$11,$11,$11,$12
RankHighTable
    .byte $b4,$b4,$b4,$6c,$b4,$b4,$9c,$6c,$8d,$b4,$9c,$6c,$87,$93,$93,$6c
    .byte $87,$93,$63,$63
RankLow
    .byte $2d,$c9,$d2,$72,$2d,$39,$1e,$72,$2d,$39,$1e,$1e,$27,$1b,$1b,$1e
    .byte $27,$1b,$1b,$1e
RankHighNear
    .byte $b1,$b4,$e4,$d8,$b1,$b1,$b4,$d8,$8d,$b1,$b4,$d8,$8d,$93,$93,$72
    .byte $27,$27,$4b,$4b
RankLowNear
    .byte $b1,$b1,$e4,$d8,$8d,$b1,$b1,$d8,$2d,$2d,$2d,$c6,$2d,$27,$27,$1e
    .byte $27,$27,$27,$1b
CPUProfileBits
    .byte $00,$01,$02
Patrol
    .byte $01,$02,$01,$07,$00,$09,$07,$03,$0c,$08,$06,$0f,$08,$11,$12,$13
    .byte $11,$0d,$11,$0f
ReadyChars
    .byte $58,$58,$90,$88,$98,$a0,$a8,$58,$58,$58
OverChars
    .byte $b0,$98,$b8,$88,$58,$c0,$c8,$88,$90,$58
ScoreChars
    .byte $58,$58,$d0,$d8,$c0,$90,$88,$58,$58,$58
BestChars
    .byte $58,$58,$58,$80,$88,$d0,$e0,$58,$58,$58
LogicEnd
    echo "LogicEnd",LogicEnd
    echo "RAMEnd",RAMEnd
    org $ff80
ToRender
    sta $fff7
    jmp $f000
ToUpdate
    sta $fff6
    jmp Update
    org $ff90
ResetGate
    sta $fff6
    jmp $f000
    org $ff98
ToRender2
    sta $fff8
    jmp $f000
    org $ffa0
ToTitle
    sta $fff9
    jmp $f000
    org $fffc
    .word ResetGate,ResetGate
