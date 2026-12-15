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
RAMEnd
    seg CODE
    org $f000
Render
    lda #0
    sta $09
    sta $0d
    sta $0e
    sta $0f
    sta $1b
    sta $1c
    sta $1d
    sta $1e
    sta $1f
    sta $0a
    sta $04
    sta $05
    lda #$18
    ldx grace
    beq NormalP0
    lda #$0e
NormalP0
    sta $06
    lda #$48
    sta $07
    lda #$9a
    sta $08
    lda px
    sec
    sbc #4
    ldx #0
    jsr Position
    ; player orientation mirror left; fixed mask load variant, vertical art later compared as separate ROM.
    lda dir
    and #1
    asl
    asl
    asl
    sta $0b
    lda py
    lsr
    sta scratch
    lda #100
    sec
    sbc scratch
    sta pPtr
    ldx cargo
    lda PlayerPages,x
    sta pPtr+1
    lda #1
    sta upper
    lda #2
    sta lower
    lda px+1
    sec
    sbc #4
    ldx #1
    jsr Position
    lda dir+1
    and #1
    asl
    asl
    asl
    sta $0c
    lda py+1
    lsr
    sta scratch
    lda #100
    sec
    sbc scratch
    sta aPtr
    ldx cargo+1
    lda PlayerPages,x
    sta aPtr+1
    lda px+2
    sec
    sbc #3
    ldx #4
    jsr Position
    lda #$30
    sta $0a
    lda py+2
    lsr
    sta scratch
    lda #100
    sec
    sbc scratch
    sta bPtr
    ldx cargo+2
    lda HybridPages,x
    sta bPtr+1
    lda #1
    sta renderMode
    lda stock
    and #2
    lsr
    tax
    lda L0Lo,x
    sta lPtr
    lda L0Hi,x
    sta lPtr+1
    lda stock
    and #4
    lsr
    lsr
    tax
    lda R2Lo,x
    sta rPtr
    lda R2Hi,x
    sta rPtr+1
    sta $02
    sta $2a
    sta $02
    sta $2b
    lda #0
    sta $20
    sta $21
    sta $22
    sta $23
    sta $24
    lda $285
    and #$80
    beq VTimerOK
    inc timerFault
VTimerOK
    lda $284
    cmp minTimer
    bcs VWait
    sta minTimer
VWait
    lda $284
    bne VWait
    sta $02
    lda #0
    sta $01
    lda #$0e
    sta $08
    ldy #0
    ldx #10
HUDLine
    sta $02
    lda hud0,y
    sta $0d
    lda hud1,y
    sta $0e
    lda hud2,y
    sta $0f
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    lda hud3,y
    sta $0d
    lda hud4,y
    sta $0e
    lda hud5,y
    sta $0f
    dex
    beq HUDDone
    txa
    and #1
    bne HUDLine
    iny
    jmp HUDLine
HUDDone
    lda #$ae
    sta $08
    lda #$32
    sta $0a
    ldy #5
    lda (aPtr),y
    tax
    lda (pPtr),y
LineA
    sta $02
    sta $1b
    stx $1c
    lda (lPtr),y
    sta $0d
    lda L1,y
    sta $0e
    lda L2,y
    sta $0f
    lda R0,y
    sta $0d
    lda R1,y
    sta $0e
    lda (rPtr),y
    sta $0f
    iny
    lda (aPtr),y
    tax
    dey
    lda (bPtr),y
    sta hybEnable
    sta $02
LineB
    and #$32
    sta $0a
    bit scratch
    lda (lPtr),y
    sta $0d
    lda L1,y
    sta $0e
    lda hybEnable
    asl
    sta $1f
    lda L2,y
    sta $0f
    lda R0,y
    sta $0d
    lda R1,y
    sta $0e
    lda (rPtr),y
    sta $0f
    iny
    lda (pPtr),y
    cpy #96
    bne LineA
    jmp EndVisible
EndVisible
    sta $02
    lda #2
    sta $01
    lda #0
    sta $1b
    sta $1c
    sta $1d
    sta $1e
    sta $1f
    sta $0d
    sta $0e
    sta $0f
    jmp ToUpdate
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
    sta $02
    rts
RenderEnd
    echo "RenderEnd",RenderEnd
    align 128
L1
    .byte $ff,$ff,$ff,$ff,$ff,$77,$55,$77,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0
    .byte $c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0
    .byte $c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0
    .byte $c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0
    .byte $c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0
    .byte $c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$c0,$ff,$ff,$ff,$ff
    align 128
L2
    .byte $ff,$ff,$ff,$ff,$ff,$dc,$58,$dc,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$1f,$1f,$1f,$1f,$1f
    .byte $1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f,$1f
    .byte $1f,$1f,$1f,$1f,$1f,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$1f
    .byte $1f,$1f,$1f,$1f,$1f,$1f,$1f,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$1f,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$ff,$ff,$3f,$ff
    align 128
R0
    .byte $f0,$f0,$f0,$f0,$f0,$d0,$50,$d0,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80,$80
    .byte $80,$80,$80,$80,$80,$80,$80,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$80,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$f0,$f0,$c0,$f0
    align 128
R1
    .byte $ff,$ff,$ff,$ff,$ff,$99,$89,$9d,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$f0,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$ff,$ff,$ff,$ff
    align 128
Left0
    .byte $f0,$f0,$f0,$f0,$f0,$e0,$60,$c0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$10,$10,$10,$10,$10,$10,$f0,$10,$f0,$90,$f0,$90,$f0,$10
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    align 128
Left1
    .byte $f0,$f0,$f0,$f0,$f0,$e0,$60,$c0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$10,$b0,$b0,$f0,$b0,$10,$f0,$10,$f0,$90,$f0,$90,$f0,$10
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    .byte $f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0,$f0
    align 128
Right0
    .byte $ff,$ff,$ff,$ff,$ff,$3b,$2a,$3b,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc
    .byte $84,$fc,$cc,$fc,$b4,$84,$fc,$84,$bc,$8c,$bc,$a4,$bc,$84,$fc,$fc
    .byte $fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc
    .byte $fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc
    .byte $fc,$fc,$fc,$fc,$fc,$fc,$84,$84,$84,$84,$84,$84,$fc,$84,$bc,$a4
    .byte $bc,$8c,$bc,$84,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$ff,$ff,$ff,$ff
    align 128
Right1
    .byte $ff,$ff,$ff,$ff,$ff,$3b,$2a,$3b,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc
    .byte $84,$fc,$cc,$fc,$b4,$84,$fc,$84,$bc,$8c,$bc,$a4,$bc,$84,$fc,$fc
    .byte $fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc
    .byte $fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc
    .byte $fc,$fc,$fc,$fc,$fc,$fc,$84,$fc,$ec,$dc,$fc,$84,$fc,$84,$bc,$a4
    .byte $bc,$8c,$bc,$84,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$fc,$ff,$ff,$ff,$ff
    align 256
Player0
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$7e,$7e,$7e,$24,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    align 256
Player1
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$fe,$7e,$7e,$24,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    align 256
Player2
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$ff,$7e,$7e,$24,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
    align 256
Hybrid0
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$33,$33,$33,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    align 256
Hybrid1
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$33,$33,$33,$13,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    align 256
Hybrid2
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$33,$33,$33,$23,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
    .byte $02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02,$02
PlayerPages
    .byte >Player0,>Player1,>Player2
HybridPages
    .byte >Hybrid0,>Hybrid1,>Hybrid2
L0Lo
    .byte <Left0,<Left1
L0Hi
    .byte >Left0,>Left1
R2Lo
    .byte <Right0,<Right1
R2Hi
    .byte >Right0,>Right1
DataEnd
    echo "DataEnd",DataEnd
    org $ff80
ToRender
    sta $fff7
    jmp $f000
ToUpdate
    sta $fff6
    jmp $f100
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
