Frame
    SUBROUTINE
    lda #2
    sta VSYNC
    sta WSYNC
    sta WSYNC
    sta WSYNC
    lda #0
    sta VSYNC
    lda #43
    sta TIM64T
    jsr $ffc6
    lda playerY
    sec
    sbc #3
    sta playerTop
    lda loadCount
    beq .empty
    lda #16
.empty
    sta spriteBase
    lda tick
    and #8
    ora spriteBase
    sta spriteBase
    lda mode
    cmp #PLAY
    bne .demo
    lda facing
    jmp .face
.demo
    lda #0
.face
    sta REFP0
    lda playerX
    ldx #0
    jsr Position
    lda #8
    ldx #4
    jsr Position
    lda #24
    sec
    sbc effectLife
    lsr
    clc
    adc spillX
    cmp #143
    bcc .spillWithin
    lda #142
.spillWithin
    ldx #2
    jsr Position
    sta WSYNC
    sta HMOVE
    sta WSYNC
    sta HMCLR
    lda #$10
    sta NUSIZ0
    lda #0
    sta CTRLPF
    sta PF0
    sta PF1
    sta PF2
    sta COLUBK
    sta GRP0
    sta GRP1
    sta ENABL
    sta ENAM0
    sta ENAM1
    lda #$0e
    ldx effectLife
    beq .playerColor
    ldx effect
    lda PlayerEffect,x
.playerColor
    sta COLUP0
VBlankWorkDone
    jsr WaitTimer
VisibleGate
    sta WSYNC
    lda #0
    sta VBLANK

    ldx #0
    lda #$b8
    jsr HudSection
    ldx #30
    lda #$8a
    ldy mode
    cpy #PLAY
    bne .statusColor
    ldy seconds
    cpy #10
    bcs .statusColor
    lda #$46
.statusColor
    jsr HudSection

    lda #0
    sta row
    lda #0
    sta lane
    jmp StartBand

; Every entry in Position starts a new scanline. At X<=142 the call
; returns within that same line, leaving the following WSYNC in reach.
Position
    SUBROUTINE
    sta WSYNC
    sec
.divide
    sbc #15
    bcs .divide
    eor #7
    asl
    asl
    asl
    asl
    sta HMP0,x
    sta RESP0,x
    rts

WaitTimer
    SUBROUTINE
    lda INTIM
    bne WaitTimer
    rts

HudSection
    SUBROUTINE
    sta COLUPF
    stx scratch
    txa
    clc
    adc #5
    sta scratch2
    sta WSYNC
    lda #$80
    sta COLUBK
.next
    ldy #2
.line
    sta WSYNC
    lda hud,x
    sta PF0
    lda hud+5,x
    sta PF1
    lda hud+10,x
    sta PF2
    nop
    nop
    lda hud+15,x
    sta PF0
    lda hud+20,x
    sta PF1
    nop
    nop
    lda hud+25,x
    sta PF2
    dey
    bne .line
    inx
    cpx scratch2
    bne .next
    sta WSYNC
    lda #0
    sta PF0
    sta PF1
    sta PF2
    rts

    MAC BandPosition
    sec
.divide
    sbc #15
    bcs .divide
    eor #7
    asl
    asl
    asl
    asl
    sta {1}
    sta {2}
    ENDM

    MAC CartSample
    lda row
    sec
    sbc playerTop
    cmp #8
    bcs .blank
    ora spriteBase
    tay
    lda CartBitmap,y
    jmp .prepared
.blank
    lda #0
.prepared
    ENDM

StartBand
    SUBROUTINE
    CartSample
ArenaBand
    SUBROUTINE
    sta WSYNC
    sta GRP0
    ; Fixed four-line setup precedes rows 2 through 19.
    lda #$10
    sta PF0
    lda #$07
    sta PF1
    lda #$a5
    sta PF2
    lda #$21
    sta CTRLPF
    lda #0
    sta GRP1
    sta ENAM1
    sta ENAM0
    sta ENABL
    ldy lane
    lda customerDir,y
    asl
    asl
    asl
    eor #8
    sta REFP1
    lda itemSlot,y
    tax
    lda ItemPosition,x
    sta scratch
    lda customerX,y
    sta WSYNC
    BandPosition HMP0+1,RESP0+1
    lda scratch
    sta WSYNC
    BandPosition HMP0+3,RESP0+3
    sta WSYNC
    sta HMOVE
    lda ItemShade,x
    sta COLUP1
    lda restock,y
    beq .stocked
    lda #0
    beq .stock
.stocked
    lda #2
.stock
    sta walkMask
    lda LaneCheckout,y
    sta checkoutMask
    ldx level
    lda FloorHue,x
    eor AisleHue,y
    sta COLUPF
    lda #0
    sta HMP0+1
    sta HMP0+3
    inc row
    inc row
    ldx #2
    ldy #0
    tya
    jmp ArenaLine

PreparePair
    SUBROUTINE
    CartSample
    sta scratch
    ldy ShopperRow,x
    lda ShopperBitmap,y
    tay
    lda scratch
ArenaLine
    sta WSYNC
    sta GRP0
    sty GRP1
    lda ItemEnable,x
    and walkMask
    sta ENAM1
    lda ItemSize,x
    sta NUSIZ1
    lda ShelfPF1,x
    sta PF1
    lda ShelfPF2,x
    sta PF2
    lda CheckoutRows,x
    and checkoutMask
    sta ENABL
    lda ShelfBG,x
    sta COLUBK
    sta WSYNC
ArenaSecond
    lda row
    sec
    sbc spillY
    cmp #3
    lda #0
    bcs .spill
    lda #2
.spill
    sta ENAM0
    inc row
    inx
    cpx #20
    bne PreparePair
    inc lane
    lda lane
    cmp #4
    beq Footer
    jmp StartBand

Footer
    SUBROUTINE
    sta WSYNC
    lda #0
    sta GRP0
    sta GRP1
    sta PF1
    sta PF2
    lda #$01
    sta CTRLPF
    lda #$f0
    sta PF0
    lda #$80
    sta COLUBK
    lda #$b8
    sta COLUPF
    ldx #7
    sta WSYNC
    ldy loadCount
    lda CartMeter,y
    sta PF2
    lda #$82
    sta COLUBK
.footer
    sta WSYNC
    dex
    cpx #1
    bne .footer
    lda #0
    sta PF0
    sta PF1
    sta PF2
    sta COLUBK
    sta WSYNC

    lda #2
    sta VBLANK
    lda #34
    sta TIM64T
    jsr $ffc0
    jsr $ffcc
OverscanWorkDone
    jsr WaitTimer
OverscanGate
    sta WSYNC
    sta WSYNC
    jmp Frame

CartMeter     .byte $00,$40,$50,$54,$55
PlayerEffect  .byte $0e,$3e,$2e,$be,$44,$ce,$0e,$0e,$0e
FloorHue      .byte $88,$88,$88,$88,$98,$98,$a8,$a8,$b8,$b8
AisleHue      .byte 0,$10,0,$10
LaneCheckout  .byte 2,0,0,0
ItemPosition
    SUBROUTINE
    REPEAT 4
    .byte 24,46,62,78,94,110,126,142
    REPEND
ItemShade
    SUBROUTINE
    .byte $4a,$4c,$4c,$4e,$4e,$4c,$4c,$4a
    .byte $3c,$3c,$3e,$3e,$3e,$3e,$3c,$3c
    .byte $cc,$cc,$ce,$ce,$ce,$ce,$cc,$cc
    .byte $6a,$6c,$6c,$6e,$6e,$6e,$6c,$6a
    ALIGN 256
ShelfPF1     .byte $07,$07,$07,$07,$07,$07,0,0,0,0,0,0,0,0,0,0,0,0,0,0
ShelfPF2     .byte $ff,$ff,$ff,$bd,$ff,$ff,0,0,0,0,0,0,0,0,0,0,0,0,0,0
ShelfBG      .byte $80,$80,$80,$82,$80,$80,$82,$82,$82,$82,$82,$82,$80,$80,$80,$80,$80,$80,$80,$82
ItemEnable   .byte 0,0,0,0,0,0,0,0,2,2,2,2,0,0,0,0,0,0,0,0
ItemSize     .byte 0,0,0,0,0,0,0,0,$10,$20,$20,$10,0,0,0,0,0,0,0,0
CheckoutRows .byte 0,0,2,2,2,2,2,2,0,0,0,0,0,0,0,0,0,0,0,0
ShopperRow   .byte 0,0,0,0,0,0,0,0,0,0,0,0,1,2,3,4,5,6,0,0
ShopperBitmap .byte 0,%00100000,%01110000,%00101100,%01111110,%00011000,%00100100
CartBitmap
    SUBROUTINE
    .byte %11000000,%11100000,%01000000,%11111110,%01011110,%10100100,%10101010,%00000000
    .byte %11000000,%11100000,%01000000,%11111110,%01011110,%01100100,%01101010,%00000000
    .byte %11000000,%11100100,%01010110,%11111110,%01011110,%10100100,%10101010,%00000000
    .byte %11000000,%11100100,%01010110,%11111110,%01011110,%01100100,%01101010,%00000000
