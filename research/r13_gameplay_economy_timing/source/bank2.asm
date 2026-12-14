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
    lda goal1
    sta temp
    asl
    asl
    asl
    sec
    sbc temp
    sta temp
    lda goal2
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
    .byte $44,$33,$22,$44,$55,$33,$55,$77,$44,$44,$00,$50,$33,$15,$51,$55
    .byte $24,$92,$33,$00,$04,$10,$30,$00,$00,$00,$00,$40,$02,$00,$00,$00
    .byte $00,$00,$30,$01,$00,$00,$00,$00,$00,$50,$02,$00,$00,$00,$00,$00
    .byte $50,$01,$00,$00,$30,$01,$00,$00,$30,$01,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy1
    .byte $44,$33,$22,$44,$55,$33,$55,$77,$44,$44,$04,$50,$33,$15,$51,$55
    .byte $24,$92,$33,$00,$22,$12,$10,$33,$24,$31,$24,$42,$42,$00,$44,$23
    .byte $21,$14,$31,$31,$00,$44,$24,$31,$25,$52,$52,$00,$44,$23,$31,$25
    .byte $52,$41,$00,$14,$31,$31,$00,$14,$31,$41,$00,$14,$31,$41,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy2
    .byte $44,$33,$22,$44,$55,$33,$55,$77,$44,$44,$00,$55,$33,$11,$55,$55
    .byte $22,$69,$33,$30,$22,$21,$01,$31,$42,$15,$20,$64,$20,$20,$41,$32
    .byte $15,$10,$53,$10,$30,$41,$42,$16,$20,$75,$20,$30,$41,$32,$17,$20
    .byte $85,$10,$30,$10,$43,$10,$20,$10,$53,$10,$30,$10,$43,$10,$20,$10
    .byte $10,$10,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$01,$00,$10
Policy3
    .byte $34,$03,$12,$34,$05,$23,$35,$17,$24,$04,$10,$10,$03,$01,$01,$05
    .byte $02,$02,$13,$10,$50,$50,$40,$50,$70,$70,$60,$80,$60,$40,$00,$00
    .byte $00,$00,$00,$10,$00,$00,$00,$00,$00,$00,$20,$00,$00,$00,$00,$00
    .byte $00,$10,$00,$00,$00,$10,$00,$00,$00,$10,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$10,$00,$00
Policy4
    .byte $30,$02,$11,$30,$03,$22,$31,$16,$22,$00,$21,$32,$00,$30,$30,$10
    .byte $50,$34,$10,$11,$55,$55,$44,$55,$77,$77,$66,$88,$66,$44,$40,$30
    .byte $10,$40,$13,$10,$00,$40,$40,$10,$50,$25,$20,$00,$40,$30,$10,$50
    .byte $25,$10,$00,$40,$13,$10,$00,$40,$13,$10,$00,$40,$10,$10,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy5
    .byte $00,$22,$11,$00,$33,$22,$11,$66,$22,$00,$22,$22,$11,$23,$22,$63
    .byte $03,$44,$04,$11,$55,$55,$44,$55,$77,$77,$66,$88,$66,$44,$14,$22
    .byte $52,$01,$33,$03,$00,$14,$22,$63,$02,$55,$05,$00,$14,$22,$73,$02
    .byte $55,$04,$00,$01,$33,$03,$00,$01,$33,$04,$00,$01,$33,$04,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy6
    .byte $00,$02,$11,$00,$03,$22,$11,$14,$22,$02,$12,$13,$00,$03,$03,$01
    .byte $03,$07,$01,$14,$55,$55,$44,$55,$77,$77,$66,$88,$66,$44,$04,$03
    .byte $01,$01,$05,$01,$03,$04,$04,$01,$02,$07,$02,$03,$04,$03,$01,$02
    .byte $08,$01,$03,$01,$04,$01,$02,$01,$05,$01,$03,$01,$04,$01,$02,$01
    .byte $01,$01,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$01
Policy7
    .byte $11,$11,$00,$11,$44,$10,$24,$30,$31,$11,$00,$55,$22,$15,$51,$52
    .byte $11,$51,$32,$00,$04,$40,$00,$00,$00,$51,$00,$40,$02,$00,$33,$44
    .byte $44,$33,$88,$22,$22,$22,$77,$44,$36,$a3,$64,$11,$27,$61,$42,$11
    .byte $61,$52,$11,$33,$66,$22,$44,$22,$88,$22,$11,$25,$72,$22,$11,$33
    .byte $22,$22,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy8
    .byte $22,$11,$00,$22,$22,$10,$24,$32,$31,$11,$33,$44,$22,$44,$44,$42
    .byte $24,$52,$32,$00,$22,$22,$10,$33,$24,$31,$24,$42,$42,$00,$55,$44
    .byte $44,$33,$88,$22,$22,$66,$66,$44,$36,$a3,$64,$11,$55,$44,$42,$36
    .byte $63,$52,$11,$33,$66,$22,$44,$22,$88,$22,$11,$25,$72,$22,$11,$33
    .byte $22,$22,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy9
    .byte $22,$11,$00,$21,$24,$01,$22,$53,$13,$31,$33,$44,$22,$41,$45,$25
    .byte $21,$65,$23,$30,$22,$22,$01,$31,$42,$15,$20,$64,$20,$20,$53,$44
    .byte $44,$33,$78,$22,$52,$62,$67,$44,$33,$8a,$46,$41,$52,$46,$24,$31
    .byte $96,$25,$41,$33,$66,$22,$44,$22,$68,$22,$41,$22,$57,$22,$31,$33
    .byte $22,$22,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$01,$00,$10
Policy10
    .byte $31,$01,$10,$31,$02,$00,$02,$00,$11,$01,$10,$64,$02,$61,$01,$12
    .byte $01,$01,$12,$10,$10,$30,$20,$20,$60,$21,$50,$10,$30,$10,$63,$14
    .byte $64,$53,$27,$22,$12,$32,$86,$24,$73,$13,$34,$21,$32,$51,$62,$41
    .byte $b1,$32,$21,$53,$26,$42,$14,$32,$96,$32,$21,$32,$62,$32,$41,$23
    .byte $32,$32,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$10,$00,$00
Policy11
    .byte $20,$12,$01,$20,$21,$02,$30,$13,$10,$00,$21,$36,$00,$32,$30,$16
    .byte $50,$34,$10,$11,$31,$33,$22,$42,$56,$22,$53,$31,$35,$11,$52,$45
    .byte $36,$52,$24,$24,$11,$53,$58,$22,$74,$41,$37,$22,$63,$55,$66,$44
    .byte $bb,$33,$22,$52,$27,$44,$11,$33,$99,$33,$22,$33,$66,$33,$44,$22
    .byte $33,$33,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy12
    .byte $22,$11,$00,$02,$11,$21,$01,$33,$02,$00,$22,$33,$11,$23,$22,$63
    .byte $03,$44,$04,$11,$33,$33,$22,$24,$65,$44,$33,$55,$55,$11,$25,$54
    .byte $63,$22,$44,$44,$11,$35,$85,$55,$44,$66,$77,$22,$36,$55,$66,$44
    .byte $bb,$33,$22,$22,$77,$44,$11,$33,$99,$33,$22,$33,$66,$33,$44,$22
    .byte $33,$33,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy13
    .byte $02,$01,$00,$02,$02,$00,$01,$04,$01,$02,$12,$33,$00,$23,$03,$11
    .byte $03,$07,$01,$14,$13,$33,$22,$24,$55,$22,$33,$17,$33,$13,$25,$14
    .byte $33,$22,$26,$22,$14,$35,$55,$22,$44,$19,$33,$25,$36,$55,$66,$44
    .byte $aa,$33,$25,$22,$25,$44,$13,$33,$77,$33,$25,$33,$66,$33,$44,$22
    .byte $33,$33,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$01
Policy14
    .byte $03,$20,$11,$03,$10,$20,$00,$30,$01,$00,$11,$21,$00,$00,$00,$00
    .byte $00,$40,$01,$11,$33,$33,$22,$22,$31,$22,$11,$11,$11,$11,$26,$51
    .byte $66,$25,$42,$42,$11,$33,$31,$22,$11,$11,$11,$22,$66,$55,$55,$44
    .byte $74,$33,$22,$25,$72,$44,$11,$33,$42,$33,$22,$66,$88,$55,$55,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy15
    .byte $22,$11,$00,$22,$12,$10,$13,$31,$21,$00,$22,$23,$10,$33,$23,$31
    .byte $35,$43,$41,$11,$33,$33,$22,$44,$35,$42,$35,$53,$53,$11,$55,$44
    .byte $33,$25,$42,$42,$11,$55,$35,$52,$47,$64,$73,$22,$66,$55,$55,$47
    .byte $74,$63,$22,$25,$72,$44,$11,$35,$42,$53,$22,$66,$88,$55,$55,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$11,$00,$00
Policy16
    .byte $22,$11,$00,$20,$21,$02,$10,$43,$10,$20,$22,$32,$01,$32,$32,$16
    .byte $30,$74,$10,$41,$33,$33,$22,$42,$53,$26,$31,$75,$31,$31,$52,$45
    .byte $36,$22,$64,$24,$41,$53,$53,$27,$41,$96,$31,$52,$66,$55,$55,$44
    .byte $a7,$36,$52,$22,$57,$44,$31,$33,$74,$35,$52,$66,$88,$55,$55,$10
    .byte $10,$10,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$01,$00,$10
Policy17
    .byte $30,$00,$10,$30,$00,$20,$30,$10,$20,$00,$51,$71,$40,$70,$60,$70
    .byte $60,$a0,$50,$21,$43,$03,$02,$02,$01,$02,$01,$01,$21,$01,$02,$01
    .byte $03,$02,$02,$12,$01,$03,$01,$02,$01,$01,$21,$02,$06,$05,$05,$04
    .byte $04,$13,$02,$02,$02,$14,$01,$03,$02,$13,$02,$06,$08,$05,$05,$00
    .byte $00,$00,$10,$10,$10,$10,$10,$10,$10,$10,$10,$10,$20,$10,$20
Policy18
    .byte $30,$02,$11,$30,$03,$22,$31,$16,$22,$00,$55,$77,$44,$77,$66,$77
    .byte $66,$aa,$55,$22,$20,$21,$03,$30,$40,$10,$40,$24,$20,$00,$40,$30
    .byte $10,$40,$13,$10,$00,$40,$40,$10,$50,$25,$20,$00,$40,$30,$10,$50
    .byte $25,$10,$00,$40,$13,$10,$00,$40,$13,$10,$00,$40,$10,$10,$00,$00
    .byte $00,$00,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$22,$11,$22
Policy19
    .byte $00,$22,$11,$00,$33,$22,$11,$66,$22,$00,$55,$77,$44,$77,$66,$77
    .byte $66,$aa,$55,$22,$22,$11,$11,$13,$22,$53,$02,$44,$04,$00,$14,$22
    .byte $52,$01,$33,$03,$00,$14,$22,$63,$02,$55,$05,$00,$14,$22,$73,$02
    .byte $55,$04,$00,$01,$33,$03,$00,$01,$33,$04,$00,$01,$33,$04,$00,$00
    .byte $00,$00,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$22,$11,$22
Policy20
    .byte $00,$02,$11,$00,$03,$22,$11,$14,$22,$02,$55,$77,$44,$77,$66,$77
    .byte $66,$88,$55,$25,$02,$02,$00,$03,$04,$01,$02,$06,$02,$02,$04,$03
    .byte $01,$01,$05,$01,$03,$04,$04,$01,$02,$07,$02,$03,$04,$03,$01,$02
    .byte $08,$01,$03,$01,$04,$01,$02,$01,$05,$01,$03,$01,$04,$01,$02,$01
    .byte $01,$01,$11,$11,$11,$11,$11,$11,$11,$11,$11,$11,$22,$11,$22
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
    .byte $41,$4f,$63,$f1,$ff
Dict1
    .byte $31,$73,$f1,$ff
Dict2
    .byte $83,$f1,$ff
Dict3
    .byte $71,$73,$93,$f1,$ff
Dict4
    .byte $61,$83,$a3,$f1,$f3,$ff
Dict5
    .byte $73,$b3,$f1,$ff
Dict6
    .byte $63,$a1,$a3,$f1,$f3,$ff
Dict7
    .byte $73,$91,$93,$b3,$d1,$d3,$f1,$ff
Dict8
    .byte $83,$a3,$f1,$f3,$ff
Dict9
    .byte $a1,$a3,$f1,$f3,$ff
Dict10
    .byte $40,$42,$62,$64,$f0,$fc
Dict11
    .byte $30,$32,$52,$72,$74,$f0,$f2,$fc
Dict12
    .byte $42,$82,$84,$f0,$fc
Dict13
    .byte $32,$70,$72,$92,$94,$f0,$f2,$fc
Dict14
    .byte $42,$60,$82,$a2,$a4,$f0,$fc
Dict15
    .byte $52,$72,$74,$b2,$b4,$f0,$f2,$fc
Dict16
    .byte $62,$64,$a0,$a2,$f0,$f2,$fc
Dict17
    .byte $72,$74,$90,$92,$b2,$b4,$d0,$d2,$dc,$f0,$fc
Dict18
    .byte $82,$a2,$a4,$f0,$f2,$fc
Dict19
    .byte $a0,$a2,$ac,$f0,$f2,$fc
Dict20
    .byte $41,$4f,$61,$65,$f1,$ff
Dict21
    .byte $31,$51,$71,$75,$f1,$ff
Dict22
    .byte $41,$81,$85,$f1,$ff
Dict23
    .byte $31,$71,$75,$91,$95,$ff
Dict24
    .byte $41,$65,$81,$85,$a1,$a5,$f5,$ff
Dict25
    .byte $51,$71,$75,$b1,$b5,$f1,$f5,$ff
Dict26
    .byte $61,$65,$a1,$a5,$f1,$f5,$ff
Dict27
    .byte $71,$75,$91,$95,$b1,$b5,$d1,$d5,$ff
Dict28
    .byte $81,$85,$a1,$a5,$f1,$f5,$ff
Dict29
    .byte $a1,$a5,$f1,$f5,$ff
Dict30
    .byte $30,$70,$74,$7f,$90,$96,$f4
Dict31
    .byte $40,$64,$80,$a0,$a6,$f4
Dict32
    .byte $50,$70,$b0,$b6,$bf,$f0,$f4
Dict33
    .byte $60,$a0,$a4,$a6,$f0,$f4
Dict34
    .byte $70,$90,$94,$b0,$b6,$d0,$d4,$d6,$f6
Dict35
    .byte $80,$a0,$a6,$f0,$f4
Dict36
    .byte $a0,$a4,$a6,$f0,$f4,$f6
Dict37
    .byte $31,$71,$73,$75,$91,$95,$97
Dict38
    .byte $41,$65,$81,$85,$a1,$a5,$a7,$f3,$f5
Dict39
    .byte $51,$71,$75,$b1,$b3,$b5,$f1,$f5
Dict40
    .byte $61,$65,$a1,$a3,$a5,$f1,$f3,$f5
Dict41
    .byte $71,$75,$91,$93,$95,$b1,$b5,$d1,$d3,$d5,$f3
Dict42
    .byte $81,$85,$a1,$a5,$a7,$f1,$f3,$f5
Dict43
    .byte $a1,$a3,$a5,$f1,$f3,$f5
Dict44
    .byte $32,$72,$74,$7f,$92,$94,$98,$f4
Dict45
    .byte $42,$64,$82,$a2,$a4,$a8,$f4
Dict46
    .byte $52,$72,$74,$b2,$b4,$b8,$bf,$f2
Dict47
    .byte $62,$64,$a2,$a4,$a8,$f2,$f4,$f8
Dict48
    .byte $72,$74,$92,$94,$98,$b2,$b4,$b8,$d2,$d4,$d8,$f8
Dict49
    .byte $82,$a2,$a4,$a8,$f2,$f4,$f8
Dict50
    .byte $a2,$a4,$a8,$f2,$f4,$f8
Dict51
    .byte $63,$a3,$a7,$af,$f3,$f7
Dict52
    .byte $73,$93,$97,$b3,$d3,$d7,$d9,$f7
Dict53
    .byte $83,$a3,$af,$f3,$f7
Dict54
    .byte $a3,$a7,$f3,$f7,$f9
Dict55
    .byte $64,$a4,$a6,$a8,$f4,$f8
Dict56
    .byte $74,$94,$98,$b4,$b8,$d4,$d6,$d8,$f6,$f8
Dict57
    .byte $84,$a4,$a6,$a8,$f4,$f8
Dict58
    .byte $a4,$a6,$a8,$f4,$f6,$f8
Dict59
    .byte $65,$a5,$a7,$af,$f5,$f7,$ff
Dict60
    .byte $75,$95,$97,$b5,$d5,$d7,$db,$f7,$ff
Dict61
    .byte $85,$a5,$a7,$af,$f5,$ff
Dict62
    .byte $a5,$a7,$f5,$f7,$fb,$ff
Dict63
    .byte $a6,$f6,$fa,$ff
Dict64
    .byte $a7,$f7,$f9,$fb
Dict65
    .byte $a8,$f8,$fa,$ff
Dict66
    .byte $31,$ff
Dict67
    .byte $41,$ff
Dict68
    .byte $51,$ff
Dict69
    .byte $f1,$ff
Dict70
    .byte $f1,$ff
Dict71
    .byte $f1,$ff
Dict72
    .byte $f1,$ff
Dict73
    .byte $f1,$ff
Dict74
    .byte $f1,$ff
Dict75
    .byte $f1,$ff
Dict76
    .byte $d1,$f1,$ff
Dict77
    .byte $f1,$ff
Dict78
    .byte $a1,$f1,$ff
    org $fa00
HUDProc
    ldx #0
    lda mode
    beq DisplayCurrent
    lda fatalAge
    cmp #108
    bcc DisplayCurrent
    lda recordFlag
    beq DisplayCurrent
    ldx #19
    sec
    sbc #1
    jmp DisplaySign
DisplayCurrent
    lda scoreSign
DisplaySign
    sta ptr
    stx scoreDelta
    lda glyph+4
    cmp #$a5
    bne HUDRebuild
    ldx scoreDelta
    lda scoreBCD,x
    cmp glyph
    bne HUDRebuild
    ldx scoreDelta
    lda scoreBCD+1,x
    cmp glyph+1
    bne HUDRebuild
    ldx scoreDelta
    lda scoreBCD+2,x
    cmp glyph+2
    bne HUDRebuild
    lda ptr
    cmp glyph+3
    bne HUDRebuild
    jmp HUDReady
HUDRebuild
    lda #0
    sta scratch
    sta glyph
    sta glyph+1
    sta glyph+2
    sta glyph+3
    sta glyph+4
    sta glyph+5
    sta glyph+6
    lda #65
    sta glyph+7
    ldx scoreDelta
    lda scoreBCD+2,x
    lsr
    lsr
    lsr
    lsr
    bne DigitShow0
    ldx scratch
    beq DigitNext0
DigitShow0
    sta temp
    lda scratch
    bne DigitSeen0
    ldx ptr
    lda SignOffsets,x
    sta glyph+0
    inc scratch
DigitSeen0
    ldx temp
    lda DigitOffsets,x
    sta glyph+1
DigitNext0
    ldx scoreDelta
    lda scoreBCD+2,x
    and #15
    bne DigitShow1
    ldx scratch
    beq DigitNext1
DigitShow1
    sta temp
    lda scratch
    bne DigitSeen1
    ldx ptr
    lda SignOffsets,x
    sta glyph+1
    inc scratch
DigitSeen1
    ldx temp
    lda DigitOffsets,x
    sta glyph+2
DigitNext1
    ldx scoreDelta
    lda scoreBCD+1,x
    lsr
    lsr
    lsr
    lsr
    bne DigitShow2
    ldx scratch
    beq DigitNext2
DigitShow2
    sta temp
    lda scratch
    bne DigitSeen2
    ldx ptr
    lda SignOffsets,x
    sta glyph+2
    inc scratch
DigitSeen2
    ldx temp
    lda DigitOffsets,x
    sta glyph+3
DigitNext2
    ldx scoreDelta
    lda scoreBCD+1,x
    and #15
    bne DigitShow3
    ldx scratch
    beq DigitNext3
DigitShow3
    sta temp
    lda scratch
    bne DigitSeen3
    ldx ptr
    lda SignOffsets,x
    sta glyph+3
    inc scratch
DigitSeen3
    ldx temp
    lda DigitOffsets,x
    sta glyph+4
DigitNext3
    ldx scoreDelta
    lda scoreBCD+0,x
    lsr
    lsr
    lsr
    lsr
    bne DigitShow4
    ldx scratch
    beq DigitNext4
DigitShow4
    sta temp
    lda scratch
    bne DigitSeen4
    ldx ptr
    lda SignOffsets,x
    sta glyph+4
    inc scratch
DigitSeen4
    ldx temp
    lda DigitOffsets,x
    sta glyph+5
DigitNext4
    ldx scoreDelta
    lda scoreBCD+0,x
    and #15
    sta temp
    lda scratch
    bne DigitSeen5
    ldx ptr
    lda SignOffsets,x
    sta glyph+5
    inc scratch
DigitSeen5
    ldx temp
    lda DigitOffsets,x
    sta glyph+6
DigitNext5
    ldx glyph+0
    ldy glyph+1
    lda GlyphL+0,x
    ora GlyphR+0,y
    sta hud0+0
    lda GlyphL+1,x
    ora GlyphR+1,y
    sta hud0+1
    lda GlyphL+2,x
    ora GlyphR+2,y
    sta hud0+2
    lda GlyphL+3,x
    ora GlyphR+3,y
    sta hud0+3
    lda GlyphL+4,x
    ora GlyphR+4,y
    sta hud0+4
    ldx glyph+2
    ldy glyph+3
    lda GlyphLR+0,x
    ora GlyphRR+0,y
    sta hud1+0
    lda GlyphLR+1,x
    ora GlyphRR+1,y
    sta hud1+1
    lda GlyphLR+2,x
    ora GlyphRR+2,y
    sta hud1+2
    lda GlyphLR+3,x
    ora GlyphRR+3,y
    sta hud1+3
    lda GlyphLR+4,x
    ora GlyphRR+4,y
    sta hud1+4
    ldx glyph+4
    ldy glyph+5
    lda GlyphL+0,x
    ora GlyphR+0,y
    sta hudload+0
    lda GlyphL+1,x
    ora GlyphR+1,y
    sta hudload+1
    lda GlyphL+2,x
    ora GlyphR+2,y
    sta hudload+2
    lda GlyphL+3,x
    ora GlyphR+3,y
    sta hudload+3
    lda GlyphL+4,x
    ora GlyphR+4,y
    sta hudload+4
    ldx glyph+6
    ldy glyph+7
    lda GlyphLR+0,x
    ora GlyphRR+0,y
    sta hudlife+0
    lda GlyphLR+1,x
    ora GlyphRR+1,y
    sta hudlife+1
    lda GlyphLR+2,x
    ora GlyphRR+2,y
    sta hudlife+2
    lda GlyphLR+3,x
    ora GlyphRR+3,y
    sta hudlife+3
    lda GlyphLR+4,x
    ora GlyphRR+4,y
    sta hudlife+4
    ldx scoreDelta
    lda scoreBCD,x
    sta glyph
    ldx scoreDelta
    lda scoreBCD+1,x
    sta glyph+1
    ldx scoreDelta
    lda scoreBCD+2,x
    sta glyph+2
    lda ptr
    sta glyph+3
    lda #$a5
    sta glyph+4
HUDReady
    lda mode
    bne TerminalCue
    ldx stage
    lda StageDots,x
    sta glyph+5
    jmp PrepareDone
TerminalCue
    lda #0
    sta glyph+5
PrepareTerminal
    lda fatalAge
    lsr
    lsr
    lsr
    cmp #4
    bcc FatalPhase
    lda #4
FatalPhase
    sta temp
    tax
    lda TerminalColor,x
    sta scoreDelta
    lda TerminalOffset,x
    sta scoreWant
    lda px
    sta lowerPos
    lda py
    sta switchY
    lda pose
    cmp #2
    bcs TerminalVertical
    cmp #1
    beq TerminalLeft
    lda px
    clc
    adc scoreWant
    sta lowerPos
    lda #0
    beq TerminalPose
TerminalLeft
    lda px
    sec
    sbc scoreWant
    sta lowerPos
    lda #0
    beq TerminalPose
TerminalVertical
    cmp #2
    bne TerminalDown
    lda py
    sec
    sbc scoreWant
    cmp #10
    bcs TerminalUpOK
    lda #10
TerminalUpOK
    sta switchY
    lda #1
    bne TerminalPose
TerminalDown
    lda py
    clc
    adc scoreWant
    cmp #180
    bcc TerminalDownOK
    lda #180
TerminalDownOK
    sta switchY
    lda #2
TerminalPose
    tax
    lda PersonLo,x
    sec
    sbc py
    sta p0ptr
    lda PersonHi,x
    sbc #0
    sta p0ptr+1
    txa
    asl
    asl
    sta scratch
    txa
    clc
    adc scratch
    clc
    adc temp
    tax
    lda CartLo,x
    sec
    sbc switchY
    sta p1ptr
    lda CartHi,x
    sbc #0
    sta p1ptr+1
    lda scoreDelta
    sta temp

PrepareDone
    jmp HUDReturn

StageDots
    .byte $02,$0a,$2a
DigitOffsets
    .byte $05,$0a,$0f,$14,$19,$1e,$23,$28,$2d,$32
SignOffsets
    .byte $37,$3c
GlyphL
    .byte $00,$00,$00,$00,$00,$e0,$a0,$a0,$a0,$e0,$40,$c0,$40,$40,$e0,$e0
    .byte $20,$e0,$80,$e0,$e0,$20,$e0,$20,$e0,$a0,$a0,$e0,$20,$20,$e0,$80
    .byte $e0,$20,$e0,$e0,$80,$e0,$a0,$e0,$e0,$20,$20,$20,$20,$e0,$a0,$e0
    .byte $a0,$e0,$e0,$a0,$e0,$20,$e0,$00,$40,$e0,$40,$00,$00,$00,$e0,$00
    .byte $00,$40,$e0,$c0,$60,$e0
GlyphR
    .byte $00,$00,$00,$00,$00,$0e,$0a,$0a,$0a,$0e,$04,$0c,$04,$04,$0e,$0e
    .byte $02,$0e,$08,$0e,$0e,$02,$0e,$02,$0e,$0a,$0a,$0e,$02,$02,$0e,$08
    .byte $0e,$02,$0e,$0e,$08,$0e,$0a,$0e,$0e,$02,$02,$02,$02,$0e,$0a,$0e
    .byte $0a,$0e,$0e,$0a,$0e,$02,$0e,$00,$04,$0e,$04,$00,$00,$00,$0e,$00
    .byte $00,$04,$0e,$0c,$06,$0e
GlyphLR
    .byte $00,$00,$00,$00,$00,$07,$05,$05,$05,$07,$02,$03,$02,$02,$07,$07
    .byte $04,$07,$01,$07,$07,$04,$07,$04,$07,$05,$05,$07,$04,$04,$07,$01
    .byte $07,$04,$07,$07,$01,$07,$05,$07,$07,$04,$04,$04,$04,$07,$05,$07
    .byte $05,$07,$07,$05,$07,$04,$07,$00,$02,$07,$02,$00,$00,$00,$07,$00
    .byte $00,$02,$07,$03,$06,$07
GlyphRR
    .byte $00,$00,$00,$00,$00,$70,$50,$50,$50,$70,$20,$30,$20,$20,$70,$70
    .byte $40,$70,$10,$70,$70,$40,$70,$40,$70,$50,$50,$70,$40,$40,$70,$10
    .byte $70,$40,$70,$70,$10,$70,$50,$70,$70,$40,$40,$40,$40,$70,$50,$70
    .byte $50,$70,$70,$50,$70,$40,$70,$00,$20,$70,$20,$00,$00,$00,$70,$00
    .byte $00,$20,$70,$30,$60,$70
PersonLo
    .byte $00,$0c,$18
PersonHi
    .byte $fc,$fc,$fc
CartLo
    .byte $24,$30,$3c,$48,$54,$60,$6c,$78,$84,$90,$9c,$a8,$b4,$c0,$cc
CartHi
    .byte $fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc
TerminalColor
    .byte $2e,$4e,$3a,$24,$00
TerminalOffset
    .byte $00,$02,$04,$06,$00

LoadBars
    .byte $00,$80,$a0,$a8,$aa
LifeNarrow
    .byte $00,$01,$09,$49
LifeWide
    .byte $00,$03,$1b,$db

    echo "PLAN_END ",*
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
