Sound
    SUBROUTINE
    lda event
    beq .cont
    sta fxAudio
    tax
    lda Duration,x
    sta audioLeft
.cont
    ldx fxAudio
    lda audioLeft
    beq .quiet
    dec audioLeft
    lsr
    lsr
    lsr
    sta scratch
    lda Pitch,x
    clc
    adc scratch
    sta AUDF0
    lda Pitch2,x
    sec
    sbc scratch
    sta AUDF0+1
    lda Timbre,x
    sta AUDC0
    lda Timbre2,x
    sta AUDC0+1
    lda audioLeft
    lsr
    lsr
    clc
    adc #2
    sta AUDV0
    lda BassVolume,x
    sta AUDV0+1
    jmp $ffd2
.quiet
    sta AUDV0
    sta AUDV0+1
    jmp $ffd2

Duration    .byte 0,7,13,16,24,28,5,38,19
Pitch       .byte 0,10,4,6,18,3,18,12,6
Pitch2      .byte 0,4,8,11,27,9,23,22,12
Timbre      .byte 0,4,4,4,8,4,4,6,4
Timbre2     .byte 0,4,12,12,3,12,4,12,12
BassVolume  .byte 0,0,3,4,5,4,1,4,3
