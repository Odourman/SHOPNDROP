BuildHUD
    SUBROUTINE
    lda mode
    cmp #TITLE
    bne .notTitle
    ldx #9
.title
    lda TitleLine,x
    sta glyph,x
    dex
    bpl .title
    jsr TextMasksTop
    ldx #9
.subtitle
    lda TitleLine+10,x
    sta glyph,x
    dex
    bpl .subtitle
    jmp SecondText
.notTitle
    cmp #OVER
    bne .score
    lda tick
    and #$80
    bne .score
    ldx #9
.over
    lda OverLine,x
    sta glyph,x
    dex
    bpl .over
    bmi .printScore
.score
    lda #C_SPACE
    sta glyph
    sta glyph+9
    lda #C_SPACE
    sta glyph+1
    lda #C_DOLLAR
    sta glyph+8
    ldx #0
    lda scoreHi
    jsr Digits
    inx
    inx
    lda scoreMid
    jsr Digits
    inx
    inx
    lda scoreLo
    jsr Digits
    ldx #2
    ldy #7
    jsr LeadingMinus
.printScore
    jsr TextMasksTop
    lda mode
    cmp #OVER
    bne .status
    lda #C_H
    sta glyph
    lda #C_I
    sta glyph+1
    lda #C_SPACE
    sta glyph+2
    lda #C_DOLLAR
    sta glyph+9
    ldx #1
    lda bestHi
    jsr Digits
    inx
    inx
    lda bestMid
    jsr Digits
    inx
    inx
    lda bestLo
    jsr Digits
    ldx #3
    ldy #8
    jsr LeadingMinus
    jmp SecondText
.status
    ldx seconds
    lda Tens,x
    sta glyph
    lda Ones,x
    sta glyph+1
    lda #C_S
    sta glyph+2
    lda #C_SPACE
    sta glyph+3
    sta glyph+6
    lda #C_L
    sta glyph+4
    lda level
    asl
    asl
    asl
    sta glyph+5
    lda cartHi
    asl
    asl
    asl
    sta glyph+7
    ldx #6
    lda cartLo
    jsr Digits
SecondText
    SUBROUTINE
    jsr TextMasksBottom
    jmp $ffd2

; A is packed BCD, X is two positions before the first destination glyph.
Digits
    SUBROUTINE
    pha
    and #$f0
    lsr
    sta glyph+2,x
    pla
    and #$0f
    asl
    asl
    asl
    sta glyph+3,x
    rts

LeadingMinus
    SUBROUTINE
.find
    lda glyph,x
    bne .minus
    sty hudPair
    cpx hudPair
    beq .minus
    lda #C_SPACE
    sta glyph,x
    inx
    bne .find
.minus
    lda #C_MINUS
    sta glyph-1,x
    rts

    include "art.inc"
