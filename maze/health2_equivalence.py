#!/usr/bin/env python3
"""Matched controller replay with persistent-state and exact RGB/audio hashes."""
import sys,json,hashlib,struct
from pathlib import Path
from stella import Stella
rom,core,tape,out=sys.argv[1:5];m=Stella(core,rom,True);rgb=hashlib.sha256();state=hashlib.sha256();audio=hashlib.sha256();data=Path(tape).read_bytes();indices=list(range(32))+list(range(0x2e,0x36))+[0x53,0x54]+list(range(0x55,0x5a))+[0x5d,0x5e]+list(range(0x6b,0x71))+[0x75,0x76]
class Sink:
 def write(self,d):audio.update(d)
m.sound=Sink()
for action in data:
 m.step(action);state.update(bytes(m.ram[j] for j in indices));im=m.image
 if im:rgb.update(struct.pack('<II',*im.size));rgb.update(im.tobytes())
m.sound=None;m.close();result=dict(rom_sha256=hashlib.sha256(Path(rom).read_bytes()).hexdigest(),tape_sha256=hashlib.sha256(data).hexdigest(),frames=len(data),state_bytes=len(data)*len(indices),state_sha256=state.hexdigest(),rgb_sha256=rgb.hexdigest(),audio_sha256=audio.hexdigest(),video_frames=m.video_frames,audio_sample_frames=m.audio_samples);Path(out).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
