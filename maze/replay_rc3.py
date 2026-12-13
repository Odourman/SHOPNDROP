#!/usr/bin/env python3
"""Read-only tape replay, independently expected logical markers and fine-X silhouette pixels."""
import sys,json,hashlib,subprocess
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from stella import Stella
rom,core,tape,out=map(Path,sys.argv[1:5]);candidate='--candidate' in sys.argv
video=sys.argv[sys.argv.index('--video')+1] if '--video' in sys.argv else None
m=Stella(str(core),str(rom),candidate or bool(video));c=Counter();faults=[];states=bytearray();xs=[16,32,48,64,96,112,128,144];orange=(253,181,104);green=(134,253,133)
# Only persistent game state; rendering scratch explicitly excluded.
indices=list(range(32))+list(range(0x2e,0x36))+[0x53,0x54]+list(range(0x55,0x5a))+[0x5d,0x5e]+list(range(0x6b,0x71))+[0x75,0x76]
shapes=[(8,orange),(8,orange),(12,(121,134,251)),(8,orange),(12,(90,100,224)),(14,(121,134,251)),(10,orange),(10,orange),(14,(121,134,251)),(10,(90,100,224)),(10,(90,100,224))]
for i,a in enumerate(tape.read_bytes()):
 if i==30 and video:
  m.width,m.height=m.image.size
  m.pipe=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{m.width}x{m.height}','-r',str(m.fps),'-i','-','-vf','scale=640:480:flags=neighbor','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',video+'.video.mp4'],stdin=subprocess.PIPE)
  m.sound=open(video+'.pcm','wb')
 pre=list(m.ram);m.step(a);states.extend(m.ram[j] for j in indices)
 if not candidate or i<32 or pre[30]!=0:continue
 im=m.image
 if im is None or im.size!=(160,228):c['geometry_fault']+=1;continue
 c['active_frames']+=1
 pix=im.load()
 rps=[pre[0x2e+j] if pre[0x32+j]&7>=4 else pre[j+1] for j in range(4)]
 crowd=len(set(p//8 for p in rps))==1;c['crowded_frames']+=crowd
 all_full=True
 for j,p in enumerate(rps):
  origin=pre[j+1];dest=pre[0x2e+j];phase=pre[0x32+j]&7
  x=xs[origin%8]
  if phase and abs(dest-origin)==1:x+=(xs[dest%8]-x)*phase//8
  x=x//4*4; y=32+22*(p//8);mx=xs[p%8]
  near=any(abs(p%8-q%8)<=1 and abs(p//8-q//8)<=1 for q in (pre[0],pre[0x6b]))
  marker=all(pix[xx,y]==orange for xx in range(mx,mx+4))
  head=all(pix[xx,y+3]==orange for xx in range(x,x+4))
  cart=all(pix[xx,y+9]==orange for xx in range(x+8,x+12))
  full=all(pix[xx,y+3+dy]==col for dy,(bits,col) in enumerate(shapes) for cell in range(4) if bits&(8>>cell) for xx in range(x+4*cell,x+4*cell+4))
  c['full_11line_samples']+=full;c['full_11line_nonnear']+=full and not near
  c['samples']+=1;c['marker_visible']+=marker;c['head_visible']+=head;c['cart_visible']+=cart;c['both_visible']+=head and cart;c['near']+=near;c['near_marker_visible']+=near and marker;c['dangerous_near']+=near and pre[19]==0;c['dangerous_near_marker_visible']+=near and pre[19]==0 and marker
  c['not_near_samples']+=not near;c['not_near_both_visible']+=not near and head and cart
  c['horizontal_moving_samples']+=bool(phase and abs(dest-origin)==1);c['horizontal_moving_both_visible']+=bool(phase and abs(dest-origin)==1 and head and cart)
  all_full &= head and cart
  if not marker or (not near and not (head and cart)):
   c['marker_faults']+=not marker;c['nonnear_shape_faults']+=not near and not (head and cart)
   if len(faults)<24:
    faults.append(dict(frame=i,rival=j+1,origin=origin,destination=dest,phase=phase,contact=p,fine_x=x,marker=marker,head=head,cart=cart,near=near));im.save(str(out)+f'-fault-{len(faults)}.png')
 if crowd:c['crowded_all_full']+=all_full
 if pre[29]:
  c['money_samples']+=1;xx=xs[pre[28]%8];yy=32+22*(pre[28]//8)
  c['money_green_visible']+=any(pix[a,b]==green for a in range(xx,min(xx+16,160)) for b in range(yy+15,yy+23) if b<228)
if video:
 m.pipe.stdin.close();assert m.pipe.wait()==0;m.sound.close();subprocess.run(['ffmpeg','-y','-loglevel','error','-i',video+'.video.mp4','-f','s16le','-ar',str(round(m.rate)),'-ac','2','-i',video+'.pcm','-af','apad','-shortest','-c:v','copy','-c:a','aac','-b:a','112k','-movflags','+faststart',video],check=True)
 c['video_frames']=m.video_frames;c['audio_sample_frames']=m.audio_samples
m.close();out.with_suffix('.states').write_bytes(states);res={'rom_sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),'tape_sha256':hashlib.sha256(tape.read_bytes()).hexdigest(),'state_indices':indices,'counts':dict(c),'faults':faults};out.with_suffix('.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
