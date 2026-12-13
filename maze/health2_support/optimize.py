#!/usr/bin/env python3
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text();mode=sys.argv[2]
def rep(a,b,n=1):
 global s
 if s.count(a)!=n:
  a=a.replace('\n',r'\n');b=b.replace('\n',r'\n')
 assert s.count(a)==n,(a[:120],s.count(a),n)
 s=s.replace(a,b)
if 'dce' in mode:
 rep('    jsr MakeStock\n    rts\nLogic','    rts\nLogic')
 rep('    jsr Record\n    jmp MakeStock','    jsr Record\n    rts')
 rep('    jsr Apply\n    jmp MakeStock\nMakeStockJump\n    jmp MakeStock','    jsr Apply\n    rts\nMakeStockJump\n    rts')
 rep("('LogicBits',[1<<i for i in range(8)]),('Spawn',spawn),",'')
 rep("A=A.replace('lda Bits,y','lda LogicBits,y')\n",'')
 rep('''    rts
    lda clock
    and #64
    bne TitlePrompt
    ldx #7
TitleCopy
    lda TitleText,x
    sta chars,x
    dex
    bpl TitleCopy
    jmp HUDStart
TitlePrompt
    ldx #7
PromptCopy
    lda PromptText,x
    sta chars,x
    dex
    bpl PromptCopy
    jmp HUDStart
NotTitle''','    rts\nNotTitle')
 rep("('TitleText','SHOPDROP'),('PromptText','FIREPLAY'),",'')
 rep("A+=table('Walls',[sum(1<<x for x,c in enumerate(r) if c=='#') for r in MAP])\n",'')
 rep('    lda rivalDest,x\n    bne PrepRivalContact\n    beq PrepRivalContact','    lda rivalDest,x\n    jmp PrepRivalContact')
if 'vb' in mode:
 rep('    ; four row-code arrays use 32 bytes. rowCode3 is dead game-logic scratch.\n    ldx #7','    ; four row-code arrays use 32 bytes. rowCode3 is dead game-logic scratch.\n    ldy #0\n    ldx #7')
 rep('    sta rowCode3,x\n    lda #0\n    sta rivalMasks,x','    sta rowCode3,x\n    sty rivalMasks,x')
 rep('    bne FineXDone\n    lda XPos,y\n    ldy rivalPhase,x\n    sta mask','    bne FineXDone\n    ldy rivalPhase,x')
 for i in (0,1,2):rep(f'    sta rowCode{i},x\n    clc\n    lda Contribution{i+1},y',f'    sta rowCode{i},x\n    lda Contribution{i+1},y')
 rep('PrepRivalsDone\n    lda #0\n    sta stockFlags\n','PrepRivalsDone\n')
 rep('    sta cashRow\n    lda money\n    and #7\n    tay\n    lda Bits,y\n    sta cashMask\nNoMoneyPrep','    sta cashRow\nNoMoneyPrep')
p.write_text(s)
