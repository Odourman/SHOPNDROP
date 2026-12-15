    processor 6502
    org $f000
    jmp $ff90
    .byte 3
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
