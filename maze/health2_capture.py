#!/usr/bin/env python3
"""Capture actual Stella RGB and TIA PCM; natural replay or labeled restored RAM fixture."""
import argparse,sys,json,subprocess,hashlib,struct
from pathlib import Path
from stella import Stella,NEUTRAL
p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('core');p.add_argument('source');p.add_argument('output');p.add_argument('--start',type=int,default=0);p.add_argument('--frames',type=int,default=180);p.add_argument('--event',type=int);a=p.parse_args();out=Path(a.output);m=Stella(a.core,a.rom,False);indices=list(range(32))+list(range(0x2e,0x36))+[0x53,0x54]+list(range(0x55,0x5a))+[0x5d,0x5e]+list(range(0x6b,0x71))+[0x75,0x76]
if a.event is None:
 data=Path(a.source).read_bytes();assert len(data)>=a.start+a.frames
 for action in data[:a.start]:m.step(action)
 actions=data[a.start:a.start+a.frames];classification='natural controller replay, no RAM writes'
else:
 for _ in range(20):m.step(NEUTRAL)
 ev=next(e for e in json.loads(Path(a.source).read_text())['events'] if e['frame_to']==a.event)
 for i in indices:m.ram[i]=ev['old'][i]
 actions=bytes([ev['action']]+[NEUTRAL]*(a.frames-1));classification='restored snapshot of natural event, explicit RAM setup; controller only afterward'
# Stable NTSC geometry from the selected game; use callback to supply real frames.
m.width,m.height=160,228;m.record=True
v=str(out)+'.video.mp4';pcm=str(out)+'.pcm';m.pipe=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','160x228','-r',str(m.fps),'-i','-','-vf','scale=640:480:flags=neighbor','-c:v','libx264','-threads','1','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',v],stdin=subprocess.PIPE);m.sound=open(pcm,'wb');states=[]
for i,action in enumerate(actions):
 m.step(action);r=list(m.ram);states.append(dict(i=i,lives=r[18],grace=r[19],mode=r[30],blast=r[31],pos=r[0],phase=r[108],dest=r[107],cargo=r[13]))
m.pipe.stdin.close();assert m.pipe.wait()==0;m.sound.close();m.close();subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-f','s16le','-ar',str(round(m.rate)),'-ac','2','-i',pcm,'-af','apad','-shortest','-c:v','copy','-c:a','aac','-b:a','112k','-movflags','+faststart',str(out)],check=True);subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
raw=Path(pcm).read_bytes();probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]));result=dict(rom_sha256=hashlib.sha256(Path(a.rom).read_bytes()).hexdigest(),source_sha256=hashlib.sha256(Path(a.source).read_bytes()).hexdigest(),classification=classification,start=a.start,frames=a.frames,event=a.event,video_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),pcm_sha256=hashlib.sha256(raw).hexdigest(),pcm_nonzero=any(raw),duration=probe['format']['duration'],streams=[x['codec_name'] for x in probe['streams']],states=states);out.with_suffix('.json').write_text(json.dumps(result,indent=2));Path(v).unlink();Path(pcm).unlink();print(out,classification,probe['format']['duration'],result['pcm_nonzero'])
