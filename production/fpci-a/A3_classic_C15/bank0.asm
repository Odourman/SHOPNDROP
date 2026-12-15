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
    lda #3
    sta lives
    lda #$ff
    sta minTimer
    lda #1
    sta runFlag
    lda #0
    sta profile
    lda #1
    sta demo
    ldx #2
InitActors
    lda StartX,x
    sta px,x
    lda StartY,x
    sta py,x
    lda #0
    sta route,x
    sta phase,x
    sta dir,x
    dex
    bpl InitActors
    lda #0
    sta owner
    sta owner+1
    sta owner+2
    jsr ComputeStock
    jmp FrameStart
    org $f100
Update
    ; Renderer returns at first blank overscan line, 30-ish lines total.
    lda #26
    sta $296
    inc frame
    lda #0
    sta newEvent
    sta contactDuring
    jsr CaptureOldAxes
    lda runFlag
    beq NoMove
    jsr MovePlayer
    lda #1
    sta actorIndex
ActorMoveLoop
    jsr MoveActor
    inc actorIndex
    lda actorIndex
    cmp #3
    bne ActorMoveLoop
NoMove
    jsr CheckContact
    jsr ReadFire
    jsr ComputeStock
    lda $285
    and #$80
    beq TimerOK
    inc timerFault
TimerOK
    lda $284
    cmp minTimer
    bcs Wait
    sta minTimer
Wait
    lda $284
    bne Wait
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
    lda #47
    sta $296
    jsr BuildHUD
    lda stock
    and #1
    bne TVPresent
    jmp ToRender
TVPresent
    jmp ToRender2
; Direct active-low SWCHA P0 steering, exact Full Loop edges.
; All three vertical columns are continuous. Horizontal connections are row-specific.
; Diagonal policy: horizontal first if legal, then vertical. Neutral/blocked resets phase.
MovePlayer
    lda $0280
    sta scratch
    and #$80
    bne TryLeft
    lda px
    cmp #124
    bcs TryLeft
    ldx #0
    jsr CanHorizontal
    bcc TryLeft
    ldy #0
    beq PlayerPace
TryLeft
    lda scratch
    and #$40
    bne TryUp
    lda px
    cmp #36
    beq TryUp
    ldx #1
    jsr CanHorizontal
    bcc TryUp
    ldy #1
    bne PlayerPace
TryUp
    lda scratch
    and #$10
    bne TryDown
    lda py
    cmp #26
    beq TryDown
    jsr CanVertical
    bcc TryDown
    ldy #2
    bne PlayerPace
TryDown
    lda scratch
    and #$20
    bne PlayerStop
    lda py
    cmp #174
    beq PlayerStop
    jsr CanVertical
    bcc PlayerStop
    ldy #3
PlayerPace
    sty dir
    lda SlowRates,y
    clc
    adc phase
    cmp #12
    bcc PlayerSave
    sbc #12
    sta phase
    tya
    beq PlayerRight
    cmp #1
    beq PlayerLeft
    cmp #2
    beq PlayerUp
    inc py
    rts
PlayerRight
    inc px
    rts
PlayerLeft
    dec px
    rts
PlayerUp
    dec py
    rts
PlayerStop
    lda #0
PlayerSave
    sta phase
    rts
CanVertical
    lda px
    cmp #36
    beq LegalMove
    cmp #80
    beq LegalMove
    cmp #124
    beq LegalMove
    clc
    rts
CanHorizontal
    lda py
    cmp #26
    beq LegalMove
    cmp #44
    beq LegalMove
    cmp #152
    beq LegalMove
    cmp #174
    beq LegalMove
    cmp #80
    beq HorizontalRightOnly
    cmp #116
    beq HorizontalLeftOnly
    clc
    rts
HorizontalRightOnly
    lda px
    cmp #80
    bcc IllegalMove
    ; no left into missing edge at x80
    bne LegalMove
    cpx #0
    beq LegalMove
    clc
    rts
HorizontalLeftOnly
    lda px
    cmp #80
    bcc LegalMove
    bne IllegalMove
    cpx #1
    beq LegalMove
IllegalMove
    clc
    rts
LegalMove
    sec
    rts
; Route target = next node in actor's route table. Each table holds final repeat of starting node.
MoveActor
    ldx actorIndex
    lda route,x
    clc
    adc PathOffset,x
    tay
    lda PathNodes+1,y
    sta endNode
    tay
    lda NX,y
    cmp px,x
    bne Horizontal
    lda NY,y
    cmp py,x
    beq Arrived
    bcc Up
    lda #3
    bne SetDir
Up
    lda #2
    bne SetDir
Horizontal
    bcc Left
    lda #0
    beq SetDir
Left
    lda #1
SetDir
    sta dir,x
    ; C15 player 6/10, C17 player 8/14 units per 12 frames. Rivals independent slower cadences.
    tay
    lda profile
    beq Slow
    lda FastRates,y
    bne Rate
Slow
    lda SlowRates,y
Rate
    cpx #0
    beq Pace
    cpx #1
    beq Rival1
    ; second rival slower than rival1 horizontally, independent phase
    lda Rival2Rates,y
    bne Pace
Rival1
    lda Rival1Rates,y
Pace
    clc
    adc phase,x
    cmp #12
    bcc SavePhase
    sec
    sbc #12
    sta phase,x
StepAgain
    tya
    beq RightStep
    cmp #1
    beq LeftStep
    cmp #2
    beq UpStep
    inc py,x
    jmp CheckArrival
RightStep
    inc px,x
    jmp CheckArrival
LeftStep
    dec px,x
    jmp CheckArrival
UpStep
    dec py,x
CheckArrival
    ldy endNode
    lda NX,y
    cmp px,x
    bne MaybeSecond
    lda NY,y
    cmp py,x
    bne MaybeSecond
    jmp Arrived
MaybeSecond
    lda phase,x
    cmp #12
    bcc MoveDone
    sec
    sbc #12
    sta phase,x
    ldy dir,x
    jmp StepAgain
Arrived
    lda phase,x
    cmp #12
    bcc PhaseOK
    sec
    sbc #12
    sta phase,x
PhaseOK
    inc route,x
    lda route,x
    cmp PathLen,x
    bcc AtNode
    lda #0
    sta route,x
AtNode
    ; Diagnostic-only demo: scripted CPU arrival and player actions, no autonomous AI claim.
    lda demo
    beq MoveDone
    lda endNode
    ldy #3
FindTarget
    cmp Targets,y
    beq DemoAction
    dey
    bpl FindTarget
    rts
DemoAction
    cpx #0
    beq MoveDone
    sty target
    txa
    clc
    adc #1
    sta actorID
    jsr Transact
MoveDone
    rts
SavePhase
    sta phase,x
    rts
ComputeZone
    lda #$ff
    sta zone
    ldy #0
ZoneLoop
    ldx Targets,y
    lda NX,x
    sec
    sbc px
    jsr Abs
    cmp #7
    bcs ZoneNext
    lda NY,x
    sec
    sbc py
    jsr Abs
    cmp #9
    bcs ZoneNext
    ; same-axis adjacency on graph: actor must align with node x or y.
    lda NX,x
    cmp px
    beq ZoneFound
    lda NY,x
    cmp py
    bne ZoneNext
ZoneFound
    sty zone
    rts
ZoneNext
    iny
    cpy #4
    bne ZoneLoop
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
    lda fireInject
    beq PhysicalFire
    cmp #1
    beq Pressed
    bne Released
PhysicalFire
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
    jsr Transact
    rts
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
    lda #0
    sta load
    ldx #2
CountLoop
    lda owner,x
    cmp actorID
    bne CountNext
    inc load
CountNext
    dex
    bpl CountLoop
    rts
Transact
    jsr CountLoad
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
    bne TxDone
    jsr ScoreAdd
    lda #2
    sta newEvent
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
    lda #3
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
BuildHUD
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
    lda lives
    asl
    asl
    asl
    sta chars+8
    lda cargo
    asl
    asl
    asl
    clc
    adc #96
    sta chars+9
HudRows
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
    lda GFH,x
    sta scratch
    tya
    ora chars+2
    tax
    lda GF,x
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
    lda GFH,x
    sta scratch
    tya
    ora chars+7
    tax
    lda GF,x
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
    .byte $0e,$0a,$0a,$0a,$0e,$00,$00,$00,$04,$0c,$04,$04,$0e,$00,$00,$00
    .byte $0e,$02,$0e,$08,$0e,$00,$00,$00,$0e,$02,$0e,$02,$0e,$00,$00,$00
    .byte $0a,$0a,$0e,$02,$02,$00,$00,$00,$0e,$08,$0e,$02,$0e,$00,$00,$00
    .byte $0e,$08,$0e,$0a,$0e,$00,$00,$00,$0e,$02,$04,$04,$04,$00,$00,$00
    .byte $0e,$0a,$0e,$0a,$0e,$00,$00,$00,$0e,$0a,$0e,$02,$0e,$00,$00,$00
    .byte $00,$00,$0e,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $0e,$0a,$0a,$0e,$00,$00,$00,$00,$0e,$0e,$0a,$0e,$00,$00,$00,$00
    .byte $0e,$0e,$0e,$0e,$00,$00,$00,$00,$04,$0e,$0c,$06,$0e,$00,$00,$00
GFH
    .byte $e0,$a0,$a0,$a0,$e0,$00,$00,$00,$40,$c0,$40,$40,$e0,$00,$00,$00
    .byte $e0,$20,$e0,$80,$e0,$00,$00,$00,$e0,$20,$e0,$20,$e0,$00,$00,$00
    .byte $a0,$a0,$e0,$20,$20,$00,$00,$00,$e0,$80,$e0,$20,$e0,$00,$00,$00
    .byte $e0,$80,$e0,$a0,$e0,$00,$00,$00,$e0,$20,$40,$40,$40,$00,$00,$00
    .byte $e0,$a0,$e0,$a0,$e0,$00,$00,$00,$e0,$a0,$e0,$20,$e0,$00,$00,$00
    .byte $00,$00,$e0,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $e0,$a0,$a0,$e0,$00,$00,$00,$00,$e0,$e0,$a0,$e0,$00,$00,$00,$00
    .byte $e0,$e0,$e0,$e0,$00,$00,$00,$00,$40,$e0,$c0,$60,$e0,$00,$00,$00
GR
    .byte $07,$05,$05,$05,$07,$00,$00,$00,$02,$03,$02,$02,$07,$00,$00,$00
    .byte $07,$04,$07,$01,$07,$00,$00,$00,$07,$04,$07,$04,$07,$00,$00,$00
    .byte $05,$05,$07,$04,$04,$00,$00,$00,$07,$01,$07,$04,$07,$00,$00,$00
    .byte $07,$01,$07,$05,$07,$00,$00,$00,$07,$04,$02,$02,$02,$00,$00,$00
    .byte $07,$05,$07,$05,$07,$00,$00,$00,$07,$05,$07,$04,$07,$00,$00,$00
    .byte $00,$00,$07,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $07,$05,$05,$07,$00,$00,$00,$00,$07,$07,$05,$07,$00,$00,$00,$00
    .byte $07,$07,$07,$07,$00,$00,$00,$00,$02,$07,$03,$06,$07,$00,$00,$00
GRH
    .byte $70,$50,$50,$50,$70,$00,$00,$00,$20,$30,$20,$20,$70,$00,$00,$00
    .byte $70,$40,$70,$10,$70,$00,$00,$00,$70,$40,$70,$40,$70,$00,$00,$00
    .byte $50,$50,$70,$40,$40,$00,$00,$00,$70,$10,$70,$40,$70,$00,$00,$00
    .byte $70,$10,$70,$50,$70,$00,$00,$00,$70,$40,$20,$20,$20,$00,$00,$00
    .byte $70,$50,$70,$50,$70,$00,$00,$00,$70,$50,$70,$40,$70,$00,$00,$00
    .byte $00,$00,$70,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $70,$50,$50,$70,$00,$00,$00,$00,$70,$70,$50,$70,$00,$00,$00,$00
    .byte $70,$70,$70,$70,$00,$00,$00,$00,$20,$70,$30,$60,$70,$00,$00,$00
StartX
    .byte $50,$24,$7c
StartY
    .byte $98,$1a,$2c
PathOffset
    .byte $00,$0f,$22
PathLen
    .byte $0e,$12,$06
PathNodes
    .byte $0a,$0d,$11,$0b,$08,$05,$02,$0f,$0c,$0e,$00,$03,$06,$07,$0a,$0e
    .byte $00,$03,$06,$09,$10,$0d,$0a,$0b,$11,$0d,$10,$09,$06,$03,$00,$0e
    .byte $0c,$0e,$02,$05,$04,$01,$0c,$0f,$02
NX
    .byte $24,$50,$7c,$24,$50,$7c,$24,$50,$7c,$24,$50,$7c,$50,$50,$24,$7c
    .byte $24,$7c
NY
    .byte $2c,$2c,$2c,$50,$50,$50,$74,$74,$74,$98,$98,$98,$1a,$ae,$1a,$1a
    .byte $ae,$ae
Targets
    .byte $02,$03,$0b,$0d
StockBits
    .byte $01,$02,$04
SlowRates
    .byte $06,$06,$0a,$0a
FastRates
    .byte $08,$08,$0e,$0e
Rival1Rates
    .byte $05,$05,$08,$08
Rival2Rates
    .byte $04,$04,$07,$07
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
    org $fffc
    .word ResetGate,ResetGate
