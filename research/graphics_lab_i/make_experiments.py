from pathlib import Path
import subprocess,hashlib,json,re,difflib
root=Path(__file__).resolve().parent
base=(root/'baseline/maze/maze.py').read_text();baseline=(root/'work/base/maze.bin').read_bytes();dasm=root/'kit/kit/bin/dasm'
def rep(s,a,b,n=None):
 c=s.count(a)
 assert c and (n is None or c==n),(a,c,n)
 return s.replace(a,b)
def walls(s,patterns):
 return rep(s,"[('HeadGlyph', 8, 15), ('ShoulderGlyph', 14, 15), ('BasketGlyph', 11, 15), ('WheelGlyph', 5, 15)]",str([(n,p,w) for n,p,w in patterns]),1)
# A: shelf frame pattern only. Keep original rival art, every marker, stock top/bottom, all CPU paths.
A=walls(base,[('HeadGlyph',8,9),('ShoulderGlyph',14,9),('BasketGlyph',11,9),('WheelGlyph',5,9)])
A=rep(A,'if w&(1<<k):bits |= 15 << (4*(1-k%2))','if w&(1<<k):bits |= (9 if ri==1 else 15) << (4*(1-k%2))',1)
# B: stronger visual separation. A shelf remains a solid 6-row footprint at its logical node; actors have dedicated empty upper aisle band.
B=walls(base,[('HeadGlyph',8,0),('ShoulderGlyph',12,0),('BasketGlyph',15,0),('WheelGlyph',5,0)])
# recolor only body/continuation paths (not accent marker, stock or player); keep equal instruction size/cycles.
lo=B.index('Band\n    ; Exact'); hi=B.index('    ; Stock flags precomputed',lo)
region=B[lo:hi].replace('lda #$a8','lda #$3a').replace('lda #$ac','lda #$3c').replace('ldx #$a8','ldx #$3a')
B=B[:lo]+region+B[hi:]
# C: shelf frame + anchor glyph to nearest logical node, so compare motion snap independently of silhouette/palette.
# Retain original VBLANK instruction layout and no new branch: substitute the existing fine-X prefix with nearest-X read
# and equal-length padding before the contribution lookup. No logical state or contact rule edits.
start='    ; PF detail X uses 2-clock intermediate values, quantized to 4 clocks.\\n'; end='FineXDone\\n    lda mask\\n'
# generator's A+='...' string uses escaped newlines; preserve all later label addresses using exact NOP byte count inferred from build symbols.
assert A.count(start)==1 and A.count(end)==1
head,tail=A.split(start,1);before,after=tail.split(end,1)
# Keep old original fine interpolation code as unreachable code to avoid moving subsequent labels; jump over it.
# Existing prefix  lda pos,x / and #7 / tay / lda XPos,y / sta mask (10 bytes); change lda pos,x to lda oldtop (same 2-byte ZP instruction).
# Replace first branch BEQ FineXDone with JMP FineXDone (1 byte larger) compensated by removing the following one-byte SEC instruction (now unreachable).
assert before.startswith('    lda pos,x\\n')
before=before.replace('    lda pos,x\\n','    lda oldtop\\n',1).replace('    beq FineXDone\\n','    jmp FineXDone\\n',1).replace('    sec\\n','',1)
C=head+start+before+end+after
# D: remove walls only during warm head/basket accent passes, retain full-width solid shelves on stock rows
# and outline shelf rails on shoulder/wheel rows. Distinct from failed B band-only shelf silhouette.
D=walls(base,[('HeadGlyph',8,0),('ShoulderGlyph',14,9),('BasketGlyph',11,0),('WheelGlyph',5,9)])
D=rep(D,'if w&(1<<k):bits |= 15 << (4*(1-k%2))','if w&(1<<k):bits |= (9 if ri==1 else 15) << (4*(1-k%2))',1)
lo=D.index('Band\n    ; Exact'); hi=D.index('    ; Stock flags precomputed',lo)
region=D[lo:hi].replace('ldx #$a8','ldx #$3a').replace('AccentContinuation\n    ; Template has already issued WSYNC; this line starts at cycle 3.\n    lda #0\n    sta $0d\n    lda #$a8','AccentContinuation\n    ; Template has already issued WSYNC; this line starts at cycle 3.\n    lda #0\n    sta $0d\n    lda #$3a')
D=D[:lo]+region+D[hi:]
E=walls(base,[('HeadGlyph',8,0),('ShoulderGlyph',14,15),('BasketGlyph',11,0),('WheelGlyph',5,15)])
lo=E.index('Band\n    ; Exact'); hi=E.index('    ; Stock flags precomputed',lo)
E=E[:lo]+region+E[hi:]
out={}
for name,s in [('A_outline',A),('B_color_separation',B),('C_anchor_outline',C),('D_hybrid',D),('E_solid_hybrid',E)]:
 p=root/'work'/name;p.mkdir(exist_ok=True);(p/'maze.py').write_text(s);(p/'generator.diff').write_text(''.join(difflib.unified_diff(base.splitlines(True),s.splitlines(True),fromfile='HEALTH_II/maze.py',tofile=name+'/maze.py')))
 subprocess.run(['python','maze.py'],cwd=p,check=True);r=subprocess.run([str(dasm),'maze.asm','-f3','-omaze.bin','-lmaze.lst','-smaze.sym'],cwd=p,capture_output=True,text=True);(p/'build.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stdout+r.stderr
 b=(p/'maze.bin').read_bytes();assert len(b)==16384;assert b[:8192]==baseline[:8192];assert all(b[i*4096+0xfb0:i*4096+0xff0]==baseline[i*4096+0xfb0:i*4096+0xff0] and b[i*4096+0xffc:(i+1)*4096]==baseline[i*4096+0xffc:(i+1)*4096] for i in range(4))
 sy={k:int(v,16) for k,v in re.findall(r'^(\w+)\s+([0-9a-f]{4})\b',(p/'maze.sym').read_text(),re.M)};assert sy['RamEnd']==0xf8
 out[name]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'changed_bytes_by_bank':[sum(a!=z for a,z in zip(b[i:i+4096],baseline[i:i+4096])) for i in range(0,16384,4096)],'tails':{k:0xffb0-sy[k] for k in ('LogicEnd','HUDEnd','VideoEnd','PresentationEnd')},'ram':120,'stack':8}
 print(name,out[name])
(root/'evidence/builds.json').write_text(json.dumps(out,indent=2))
