#!/usr/bin/env python3
"""Exact gameplay-ROM visual fixtures; explicit RIOT RAM writes, not natural play."""
import argparse,sys,hashlib,json
from pathlib import Path
from collections import Counter
from PIL import Image,ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from stella import Stella,NEUTRAL,RIGHT,FIRE
P=argparse.ArgumentParser();P.add_argument('--core',required=True);P.add_argument('--rom',default='maze.bin');a=P.parse_args();d=Path('exact-pixels');d.mkdir(exist_ok=True)
m=Stella(a.core,a.rom,True)
for i in range(20):m.step(NEUTRAL)
r=m.ram
# Normal boot and ordinary fire.
assert r[30]==2;m.image.save(d/'title.png');m.step(FIRE);m.step(NEUTRAL);assert r[30]==0
# Actual ROM, no patching of code or registers. All five actors in row 2,
# two free goods and active money also in the same row.
def fixture(pos,clock=0,grace=60):
    for i,v in enumerate(pos):r[i]=v
    for i in range(5,13):r[i]=255
    for i in range(13,18):r[i]=0
    r[18]=3;r[19]=grace;r[20]=clock;r[30]=0;r[31]=0;r[0x6b]=pos[0];r[0x6c]=0;r[0x6d]=255;r[0x6e]=pos[0]
    for i in range(0x56,0x5a):r[i]=255
    r[28]=23;r[29]=100
fixture([22,16,17,19,20]);m.step(NEUTRAL);m.step(NEUTRAL)
assert list(r[:5])==[22,16,17,19,20];im=m.image.copy();im.save(d/'crowd.png');print('colors',im.size,im.getcolors(1000))
# TIA palette color $3e: select orange/yellow-orange pixels, not white/blue/green.
def orange(p):return p[0]>170 and 65<p[1]<225 and p[0]>p[1]+20 and p[1]>p[2]+25
xpos=[16,32,48,64,96,112,128,144]
counts=[sum(orange(p) for p in im.crop((xpos[c],25,xpos[c]+16,min(im.height,205))).getdata()) for c in [0,1,3,4]]
assert min(counts)>0,counts
# Natural controller horizontal interpolation from a known fixture.
fixture([57,0,7,32,39],clock=1,grace=60);r[29]=0
xs=[];ph=[];positions=[];white_counts=[]
for i in range(9):
    m.step(RIGHT if i==0 else NEUTRAL);xs.append(int(r[0x73]));ph.append(int(r[0x6c]));positions.append(int(r[0]));m.image.save(d/f'motion-{i}.png')
assert xs==sorted(xs) and len(set(xs))>=8 and positions[-1]==58 and ph[-1]==0,(xs,ph,positions)
# Fatal cart-only effect. Same exact ROM, direct fixture chooses frozen pose.
fixture([57,0,7,32,39],clock=0,grace=0);r[29]=0;r[0x6b]=58;r[0x6c]=4;r[0x6e]=58;r[18]=0;r[30]=1;r[31]=30
m.step(NEUTRAL);blast=m.image.copy();blast.save(d/'blast.png')
for _ in range(31):m.step(NEUTRAL)
after=m.image.copy();after.save(d/'after-blast.png');assert r[30]==1 and r[31]==0
# Compare white human and colored cart pixels in bottom arena, crop using actual player X.
x=int(r[0x73]); # rendered human start
# Position routine may introduce one color-clock offset. Keep the two ROIs non-overlapping.
# Inspect rows near the bottom of the visible arena, away from HUD and checkout.
y0=120;y1=min(im.height,205)
# Detect the actual human mask in a window around the nominal player X.
# TIA human is white, burst is red; compare color-specific pixel sets.
def white_pts(im):return {(xx,yy) for yy in range(y0,y1) for xx in range(max(0,x-3),min(160,x+9)) if min(im.getpixel((xx,yy)))>180 and max(im.getpixel((xx,yy)))-min(im.getpixel((xx,yy)))<15}
w0,w1=white_pts(blast),white_pts(after);print('human',x,len(w0),len(w1),'difference',len(w0^w1));assert w0 and w0==w1
cart_diff=sum(a!=b for a,b in zip(blast.crop((x+8,y0,min(160,x+20),y1)).getdata(),after.crop((x+8,y0,min(160,x+20),y1)).getdata()));assert cart_diff>0,cart_diff
m.step(FIRE);assert r[30]==0 and r[18]==3
m.close()
out=dict(rom_sha256=hashlib.sha256(Path(a.rom).read_bytes()).hexdigest(),classification='exact ROM, explicit RIOT RAM fixtures; motion and fire via controller',crowd_positions=[22,16,17,19,20],rival_cell_orange_pixels=counts,rendered_player_x=xs,move_phases=ph,tile_positions=positions,human_white_pixels=len(w0),human_white_pixel_delta=len(w0^w1),cart_roi_changed_pixels=cart_diff,title_start='PASS',ordinary_fire_restart='PASS')
Path('pixel-results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
