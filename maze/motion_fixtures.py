#!/usr/bin/env python3
"""Directed exact-ROM RIOT RAM fixtures, separate from natural gameplay and controller tests."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from stella import *
rom=Path(sys.argv[1]);m=Stella(sys.argv[2],rom,True);results=[];out=Path('campaign/rc2-fixtures');out.mkdir(exist_ok=True)
for i in range(20):m.step(NEUTRAL)
def fixture(ps,grace=60,clock=1):
 r=m.ram
 for i,p in enumerate(ps):r[i]=p
 for i in range(8):r[5+i]=255
 for i in range(5):r[13+i]=0
 for i in range(4):r[0x2e+i]=ps[i+1];r[0x32+i]=0;r[0x56+i]=255
 r[18]=3;r[19]=grace;r[20]=clock;r[29]=0;r[30]=0;r[31]=0;r[0x6b]=ps[0];r[0x6c]=0;r[0x6d]=255;r[0x6e]=ps[0];r[0x5e]=0
 return r
def ok(name,details):results.append({'test':name,'result':'PASS',**details})
# Actual motion phase progression on one rival, no RAM writes during the sequence.
r=fixture([57,16,7,32,39]);r[0x2e]=17;r[0x32]=1
states=[]
for i in range(7):
 m.step(NEUTRAL);states.append([r[1],r[0x2e],r[0x32]])
assert states[-1][0]==17 and states[-1][2]==0 and all(s[0]==16 for s in states[:-1]),states
ok('eight_step_rival_arrival',{'states':states})
# Controller reversal after 3 substeps, returns to origin without teleporting.
r=fixture([57,0,7,32,39]);m.step(RIGHT);m.step(NEUTRAL);m.step(NEUTRAL);before=(r[0],r[0x6b],r[0x6c]);m.step(LEFT);after=(r[0],r[0x6b],r[0x6c]);m.step(NEUTRAL);m.step(NEUTRAL);m.step(NEUTRAL);end=(r[0],r[0x6c]);assert before==(57,58,3) and after[0]==58 and after[1]==57 and end==(57,0),(before,after,end)
ok('mid_edge_reverse',{'before':before,'after':after,'end':end})
# Four simultaneous moving rivals including vertical edges, adjacent player.
r=fixture([18,16,20,22,23],grace=60,clock=1)
for j,d,f in [(0,17,3),(1,19,3),(2,30,11),(3,15,19)]:r[0x2e+j]=d;r[0x32+j]=f
pre=list(r);m.step(NEUTRAL);m.image.save(out/'all-motion.png');assert r[18]==3
ok('simultaneous_rival_motion',{'origins':pre[1:5],'destinations':pre[0x2e:0x32],'phases':pre[0x32:0x36]})
# Actual ROM, same human nibble through two cart-only burst masks. Pixel comparison on exact sprite ROI.
r=fixture([57,0,7,32,39],grace=0);r[18]=0;r[30]=1;r[31]=30;m.step(NEUTRAL);a=m.image.copy();a.save(out/'burst-a.png');r[31]=10;m.step(NEUTRAL);b=m.image.copy();b.save(out/'burst-b.png');x=32
# Sprite starts around x=32, human occupies left 8 clocks. White pixels must remain unchanged.
def white(i):return {(x,y) for y in range(180,215) for x in range(30,38) if i.getpixel((x,y))==(234,234,233)}
wa,wb=white(a),white(b);delta=sum(a.getpixel((x,y))!=b.getpixel((x,y)) for y in range(180,215) for x in range(38,46));assert wa and wa==wb and delta>0,(len(wa),len(wb),len(wa^wb),delta)
ok('cart_only_burst',{'human_white_pixels':len(wa),'human_delta':len(wa^wb),'cart_delta':delta})
# Real title and game-over result screen, ordinary restart (not modified ROM).
while r[31]:m.step(NEUTRAL)
m.step(NEUTRAL);m.image.save(out/'gameover.png');m.step(FIRE);assert r[30]==0 and r[18]==3
ok('ordinary_restart',{})
m.close();data={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'classification':'directed RAM setup; real unpatched ROM; controller only within each sequence','tests':results};Path('campaign/motion-fixtures.json').write_text(json.dumps(data,indent=2));print(json.dumps(data,indent=2))
