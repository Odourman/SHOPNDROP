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
    lda goal2
    sta temp
    asl
    asl
    asl
    sec
    sbc temp
    sta temp
    lda goal1
    cmp #$ff
    bne HaveSecondary
    lda #6
HaveSecondary
    clc
    adc temp
    lsr
    tax
    lda PolicyLo,x
    sta ptr
    lda PolicyHi,x
    sta ptr+1
    ldy pairid
    lda (ptr),y
    bcc LowNibble
    lsr
    lsr
    lsr
    lsr
LowNibble
    and #15
    tax
    lda DictLo,y
    sta ptr
    lda DictHi,y
    sta ptr+1
    txa
    tay
    lda (ptr),y
    jmp PlanReturn
PolicyLo
    .byte <Policy0,<Policy1,<Policy2,<Policy3,<Policy4,<Policy5,<Policy6,<Policy7,<Policy8,<Policy9,<Policy10,<Policy11,<Policy12,<Policy13,<Policy14,<Policy15,<Policy16,<Policy17,<Policy18,<Policy19,<Policy20
PolicyHi
    .byte >Policy0,>Policy1,>Policy2,>Policy3,>Policy4,>Policy5,>Policy6,>Policy7,>Policy8,>Policy9,>Policy10,>Policy11,>Policy12,>Policy13,>Policy14,>Policy15,>Policy16,>Policy17,>Policy18,>Policy19,>Policy20
Policy0
    .byte $55,$00,$01,$00,$01,$01,$01,$01,$01,$00,$00,$33,$41,$33,$30,$10
    .byte $20,$20,$40,$11,$44,$00,$00,$00,$20,$10,$00,$00,$01,$00,$00,$00
    .byte $00,$00,$01,$22,$00,$00,$00,$00,$11,$10,$22,$00,$00,$00,$00,$00
    .byte $00,$33,$00,$00,$00,$11,$00,$00,$00,$11,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$33,$00,$00,$00,$11,$11,$00,$00,$00,$00,$00,$00,$00
Policy1
    .byte $55,$00,$01,$00,$01,$33,$01,$01,$33,$00,$00,$33,$41,$33,$30,$56
    .byte $20,$20,$45,$11,$44,$00,$00,$00,$20,$42,$00,$00,$01,$00,$55,$11
    .byte $23,$00,$01,$04,$00,$00,$22,$42,$11,$10,$13,$00,$34,$01,$12,$01
    .byte $31,$24,$00,$33,$11,$11,$00,$00,$22,$11,$00,$23,$01,$12,$00,$00
    .byte $00,$00,$33,$00,$00,$00,$11,$11,$00,$00,$02,$00,$00,$00,$00
Policy2
    .byte $55,$00,$00,$00,$00,$03,$00,$00,$03,$00,$00,$03,$04,$23,$23,$21
    .byte $12,$12,$14,$01,$44,$00,$00,$00,$02,$01,$00,$00,$10,$00,$05,$01
    .byte $02,$00,$00,$20,$00,$00,$02,$04,$11,$11,$21,$00,$00,$00,$00,$00
    .byte $03,$32,$00,$03,$01,$11,$00,$00,$02,$11,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$33,$00,$00,$00,$01,$01,$10,$10,$10,$10,$10,$10,$10
Policy3
    .byte $15,$20,$50,$10,$10,$00,$10,$10,$10,$00,$10,$70,$00,$02,$00,$30
    .byte $00,$00,$00,$10,$04,$20,$50,$00,$00,$00,$00,$20,$00,$00,$00,$00
    .byte $00,$10,$40,$00,$00,$00,$00,$00,$01,$40,$10,$00,$00,$00,$00,$20
    .byte $40,$02,$00,$20,$30,$01,$00,$10,$30,$01,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$03,$10,$30,$10,$30,$00,$00,$00,$00,$00,$00,$00,$00
Policy4
    .byte $10,$22,$55,$30,$10,$00,$10,$50,$10,$00,$13,$77,$00,$41,$91,$33
    .byte $02,$87,$02,$11,$00,$22,$55,$01,$01,$00,$00,$20,$00,$00,$20,$40
    .byte $60,$30,$14,$00,$00,$10,$60,$00,$21,$04,$11,$00,$10,$40,$60,$22
    .byte $54,$10,$00,$21,$33,$40,$00,$12,$33,$00,$00,$10,$40,$50,$00,$00
    .byte $00,$00,$00,$11,$33,$11,$33,$00,$00,$00,$00,$00,$00,$00,$00
Policy5
    .byte $00,$22,$55,$00,$00,$00,$00,$55,$00,$00,$33,$77,$00,$11,$11,$33
    .byte $22,$77,$22,$11,$00,$22,$55,$12,$11,$00,$00,$00,$00,$00,$11,$44
    .byte $66,$00,$00,$00,$00,$22,$66,$00,$11,$11,$11,$00,$11,$00,$05,$23
    .byte $22,$00,$00,$11,$33,$44,$00,$22,$33,$00,$00,$11,$00,$04,$00,$00
    .byte $00,$00,$00,$11,$33,$11,$33,$00,$00,$00,$00,$00,$00,$00,$00
Policy6
    .byte $00,$22,$55,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$02,$02,$22
    .byte $01,$01,$01,$00,$00,$22,$55,$00,$00,$00,$00,$02,$00,$00,$00,$00
    .byte $00,$00,$04,$00,$00,$00,$00,$00,$01,$04,$11,$00,$00,$00,$00,$22
    .byte $24,$00,$00,$11,$33,$00,$00,$12,$33,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$11,$33,$00,$00,$00,$01,$01,$01,$01,$01,$01,$01
Policy7
    .byte $24,$01,$01,$45,$23,$24,$44,$23,$24,$00,$54,$91,$21,$97,$64,$54
    .byte $66,$53,$43,$11,$31,$14,$10,$33,$22,$42,$22,$11,$31,$00,$34,$12
    .byte $11,$44,$23,$22,$00,$43,$21,$11,$44,$32,$22,$00,$22,$22,$11,$44
    .byte $33,$33,$00,$44,$12,$11,$00,$33,$21,$11,$00,$44,$22,$11,$00,$00
    .byte $00,$00,$11,$22,$11,$33,$11,$11,$44,$22,$22,$44,$22,$22,$00
Policy8
    .byte $33,$55,$33,$45,$23,$33,$44,$23,$33,$00,$56,$9a,$27,$97,$64,$56
    .byte $66,$53,$45,$11,$21,$54,$30,$33,$22,$32,$22,$11,$21,$00,$34,$16
    .byte $23,$44,$23,$33,$00,$43,$27,$32,$44,$32,$45,$00,$22,$62,$32,$44
    .byte $33,$54,$00,$44,$11,$23,$00,$33,$21,$32,$00,$44,$22,$32,$00,$00
    .byte $00,$00,$11,$22,$11,$33,$11,$11,$44,$22,$22,$44,$22,$22,$00
Policy9
    .byte $23,$05,$03,$44,$22,$23,$44,$22,$23,$00,$75,$29,$32,$89,$56,$75
    .byte $66,$45,$64,$01,$12,$45,$03,$33,$22,$23,$22,$11,$12,$00,$33,$11
    .byte $12,$44,$22,$23,$00,$44,$22,$13,$44,$33,$24,$00,$22,$22,$13,$44
    .byte $33,$35,$00,$44,$11,$12,$00,$33,$22,$13,$00,$44,$22,$13,$00,$00
    .byte $00,$00,$21,$02,$01,$43,$21,$21,$54,$32,$32,$44,$32,$32,$10
Policy10
    .byte $12,$30,$40,$34,$62,$62,$34,$62,$52,$00,$14,$41,$51,$47,$74,$84
    .byte $36,$63,$73,$10,$11,$21,$20,$23,$32,$52,$12,$21,$41,$00,$23,$31
    .byte $51,$34,$42,$52,$00,$13,$31,$51,$24,$42,$62,$00,$12,$32,$41,$34
    .byte $43,$63,$00,$24,$31,$51,$00,$13,$31,$41,$00,$14,$32,$61,$00,$00
    .byte $00,$00,$11,$20,$10,$13,$31,$31,$24,$42,$42,$24,$42,$42,$00
Policy11
    .byte $30,$52,$32,$32,$54,$65,$32,$54,$55,$00,$65,$a5,$76,$46,$98,$8a
    .byte $35,$87,$77,$11,$10,$43,$24,$22,$35,$55,$11,$24,$44,$00,$21,$63
    .byte $54,$32,$54,$55,$00,$12,$73,$56,$23,$54,$66,$00,$11,$43,$44,$33
    .byte $54,$66,$00,$21,$33,$55,$00,$12,$43,$44,$00,$11,$43,$66,$00,$00
    .byte $00,$00,$11,$22,$11,$11,$53,$33,$22,$44,$44,$22,$44,$44,$00
Policy12
    .byte $33,$55,$33,$22,$55,$55,$22,$55,$55,$00,$55,$59,$66,$66,$88,$aa
    .byte $55,$77,$77,$11,$22,$55,$33,$22,$44,$55,$11,$33,$44,$00,$11,$44
    .byte $44,$22,$55,$55,$00,$22,$55,$66,$33,$66,$66,$00,$11,$56,$44,$33
    .byte $66,$66,$00,$11,$44,$55,$00,$22,$55,$44,$00,$11,$53,$66,$00,$00
    .byte $00,$00,$11,$22,$11,$11,$33,$33,$22,$44,$44,$22,$44,$44,$00
Policy13
    .byte $00,$22,$22,$22,$44,$55,$22,$44,$55,$00,$12,$46,$58,$45,$7a,$89
    .byte $34,$69,$77,$00,$01,$22,$22,$22,$33,$55,$11,$22,$44,$00,$11,$33
    .byte $44,$22,$44,$55,$00,$12,$33,$56,$23,$44,$66,$00,$11,$33,$44,$33
    .byte $44,$66,$00,$11,$33,$55,$00,$12,$33,$44,$00,$11,$33,$66,$00,$00
    .byte $00,$00,$00,$11,$12,$12,$34,$34,$23,$45,$45,$23,$45,$44,$01
Policy14
    .byte $01,$23,$24,$23,$46,$77,$01,$01,$01,$00,$51,$54,$65,$64,$87,$bb
    .byte $20,$70,$20,$11,$01,$32,$42,$22,$53,$66,$00,$02,$00,$00,$12,$33
    .byte $77,$01,$44,$01,$00,$21,$33,$77,$10,$44,$10,$00,$11,$33,$77,$22
    .byte $44,$22,$00,$12,$33,$00,$00,$21,$33,$00,$00,$11,$33,$00,$00,$00
    .byte $00,$00,$11,$22,$11,$11,$33,$33,$22,$44,$66,$00,$00,$00,$00
Policy15
    .byte $33,$55,$33,$23,$55,$77,$01,$55,$01,$00,$56,$9a,$67,$64,$89,$bb
    .byte $20,$78,$20,$11,$21,$54,$32,$22,$43,$66,$00,$32,$00,$00,$12,$44
    .byte $77,$03,$01,$00,$00,$21,$54,$77,$12,$60,$10,$00,$11,$54,$77,$32
    .byte $25,$22,$00,$12,$33,$00,$00,$21,$33,$00,$00,$11,$33,$00,$00,$00
    .byte $00,$00,$11,$22,$11,$11,$35,$33,$22,$44,$66,$00,$00,$00,$00
Policy16
    .byte $03,$25,$23,$22,$45,$77,$00,$05,$00,$00,$25,$65,$86,$56,$a8,$bb
    .byte $12,$17,$12,$01,$12,$25,$23,$22,$34,$66,$00,$23,$00,$00,$11,$34
    .byte $77,$00,$40,$00,$00,$22,$35,$77,$11,$46,$11,$00,$11,$35,$77,$22
    .byte $42,$22,$00,$11,$33,$00,$00,$22,$33,$00,$00,$11,$33,$00,$00,$00
    .byte $00,$00,$01,$12,$21,$21,$43,$43,$32,$54,$66,$10,$10,$10,$10
Policy17
    .byte $10,$62,$12,$32,$84,$47,$30,$70,$40,$10,$11,$84,$15,$44,$b7,$4b
    .byte $30,$b0,$30,$20,$10,$42,$02,$22,$63,$26,$10,$50,$10,$10,$21,$63
    .byte $17,$30,$60,$20,$10,$11,$73,$17,$20,$70,$20,$10,$11,$63,$17,$32
    .byte $72,$32,$10,$21,$53,$10,$10,$11,$63,$10,$10,$11,$63,$10,$10,$10
    .byte $10,$10,$10,$21,$11,$11,$53,$13,$22,$64,$26,$20,$60,$20,$20
Policy18
    .byte $30,$54,$30,$32,$87,$32,$32,$77,$32,$11,$65,$a9,$72,$46,$bd,$65
    .byte $35,$bb,$54,$22,$10,$46,$01,$22,$66,$24,$11,$55,$13,$11,$21,$65
    .byte $31,$32,$66,$32,$11,$12,$78,$21,$23,$77,$52,$11,$11,$66,$21,$33
    .byte $77,$43,$11,$21,$55,$31,$11,$12,$66,$21,$11,$11,$66,$21,$11,$11
    .byte $11,$11,$11,$22,$11,$11,$55,$11,$22,$66,$22,$22,$66,$22,$22
Policy19
    .byte $33,$55,$33,$22,$77,$33,$22,$77,$33,$11,$55,$99,$22,$66,$dd,$55
    .byte $55,$bb,$44,$22,$22,$55,$33,$22,$66,$33,$11,$55,$22,$11,$11,$55
    .byte $22,$22,$66,$33,$11,$22,$88,$33,$33,$77,$44,$11,$11,$66,$33,$33
    .byte $77,$55,$11,$11,$55,$22,$11,$22,$66,$33,$11,$11,$66,$33,$11,$11
    .byte $11,$11,$11,$22,$11,$11,$55,$11,$22,$66,$22,$22,$66,$22,$22
Policy20
    .byte $00,$44,$00,$22,$77,$22,$22,$77,$22,$11,$12,$8b,$13,$45,$bc,$47
    .byte $34,$aa,$36,$22,$01,$44,$00,$22,$66,$22,$11,$55,$11,$11,$11,$55
    .byte $11,$22,$66,$22,$11,$12,$78,$11,$23,$77,$22,$11,$11,$66,$11,$33
    .byte $77,$33,$11,$11,$55,$11,$11,$12,$66,$11,$11,$11,$66,$11,$11,$11
    .byte $11,$11,$00,$23,$00,$12,$56,$12,$23,$67,$23,$23,$67,$23,$22
DictLo
    .byte <Dict0,<Dict1,<Dict2,<Dict3,<Dict4,<Dict5,<Dict6,<Dict7,<Dict8,<Dict9,<Dict10,<Dict11,<Dict12,<Dict13,<Dict14,<Dict15
    .byte <Dict16,<Dict17,<Dict18,<Dict19,<Dict20,<Dict21,<Dict22,<Dict23,<Dict24,<Dict25,<Dict26,<Dict27,<Dict28,<Dict29,<Dict30,<Dict31
    .byte <Dict32,<Dict33,<Dict34,<Dict35,<Dict36,<Dict37,<Dict38,<Dict39,<Dict40,<Dict41,<Dict42,<Dict43,<Dict44,<Dict45,<Dict46,<Dict47
    .byte <Dict48,<Dict49,<Dict50,<Dict51,<Dict52,<Dict53,<Dict54,<Dict55,<Dict56,<Dict57,<Dict58,<Dict59,<Dict60,<Dict61,<Dict62,<Dict63
    .byte <Dict64,<Dict65,<Dict66,<Dict67,<Dict68,<Dict69,<Dict70,<Dict71,<Dict72,<Dict73,<Dict74,<Dict75,<Dict76,<Dict77,<Dict78
DictHi
    .byte >Dict0,>Dict1,>Dict2,>Dict3,>Dict4,>Dict5,>Dict6,>Dict7,>Dict8,>Dict9,>Dict10,>Dict11,>Dict12,>Dict13,>Dict14,>Dict15
    .byte >Dict16,>Dict17,>Dict18,>Dict19,>Dict20,>Dict21,>Dict22,>Dict23,>Dict24,>Dict25,>Dict26,>Dict27,>Dict28,>Dict29,>Dict30,>Dict31
    .byte >Dict32,>Dict33,>Dict34,>Dict35,>Dict36,>Dict37,>Dict38,>Dict39,>Dict40,>Dict41,>Dict42,>Dict43,>Dict44,>Dict45,>Dict46,>Dict47
    .byte >Dict48,>Dict49,>Dict50,>Dict51,>Dict52,>Dict53,>Dict54,>Dict55,>Dict56,>Dict57,>Dict58,>Dict59,>Dict60,>Dict61,>Dict62,>Dict63
    .byte >Dict64,>Dict65,>Dict66,>Dict67,>Dict68,>Dict69,>Dict70,>Dict71,>Dict72,>Dict73,>Dict74,>Dict75,>Dict76,>Dict77,>Dict78
Dict0
    .byte $41,$4f,$61,$63,$6f,$f1
Dict1
    .byte $31,$3f,$51,$5f,$71,$73,$7f
Dict2
    .byte $41,$4f,$81,$83,$8f,$f1
Dict3
    .byte $31,$3f,$71,$7f,$91,$9f
Dict4
    .byte $41,$4f,$61,$6f,$81,$83,$8f,$a1,$af
Dict5
    .byte $51,$5f,$71,$73,$7f,$b1,$bf,$ff
Dict6
    .byte $61,$6f,$a1,$af,$ff
Dict7
    .byte $71,$7f,$91,$9f,$b1,$b3,$bf,$df
Dict8
    .byte $81,$8f,$a1,$a3,$af,$ff
Dict9
    .byte $af,$ff
Dict10
    .byte $0c,$40,$4c,$4f,$60,$62,$64,$6c
Dict11
    .byte $1c,$30,$3c,$3f,$50,$52,$5c,$5f,$70,$72,$74,$7c
Dict12
    .byte $2c,$40,$42,$4c,$4f,$80,$82,$84,$8c
Dict13
    .byte $30,$32,$3c,$3f,$70,$7c,$7f,$90,$9c,$9f
Dict14
    .byte $40,$42,$4c,$4f,$60,$6c,$6f,$80,$82,$84,$8c,$a0,$ac,$af
Dict15
    .byte $50,$52,$5c,$5f,$70,$72,$74,$7c,$b0,$bc,$bf,$ff
Dict16
    .byte $60,$6c,$6f,$a0,$ac,$af,$ff
Dict17
    .byte $70,$7c,$7f,$90,$9c,$9f,$b0,$b2,$b4,$bc,$dc,$df
Dict18
    .byte $80,$8c,$8f,$a0,$a2,$a4,$ac,$ff
Dict19
    .byte $ac,$af,$ff
Dict20
    .byte $4f,$61,$65,$6f,$f1
Dict21
    .byte $31,$3f,$51,$5f,$71,$75,$7f
Dict22
    .byte $41,$4f,$81,$85,$8f,$f1
Dict23
    .byte $31,$3f,$7f,$9f
Dict24
    .byte $41,$4f,$6f,$81,$85,$8f,$af
Dict25
    .byte $51,$5f,$71,$75,$7f,$bf,$ff
Dict26
    .byte $6f,$af,$ff
Dict27
    .byte $7f,$9f,$b1,$b5,$bf,$df
Dict28
    .byte $8f,$a1,$a5,$af,$ff
Dict29
    .byte $af,$ff
Dict30
    .byte $30,$74,$7f,$94,$9f,$f4
Dict31
    .byte $40,$64,$6f,$80,$84,$a4,$af
Dict32
    .byte $50,$70,$74,$7f,$b4,$bf,$f4,$ff
Dict33
    .byte $64,$6f,$a4,$af,$ff
Dict34
    .byte $74,$7f,$94,$9f,$b0,$b6,$df
Dict35
    .byte $84,$8f,$a0,$a6,$af,$ff
Dict36
    .byte $af,$ff
Dict37
    .byte $31,$73,$7f,$93,$9f
Dict38
    .byte $41,$63,$6f,$81,$83,$85,$8f,$a3,$af
Dict39
    .byte $51,$71,$73,$75,$7f,$b3,$bf,$ff
Dict40
    .byte $63,$6f,$a3,$af,$ff
Dict41
    .byte $73,$7f,$93,$9f,$b1,$b3,$b5,$df
Dict42
    .byte $83,$8f,$a1,$a3,$a5,$a7,$ff
Dict43
    .byte $af,$ff
Dict44
    .byte $32,$7f,$9f,$f2,$f4
Dict45
    .byte $42,$64,$6f,$82,$84,$8f,$af
Dict46
    .byte $52,$72,$74,$7f,$bf,$f2,$f4,$ff
Dict47
    .byte $62,$64,$6f,$af,$ff
Dict48
    .byte $72,$74,$7f,$9f,$b2,$b4,$b8,$df
Dict49
    .byte $82,$84,$8f,$a2,$a4,$a8,$ff
Dict50
    .byte $af,$ff
Dict51
    .byte $63,$a7,$af,$f7,$ff
Dict52
    .byte $73,$97,$9f,$b3,$b7,$df
Dict53
    .byte $83,$a3,$a7,$af,$f7,$ff
Dict54
    .byte $af,$ff
Dict55
    .byte $64,$a6,$af,$ff
Dict56
    .byte $74,$96,$9f,$b4,$b6,$b8,$df
Dict57
    .byte $84,$a4,$a6,$a8,$ff
Dict58
    .byte $af,$ff
Dict59
    .byte $65,$af,$f5,$f7,$ff
Dict60
    .byte $75,$97,$9f,$b5,$b7,$bf,$df
Dict61
    .byte $85,$a5,$a7,$af,$f5,$f7,$ff
Dict62
    .byte $af,$ff
Dict63
    .byte $a6,$ff
Dict64
    .byte $a7,$ff
Dict65
    .byte $a8,$ff
Dict66
    .byte $1f,$31,$3f,$ff
Dict67
    .byte $0f,$2f,$41,$4f
Dict68
    .byte $1f,$51,$5f,$ff
Dict69
    .byte $0f,$41,$4f,$61,$6f
Dict70
    .byte $1f,$31,$3f,$51,$5f,$71,$7f
Dict71
    .byte $2f,$41,$4f,$81,$8f
Dict72
    .byte $31,$3f,$71,$7f,$91,$9f
Dict73
    .byte $41,$4f,$61,$6f,$81,$8f,$a1,$af
Dict74
    .byte $51,$5f,$71,$7f,$b1,$bf,$ff
Dict75
    .byte $61,$6f,$a1,$af,$ff
Dict76
    .byte $71,$7f,$91,$9f,$b1,$bf,$d1,$df
Dict77
    .byte $81,$8f,$a1,$af,$ff
Dict78
    .byte $a1,$af,$ff
    echo "PLAN_POLICY_END ",*
    org $fa00
TerminalEntry
    lda fatalAge
    cmp #48
    bcc TerminalExplosion
    jmp ResultVisible
TerminalExplosion
    lda face
    sta $0c
    lda temp
    sta $07
    lda #$0e
    sta $06
    lda #0
    sta next0
    sta next1
TerminalLine
    sta $02
    lda next0
    sta $1b
    lda next1
    sta $1c
    iny
    cpy #192
    beq TerminalEndJump
    tya
    sec
    sbc py
    cmp #12
    bcs PersonZero
    lda (p0ptr),y
    jmp PersonDone
PersonZero
    lda #0
PersonDone
    sta next0
    tya
    sec
    sbc switchY
    cmp #12
    bcs CartZero
    lda (p1ptr),y
    jmp CartDone
CartZero
    lda #0
CartDone
    sta next1
    jmp TerminalLine
TerminalEndJump
    jmp EndVisible

ResultVisible
    lda #0
    sta $0a
    sta $1b
    sta $1c
    lda #$0e
    sta $08
    ldx #0
    lda fatalAge
    cmp #108
    bcc ResultFirst
    jmp ResultBestFirst
ResultLine
    tya
    lsr
    lsr
    tax
    lda ResultRow,x
    tax
ResultFirst
    sta $02
    lda ResultPF0,x
    sta $0d
    lda ResultPF1,x
    sta $0e
    lda ResultPF2,x
    sta $0f
    nop
    nop
    nop
    nop
    lda ResultPF3,x
    sta $0d
    lda ResultPF4,x
    sta $0e
    lda ResultPF5,x
    sta $0f
    iny
    cpy #191
    bne ResultLine
    jmp EndVisible
ResultRow
    .byte $00,$00,$00,$00,$0b,$0c,$0d,$0e,$0f,$00,$00,$00,$00,$01,$02,$03
    .byte $04,$05,$00,$00,$00,$00,$00,$00,$00,$00,$06,$07,$08,$09,$0a,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
ResultPF0
    .byte $00,$c0,$40,$40,$40,$c0,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00
ResultPF1
    .byte $00,$92,$2b,$bb,$aa,$aa,$00,$00,$00,$00,$00,$03,$02,$03,$00,$03
    .byte $00,$00,$00,$00,$00
ResultPF2
    .byte $00,$1d,$05,$0d,$05,$1d,$77,$21,$23,$21,$71,$dd,$44,$45,$45,$dd
    .byte $73,$15,$33,$15,$73
ResultPF3
    .byte $00,$c0,$40,$40,$40,$c0,$30,$50,$30,$50,$50,$d0,$50,$d0,$50,$50
    .byte $70,$10,$70,$40,$70
ResultPF4
    .byte $00,$ab,$aa,$ab,$aa,$93,$e0,$80,$c0,$80,$e0,$38,$a0,$30,$a0,$b8
    .byte $e0,$40,$40,$40,$40
ResultPF5
    .byte $00,$0d,$14,$0c,$14,$15,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00
EndVisible
    sta $02
    lda #2
    sta $01
    lda #0
    sta $1b
    sta $1c
    sta $0d
    sta $0e
    sta $0f
    lda #33
    sta $296
    jmp ToLogic
    org $fc00
TerminalPerson0
    .byte $60,$60,$20,$70,$60,$70,$60,$60,$60,$50,$50,$d0
TerminalPerson1
    .byte $00,$00,$00,$00,$00,$18,$3c,$5a,$18,$18,$24,$24
TerminalPerson2
    .byte $3c,$24,$18,$5a,$3c,$18,$24,$00,$00,$00,$00,$00
TerminalCart0
    .byte $00,$00,$00,$00,$00,$0f,$09,$09,$07,$00,$05,$05
TerminalCart1
    .byte $00,$00,$00,$00,$01,$06,$09,$02,$04,$00,$09,$02
TerminalCart2
    .byte $00,$00,$00,$01,$00,$08,$02,$00,$01,$04,$00,$08
TerminalCart3
    .byte $00,$00,$01,$00,$00,$00,$00,$08,$00,$00,$01,$00
TerminalCart4
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
TerminalCart5
    .byte $7e,$42,$42,$3c,$24,$00,$00,$00,$00,$00,$00,$00
TerminalCart6
    .byte $42,$24,$81,$18,$42,$00,$00,$00,$00,$00,$00,$00
TerminalCart7
    .byte $80,$08,$01,$40,$02,$00,$00,$00,$00,$00,$00,$00
TerminalCart8
    .byte $01,$00,$80,$00,$02,$00,$00,$00,$00,$00,$00,$00
TerminalCart9
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
TerminalCart10
    .byte $00,$00,$00,$00,$00,$00,$00,$7e,$42,$42,$3c,$24
TerminalCart11
    .byte $00,$00,$00,$00,$00,$00,$00,$42,$24,$81,$18,$42
TerminalCart12
    .byte $00,$00,$00,$00,$00,$00,$00,$80,$08,$01,$40,$02
TerminalCart13
    .byte $00,$00,$00,$00,$00,$00,$00,$01,$00,$80,$00,$02
TerminalCart14
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    echo "PLAN_END ",*
    org $fd00
ResultBestLine
    tya
    lsr
    lsr
    tax
    lda ResultBestRow,x
    tax
ResultBestFirst
    sta $02
    lda ResultPF0,x
    sta $0d
    lda ResultPF1,x
    sta $0e
    lda ResultPF2,x
    sta $0f
    nop
    nop
    nop
    nop
    lda ResultPF3,x
    sta $0d
    lda ResultPF4,x
    sta $0e
    lda ResultPF5,x
    sta $0f
    iny
    cpy #191
    bne ResultBestLine
    jmp EndVisible
ResultBestRow
    .byte $00,$00,$00,$00,$10,$11,$12,$13,$14,$00,$00,$00,$00,$01,$02,$03
    .byte $04,$05,$00,$00,$00,$00,$00,$00,$00,$00,$06,$07,$08,$09,$0a,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00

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
