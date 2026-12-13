#!/usr/bin/env python3
"""Dynamic P1 handoff proof: visible parking, shared Y corridor, deterministic scripted rivals.
No stock, competitive AI, contact, lives, score, or product canon asserted. Controller moves P0.
Builds on original isolated R2b ASM, not Stage A. Each rival visits full shared Y extent
while the other waits visibly in a parking bay. Demonstrates variable handoff only.
"""
from pathlib import Path
import hashlib, subprocess,json,re
R=Path(__file__).resolve().parents[1]; D=R/'experiments/R4c_common_route'; D.mkdir(exist_ok=True)
s=(R/'experiments/R2b_fixed_position/prototype.asm').read_text()
s=s.replace('oldpy ds 1','oldpy ds 1\nswitchY ds 1\nroutePhase ds 1\nlowerPos ds 1')
# player in center of shared shop. separate visible parking endpoints.
s=s.replace('    lda #112\n    sta py','    lda #114\n    sta py')
s=s.replace('    lda #12\n    sta r1x\n    sta r1y\n    lda #132\n    sta r2x\n    lda #168\n    sta r2y','    lda #72\n    sta r1x\n    sta r2x\n    lda #10\n    sta r1y\n    lda #176\n    sta r2y')
s=s.replace('    sta grace\n    sta face\nFrame','    sta grace\n    sta face\n    sta routePhase\n    sta clock\n    lda #24\n    sta switchY\nFrame')
s=s.replace('    cpy #96\n    beq Mid','    cpy switchY\n    beq Mid')
s=s.replace('    lda r2x\n    sec\nMidPosLoop','    lda lowerPos\n    sec\nMidPosLoop')
s=s.replace('    sta switchY\nFrame','    sta switchY\n    lda #45\n    sta lowerPos\nFrame')
# retain exact R2b scanline pipeline and position subroutine. Hide no rival;
# source masks 12 rows, switch >=14 lines after upper top, at least 2 lines before lower top.
# P0 navigation only in shared shop, not parking bays.
a=s.index('Logic\n'); b=s.index('\nRivalMove\n',a)
logic=s[a:b].replace('    cmp #12\n    beq CanLeft','    cmp #30\n    beq CanLeft').replace('    cmp #12\n    beq CanRight','    cmp #30\n    beq CanRight').replace('    cmp #68\n','    cmp #72\n').replace('    cmp #112\n','    cmp #114\n').replace('    cmp #168\n','    cmp #156\n').replace('    cmp #12\n    beq RivalMove','    cmp #30\n    beq RivalMove')
# remove no-lives guard; this is a visual microprobe, no collision system.
logic=logic.replace('    lda lives\n    bne AliveLogic\n    rts\nAliveLogic\n','')
# change 'inc clock' wrap to toggle path owner, visible parked other actor.
logic=logic.replace('    inc clock\n','    inc clock\n    bne ClockReady\n    lda routePhase\n    eor #1\n    sta routePhase\nClockReady\n')
end=s.index('\n    align 256',b)
move=r'''
RivalMove
    ldx clock
    lda routePhase
    bne LowerRoute
    lda UpperX,x
    cmp r1x
    bcc UpperLeft
    beq UpperY
    lda #0
    sta r1dir
    jmp UpperY
UpperLeft
    lda #2
    sta r1dir
UpperY
    lda UpperX,x
    sta r1x
    lda UpperYTable,x
    sta r1y
    lda #72
    sta r2x
    lda #176
    sta r2y
    jmp Handoff
LowerRoute
    lda LowerX,x
    cmp r2x
    bcc LowerLeft
    beq LowerY
    lda #0
    sta r2dir
    jmp LowerY
LowerLeft
    lda #2
    sta r2dir
LowerY
    lda LowerX,x
    sta r2x
    lda LowerYTable,x
    sta r2y
    lda #72
    sta r1x
    lda #10
    sta r1y
Handoff
    lda r2x
    sec
    sbc #27
    sta lowerPos
    ldx r1y
    lda SwitchTable,x
    sta switchY
    rts
ResetFromLogic
    lda #72
    sta px
    sta r1x
    sta r2x
    lda #114
    sta py
    lda #10
    sta r1y
    lda #176
    sta r2y
    lda #0
    sta r1dir
    sta r2dir
    sta face
    sta routePhase
    sta clock
    lda #24
    sta switchY
    lda #45
    sta lowerPos
    rts
'''
s=s[:a]+logic+'\n'+move+s[end:]
# regenerate original-art PF and sprite tables. Same reflected topology as R2b, compressed Y.
pf=[[],[],[]]
for y in range(192):
 bits=[0]*20
 if y<=2 or y>=190:bits=[1]*20
 else:
  bits[0:2]=[1,1]
  if any(lo<=y<=hi for lo,hi in [(44,68),(86,110),(128,152)]):bits[9:16]=[1]*7
 for arr,indices in zip(pf,[range(4),range(4,12),range(12,20)]):
  vals=[bits[i] for i in indices]; arr.append(sum(v<<b for v,b in zip(vals,[4,5,6,7] if len(vals)==4 else list(range(7,-1,-1)) if indices.start==4 else list(range(8)))))
switch=[]
for y in range(256):
 if 10<=y<=156:
  x=next((x for x in range(y+14,y+18) if x+1<192 and all(arr[x-1]==arr[x]==arr[x+1] for arr in pf)),None)
  assert x is not None and x+2<=y+20,(y,x)
  switch.append(x)
 else:switch.append(24)

def route(points):
 out=[points[0]]
 for x,y in points[1:]:
  a,b=out[-1];assert a==x or b==y
  while (a,b)!=(x,y):
   a+=max(-2,min(2,x-a));b+=max(-2,min(2,y-b));out.append((a,b))
 assert len(out)<=256; return out+[out[-1]]*(256-len(out))
u=route([(72,10),(72,156),(72,72),(36,72),(124,72),(72,72),(72,10)])
l=route([(72,176),(72,30),(72,72),(36,72),(124,72),(72,72),(72,176)])
for x,y in u:assert 176-y>=20
for x,y in l:assert y-10>=20
# replace the old page blocks, leave sprite mask data exact
start=s.index('\n    align 256\nPF0Table'); end=s.index('\nSprite0\n',start)
def table(name,data):return name+'\n'+''.join('    .byte '+','.join('$%02x'%i for i in data[j:j+16])+'\n' for j in range(0,len(data),16))
s=s[:start]+'\n    align 256\n'+''.join(table(n,a+[0]*(256-len(a))) for n,a in zip(['PF0Table','PF1Table','PF2Table'],pf)) + s[end:]
start=s.index('\n    echo "END "')
s=s[:start]+'\n    align 256\n'+''.join(table(n,a) for n,a in [('SwitchTable',switch),('UpperX',[x for x,y in u]),('UpperYTable',[y for x,y in u]),('LowerX',[x for x,y in l]),('LowerYTable',[y for x,y in l])])+s[start:]
(D/'prototype.asm').write_text(s);p=subprocess.run([str(R/'toolchain/kit/bin/dasm'),'prototype.asm','-f3','-opage.bin','-lprototype.lst','-sprototype.sym'],cwd=D,capture_output=True,text=True);(D/'build.log').write_text(p.stdout+p.stderr);print(p.stdout,p.stderr);assert p.returncode==0
b=(D/'page.bin').read_bytes();assert len(b)==4096
rom=b''.join(b[:0xfb0]+bytes([i])+b[0xfb1:] for i in range(4));(D/'prototype.bin').write_bytes(rom)
info={'rom_sha256':hashlib.sha256(rom).hexdigest(),'size':len(rom),'ram_application_bytes':20,'stack_reserve_bytes':8,'classification':'native isolated dynamic shared-aisle renderer; no competitive AI or contact model; visibly parked rivals','clearance_lines':20,'sprite_lines':12,'switch_offset_range':[min(switch[y]-y for y in range(10,157)),max(switch[y]-y for y in range(10,157))],'path_steps_each':256,'shared_y':[30,156],'parking_y':[10,176]};(D/'design.json').write_text(json.dumps(info,indent=2));print(info)
