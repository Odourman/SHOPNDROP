    processor 6502

VSYNC   = $00
VBLANK  = $01
WSYNC   = $02
NUSIZ0  = $04
NUSIZ1  = $05
COLUP0  = $06
COLUP1  = $07
COLUPF  = $08
COLUBK  = $09
CTRLPF  = $0a
REFP0   = $0b
REFP1   = $0c
PF0     = $0d
PF1     = $0e
PF2     = $0f
RESP0   = $10
AUDC0   = $15
AUDF0   = $17
AUDV0   = $19
GRP0    = $1b
GRP1    = $1c
ENAM0   = $1d
ENAM1   = $1e
ENABL   = $1f
HMP0    = $20
HMOVE   = $2a
HMCLR   = $2b
INPT4   = $0c
SWCHA   = $0280
SWCHB   = $0282
INTIM   = $0284
TIM64T  = $0296

    SEG.U ram
    ORG $80
mode        ds 1
tick        ds 1
playerX     ds 1
playerY     ds 1
facing      ds 1
loadCount   ds 1
cartLo      ds 1
cartHi      ds 1
scoreLo     ds 1
scoreMid    ds 1
scoreHi     ds 1
seconds     ds 1
subsecond   ds 1
level       ds 1
receipts    ds 1
grace       ds 1
effect      ds 1
effectLife  ds 1
bestLo      ds 1
bestMid     ds 1
bestHi      ds 1
fireLatch   ds 1
resetLatch  ds 1
rng         ds 1
customerX   ds 4
customerDir ds 4
itemSlot    ds 4
restock     ds 4
input       ds 1
overlay     ds 1
scratch     ds 1
scratch2    ds 1
lane        ds 1
row         ds 1
spriteBase  ds 1
arenaColor  ds 1
itemColor   ds 1
walkMask    ds 1
spillX      ds 1
spillY      ds 1
fxAudio     ds 1
audioLeft   ds 1
hud         ds 60
glyph       = input
hudPair     ds 1
event       ds 1
checkoutMask ds 1
playerTop   ds 1
RamEnd      = *
StackFloor  = $f8

    IF RamEnd > StackFloor
    ERR
    ENDIF

TITLE  = 0
PLAY   = 1
OVER   = 2
PICK   = 1
FULL   = 2
PAY    = 3
SPILL  = 4
LEVEL  = 5
CLOCK  = 6
FINISH = 7
START  = 8

; These landing bytes are identical across banks. A hotspot read changes
; the next fetched instruction. RTS then returns through the bank-2 gate.
    MAC Gate
    ORG {1}+$fb0
    RORG $ffb0
    bit $fff6
    jmp Boot
    ORG {1}+$fc0
    RORG $ffc0
    bit $fff6
    jmp Logic
    ORG {1}+$fc6
    RORG $ffc6
    bit $fff7
    jmp BuildHUD
    ORG {1}+$fcc
    RORG $ffcc
    bit $fff9
    jmp Sound
    ORG {1}+$fd2
    RORG $ffd2
    bit $fff8
    rts
    ORG {1}+$fd6
    RORG $ffd6
    bit $fff8
    jmp Frame
    ORG {1}+$ffc
    RORG $fffc
    .word $ffb0,$ffb0
    ENDM

    SEG LogicBank
    ORG $0000
    RORG $f000
    include "logic.asm"
LogicEnd = *
    Gate $0000

    SEG HudBank
    ORG $1000
    RORG $f000
    include "hud.asm"
HudEnd = *
    Gate $1000

    SEG VideoBank
    ORG $2000
    RORG $f000
    include "video.asm"
VideoEnd = *
    Gate $2000

    SEG SoundBank
    ORG $3000
    RORG $f000
    include "sound.asm"
SoundEnd = *
    Gate $3000
