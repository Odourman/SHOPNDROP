Boot
    SUBROUTINE
    sei
    cld
    ldx #$ff
    txs
    lda #0
.clear
    sta $00,x
    dex
    bne .clear
    sta VSYNC
    lda #2
    sta VBLANK
    lda #$a7
    sta rng
    jsr NewRun
    lda #TITLE
    sta mode
    jmp $ffd6

Logic
    SUBROUTINE
    inc tick
    lda #0
    sta event
    lda SWCHB
    and #1
    bne .resetReleased
    lda resetLatch
    bne .readFire
    inc resetLatch
    jsr NewRun
    jmp $ffd2
.resetReleased
    lda #0
    sta resetLatch
.readFire
    lda INPT4
    bmi .released
    lda fireLatch
    bne .held
    inc fireLatch
    lda #1
    bne .button
.released
    lda #0
    sta fireLatch
.held
    lda #0
.button
    sta input
    lda mode
    cmp #PLAY
    beq .play
    lda input
    beq .idle
    jsr NewRun
.idle
    jmp $ffd2
.play
    lda effectLife
    beq .noEffect
    dec effectLife
    bne .noEffect
    lda #$e0
    sta spillY
.noEffect
    lda grace
    beq .noGrace
    dec grace
.noGrace
    lda SWCHA
    and #$f0
    ora input
    sta input
    jsr Move
    jsr Traffic
    jsr Interact
    dec subsecond
    bne .done
    lda #60
    sta subsecond
    dec seconds
    beq .gameOver
    lda seconds
    cmp #10
    bcs .done
    lda event
    bne .done
    lda #CLOCK
    sta event
.done
    jmp $ffd2
.gameOver
    lda #OVER
    sta mode
    lda #FINISH
    sta event
    lda #0
    sta grace
    sta loadCount
    sta cartHi
    sta cartLo
    sta effectLife
    lda #$e0
    sta spillY
    jmp $ffd2

NewRun
    SUBROUTINE
    lda #0
    ldx #receipts-loadCount
.zero
    sta loadCount,x
    dex
    bpl .zero
    sta grace
    sta effectLife
    sta facing
    lda #$e0
    sta spillY
    lda #1
    sta level
    sta mode
    lda #55
    sta seconds
    lda #60
    sta subsecond
    lda #18
    sta playerX
    lda #16
    sta playerY
    ldx #3
.population
    lda StartX,x
    sta customerX,x
    txa
    and #1
    sta customerDir,x
    lda StartItem,x
    sta itemSlot,x
    lda #0
    sta restock,x
    dex
    bpl .population
    lda #START
    sta event
    rts

Move
    SUBROUTINE
    lda input
    and #$f0
    cmp #$f0
    beq .done
    lda effectLife
    cmp #17
    bcc .allowed
    lda effect
    cmp #SPILL
    beq .done
.allowed
    lda input
    and #$c0
    cmp #$80
    beq .left
    cmp #$40
    bne .vertical
    lda #0
    sta facing
    lda playerX
    cmp #141
    bcs .vertical
    clc
    adc #1
    bne .tryX
.left
    lda #8
    sta facing
    lda playerX
    cmp #8
    beq .vertical
    sec
    sbc #1
.tryX
    ldy playerY
    jsr Shelf
    bcs .vertical
    sta playerX
.vertical
    lda tick
    lsr
    bcs .done
    lda input
    and #$30
    cmp #$20
    beq .up
    cmp #$10
    bne .done
    ldy playerY
    cpy #77
    bcs .done
    iny
    bne .tryY
.up
    ldy playerY
    cpy #3
    beq .done
    dey
.tryY
    lda playerX
    jsr Shelf
    bcs .done
    sty playerY
.done
    rts

; Occupancy test. Coordinates are the sprite origin X and body centre Y.
Shelf
    SUBROUTINE
    cmp #32
    bcc .open
    cmp #117
    bcs .open
    pha
    tya
    cmp #60
    bcc .under60
    sbc #60
    bcs .row
.under60
    cmp #40
    bcc .under40
    sbc #40
    bcs .row
.under40
    cmp #20
    bcc .row
    sbc #20
.row
    cmp #6
    pla
    bcs .open
    sec
    rts
.open
    clc
    rts

Traffic
    SUBROUTINE
    ldx #3
.customer
    lda restock,x
    beq .speed
    dec restock,x
.speed
    lda tick
    clc
    adc Phases,x
    ldy level
    cpy #6
    bcs .move
    cpy #3
    bcs .quick
    cpy #2
    bcc .slow
    and #1
    bne .next
    beq .move
.slow
    and #3
    bne .next
    beq .move
.quick
    and #3
    cmp #3
    beq .next
.move
    lda customerDir,x
    bne .left
    lda customerX,x
    cmp RightLimit,x
    bcs .turnLeft
    inc customerX,x
    bne .next
.left
    lda customerX,x
    cmp LeftLimit,x
    bcc .turnRight
    dec customerX,x
    bne .next
.turnLeft
    lda #1
    bne .change
.turnRight
    lda #0
.change
    sta customerDir,x
.next
    dex
    bpl .customer
    rts

Interact
    SUBROUTINE
    ldy playerY
    ldx LaneOfY,y
    lda RowOfY,y
    sta scratch
    lda grace
    bne .checkout
    lda scratch
    cmp #11
    bcc .checkout
    cmp #20
    bcs .checkout
    lda playerX
    sec
    sbc customerX,x
    clc
    adc #7
    cmp #15
    bcs .checkout
    lda #45
    sta grace
    lda playerX
    clc
    adc #8
    sta spillX
    lda playerY
    sta spillY
    lda #0
    sta loadCount
    sta cartLo
    sta cartHi
    lda #SPILL
    ldy #24
    jmp SetEffect
.checkout
    lda input
    and #1
    beq .pickup
    lda playerY
    cmp #12
    bcs .pickup
    lda playerX
    cmp #28
    bcs .pickup
    lda loadCount
    beq .pickup
    jmp Checkout
.pickup
    lda restock,x
    bne .leave
    lda loadCount
    cmp #4
    bcs .leave
    lda scratch
    cmp #7
    bcc .leave
    cmp #12
    bcs .leave
    ldy itemSlot,x
    lda ItemX,y
    sec
    sbc playerX
    clc
    adc #2
    cmp #12
    bcs .leave
    lda PricesLo,y
    sed
    clc
    adc cartLo
    sta cartLo
    lda PricesHi,y
    adc cartHi
    sta cartHi
    cld
    inc loadCount
    ; A nonzero odd hop prevents immediate reappearance at the same shelf.
    lda rng
    asl
    bcc .seed
    eor #$1d
.seed
    sta rng
    and #6
    ora #1
    clc
    adc itemSlot,x
    and #7
    sta scratch2
    txa
    asl
    asl
    asl
    ora scratch2
    sta itemSlot,x
    lda #62
    sta restock,x
    lda #PICK
    ldy #10
    ldx loadCount
    cpx #4
    bne SetEffect
    lda #FULL
    ldy #16
    bne SetEffect
.leave
    rts

Checkout
    SUBROUTINE
    sed
    clc
    lda scoreLo
    adc cartLo
    sta scoreLo
    lda scoreMid
    adc cartHi
    sta scoreMid
    lda scoreHi
    adc #0
    sta scoreHi
    cld
    bcc .checkRecord
    lda #$99
    sta scoreLo
    sta scoreMid
    sta scoreHi
.checkRecord
    lda scoreHi
    cmp bestHi
    bcc .bonus
    bne .record
    lda scoreMid
    cmp bestMid
    bcc .bonus
    bne .record
    lda scoreLo
    cmp bestLo
    bcc .bonus
.record
    lda scoreLo
    sta bestLo
    lda scoreMid
    sta bestMid
    lda scoreHi
    sta bestHi
.bonus
    ldx loadCount
    lda #0
    sta loadCount
    sta cartLo
    sta cartHi
    cpx #4
    bne .progress
    lda #7
    jsr AddTime
.progress
    inc receipts
    lda receipts
    cmp #3
    bcc .paid
    lda #0
    sta receipts
    lda level
    cmp #9
    bcs .paid
    inc level
    lda #6
    jsr AddTime
    lda #LEVEL
    ldy #25
    bne SetEffect
.paid
    lda #PAY
    ldy #18
SetEffect
    SUBROUTINE
    cmp #SPILL
    beq .store
    ldx #$e0
    stx spillY
.store
    sta effect
    sta event
    sty effectLife
    rts

AddTime
    SUBROUTINE
    clc
    adc seconds
    cmp #76
    bcc .store
    lda #75
.store
    sta seconds
    rts

StartX      .byte 53,119,78,94
StartItem   .byte 0,10,19,29
Phases      .byte 0,2,1,3
LeftLimit   .byte 37,9,24,17
RightLimit  .byte 129,126,133,132
ItemX       .byte 20,42,58,74,90,106,122,138
            .byte 20,42,58,74,90,106,122,138
            .byte 20,42,58,74,90,106,122,138
            .byte 20,42,58,74,90,106,122,138
PricesLo    .byte $40,$60,$75,$90,$90,$75,$60,$45
            .byte $55,$75,$95,$15,$15,$95,$75,$55
            .byte $70,$95,$25,$60,$60,$25,$95,$70
            .byte $85,$25,$60,$10,$40,$10,$25,$85
PricesHi    .byte 0,0,0,0,0,0,0,0
            .byte 0,0,0,1,1,0,0,0
            .byte 0,0,1,1,1,1,0,0
            .byte 0,1,1,2,2,2,1,0
LaneOfY
    SUBROUTINE
    ds 20,0
    ds 20,1
    ds 20,2
    ds 20,3
RowOfY
    SUBROUTINE
    REPEAT 4
    .byte 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19
    REPEND
