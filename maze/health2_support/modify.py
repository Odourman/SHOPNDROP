from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def rep(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:100],s.count(a),n)
 s=s.replace(a,b)
rep('EntryCollision\n    jsr RivalContact\n    cmp contactTile\n    bne EntryNext','EntryCollision\n    jsr EntryContact\n    bcc EntryNext')
# Preserve original node rule, supplement exact meeting / crossing on same legal edge.
rep('RivalContact\n    lda rivalPhase,x','''EntryContact
    ; First preserve existing nearest-contact-tile rule (including gap FF).
    lda rivalPhase,x
    and #7
    tay
    cmp #4
    bcc EntryOrigin
    lda rivalDest,x
    bcs EntryTile
EntryOrigin
    lda pos,x
EntryTile
    cmp contactTile
    beq EntryYes
    ; New edge rule: both moving on same edge. End positions equal or
    ; opposite traversal crossed since the previous frame. Old-only
    ; contact moving apart is not a new hit. PlayerMove may reverse.
    cpy #0
    beq EntryNo
    lda pPhase
    beq EntryNo
    lda pos,x
    cmp pos
    beq EntrySameOrigin
    cmp pDest
    bne EntryNo
    lda rivalDest,x
    cmp pos
    bne EntryNo
    tya
    clc
    adc pPhase
    and #$fe
    cmp #8
    beq EntryYes
EntryNo
    clc
    rts
EntrySameOrigin
    lda rivalDest,x
    cmp pDest
    bne EntryNo
    cpy pPhase
    bne EntryNo
EntryYes
    sec
    rts
RivalContact
    lda rivalPhase,x''')
p.write_text(s)
