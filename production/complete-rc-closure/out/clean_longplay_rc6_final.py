"""Deterministic screen-observing agent using real Stella keyboard events. No state injection."""
import os,time,subprocess,sys,json,heapq,math,collections
from pathlib import Path
import numpy as np, cv2
from Xlib import display,X
from Xlib.ext import xtest
D=Path(__file__).parent;R=D/'RC6';V=R/'closure_capture_final';V.mkdir(exist_ok=True);g=json.loads((R/'geometry.json').read_text());nodes=g['nodes'];edges=g['edges'];targets=g['targets']+[9,14,0];adj=[[] for _ in nodes]
for a,b in edges:
 w=abs(nodes[a][0]-nodes[b][0])*2+abs(nodes[a][1]-nodes[b][1]);adj[a].append((b,w));adj[b].append((a,w))
dists=[]
for t in targets:
 d=[99999]*len(nodes);d[t]=0;q=[(0,t)]
 while q:
  x,u=heapq.heappop(q)
  if x!=d[u]:continue
  for v,w in adj[u]:
   if d[v]>x+w:d[v]=x+w;heapq.heappush(q,(d[v],v))
 dists.append(d)
K=Path((D.parent/'kitpath').read_text().strip());env=dict(os.environ,HOME=str(V/'longplay_home'),SDL_VIDEODRIVER='x11',SDL_AUDIODRIVER='disk',SDL_DISKAUDIOFILE=str(V/'longplay_tia.raw'),LD_LIBRARY_PATH=str(K/'lib'),XDG_CONFIG_HOME=str(V/'longplay_home/config'),XDG_DATA_HOME=str(V/'longplay_home/data'),XDG_CACHE_HOME=str(V/'longplay_home/cache'));Path(env['HOME']).mkdir(exist_ok=True)
# Capture SDL float32 stereo directly, with explicitly requested sample rate; capture X11 at wall-clock pace.
log=open(V/'longplay_stella.log','w');p=subprocess.Popen([str(K/'bin/stella'),'-fullscreen','0','-video','software','-autopause','0','-bs','F6','-format','NTSC','-speed','1','-turbo','0','-tia.zoom','2','-audio.enabled','1','-audio.sample_rate','44100','-ss1x','1','-snapsavedir',str(V/'longplay_snaps'),'-snapname','int','-sssingle','0',str(R/'fixture_F6.bin')],env=env,stdout=log,stderr=log);(V/'longplay_snaps').mkdir(exist_ok=True)
xd=str(K/'bin/xdotool');w=None
for _ in range(80):
 r=subprocess.run([xd,'search','--onlyvisible','--pid',str(p.pid)],env=env,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
 if r.stdout.strip():w=int(r.stdout.strip().splitlines()[-1]);break
 time.sleep(.1)
assert w is not None
subprocess.run([xd,'windowfocus',str(w)],env=env,check=True)
d=display.Display();win=d.create_resource_object('window',w);geo=win.get_geometry();W,H=geo.width,geo.height
from Xlib import XK
keys={k:d.keysym_to_keycode(XK.string_to_keysym(k)) for k in ('Left','Right','Up','Down','space','F12')};pressed=None
start=None;f=None
flog=open(V/'longplay_input.jsonl','w',buffering=1)
def logevent(**kw):
 flog.write(json.dumps(dict(t=round(time.monotonic()-start,4),**kw))+'\n')
def send(k,down):
 xtest.fake_input(d,X.KeyPress if down else X.KeyRelease,keys[k]);d.sync();logevent(input=k,down=down)
def move(k):
 global pressed
 if pressed==k:return
 if pressed:send(pressed,False)
 pressed=k
 if k:send(k,True)
def fire():
 move(None);send('space',True);time.sleep(.095);send('space',False)
def snap():
 cv2.imwrite(str(V/('capture_%08d.png'%int((time.monotonic()-start)*1000))),cv2.cvtColor(screen(),cv2.COLOR_RGB2BGR))
def screen():
 raw=win.get_image(0,0,W,H,X.ZPixmap,0xffffffff);return np.frombuffer(raw.data.encode('latin1') if isinstance(raw.data,str) else raw.data,np.uint8).reshape(H,W,4)[:,:,:3][:,:,::-1]
def screenmask(grid):
 base=np.zeros((228,160),np.uint8);base[28:210]=np.repeat(np.repeat(np.array(grid,dtype=np.uint8)[5:96],2,axis=0),4,axis=1);return cv2.resize(base,(W,H),interpolation=cv2.INTER_NEAREST).astype(bool)
basewall=screenmask(g['stock_masks'][0]);wall_dilate=cv2.dilate(basewall.astype('uint8'),np.ones((3,3),np.uint8)).astype(bool)
itemmasks=[screenmask(g['stock_masks'][1<<i])&~basewall for i in range(3)]
fullwall=screenmask(g['stock_masks'][7]);full_dilate=cv2.dilate(fullwall.astype('uint8'),np.ones((3,3),np.uint8)).astype(bool)
def coord(img,col,who):
 m=(img[:,:,0]==col[0])&(img[:,:,1]==col[1])&(img[:,:,2]==col[2])&~full_dilate;n,lab,stat,cent=cv2.connectedComponentsWithStats(m.astype('uint8'),8);cand=[]
 for (x,y,w,h,area),cen in zip(stat[1:],cent[1:]):
  # P0/P1 6-8cc, 8 physical lines; Ball third 8cc. Reject HUD and shelf/wall components.
  if y<65 or y>430 or w<19 or w>34 or h<10 or h>20 or area<175 or area>650:continue
  # Actual A3 raster calibration: x core is x-6..x-1; native top y=2*floor(y/2)+14 (+1 for Ball).
  px=(x+w/2+14)/4;py=y*228/H-14-(who==2)
  # legal geometry distance weighted by horizontal display ratio
  err=min((2*(px-max(min(px,max(nodes[a][0],nodes[b][0])),min(nodes[a][0],nodes[b][0]))))**2+(py-max(min(py,max(nodes[a][1],nodes[b][1])),min(nodes[a][1],nodes[b][1])))**2 for a,b in edges)
  if err<50:cand.append((err,px,py,w,area))
 if not cand:return None
 _,x,y,w,a=min(cand);return (round(x,2),round(y,2),min(2,max(0,round((w-24)/4))))
def stock(img):
 return [bool((img[m].max(axis=1)>80).mean()>.40) for m in itemmasks]
def project(x,y):
 best=None
 for a,b in edges:
  ax,ay=nodes[a];bx,by=nodes[b];qx=max(min(x,max(ax,bx)),min(ax,bx));qy=max(min(y,max(ay,by)),min(ay,by));err=(2*(x-qx))**2+(y-qy)**2
  if best is None or err<best[0]:best=(err,a,b,qx,qy)
 return best[1:]
def cost(goal,pos):
 a,b,x,y=project(*pos[:2]);return min(dists[goal][a]+2*abs(x-nodes[a][0])+abs(y-nodes[a][1]),dists[goal][b]+2*abs(x-nodes[b][0])+abs(y-nodes[b][1]))
def direction(goal,pos):
 x,y=pos[:2];a,b,qx,qy=project(x,y);t=targets[goal]
 # if at or near node, approach/turn directly based on weighted path. Let ROM's bounded turn correct small overshoot.
 n=min(range(len(nodes)),key=lambda i:(2*(x-nodes[i][0]))**2+(y-nodes[i][1])**2)
 nx,ny=nodes[n]
 if abs(x-nx)<=3 and abs(y-ny)<=5:
  if n==t:return None
  nxt=min(adj[n],key=lambda v:v[1]+dists[goal][v[0]])[0];tx,ty=nodes[nxt];dx,dy=tx-nx,ty-ny
 else:
  end=min((a,b),key=lambda i:dists[goal][i]+2*abs(qx-nodes[i][0])+abs(qy-nodes[i][1]));tx,ty=nodes[end];dx,dy=tx-x,ty-y
  if abs(dx)<1 and abs(dy)<2:return None
 return ('Right' if dx>0 else 'Left') if abs(dx)*2>abs(dy) else ('Down' if dy>0 else 'Up')
try:
 raw=V/'longplay_tia.raw';offset=raw.stat().st_size/352800 if raw.exists() else 0
 start=time.monotonic();rec=open(V/'longplay_ffmpeg.log','w');duration=int(sys.argv[1]) if len(sys.argv)>1 else 320
 f=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','x11grab','-framerate','30','-window_id',str(w),'-i',os.environ['DISPLAY'],'-t',str(duration),'-an','-c:v','libx264','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p','-threads','2',str(V/'longplay_video.mp4')],stdout=rec,stderr=rec)
 logevent(event='capture_start',audio_offset=offset,window=[W,H],seconds=duration)
 time.sleep(.7);snap();fire();time.sleep(2.15);snap()
 logevent(event='opening_stereo_route');move('Left');time.sleep(1.48);move('Up');time.sleep(1.51);move(None);snap();logevent(event='opening_pickup',stock=stock(screen()),pos=coord(screen(),(153,153,32),0));fire();time.sleep(.12);snap();move('Down');time.sleep(1.67);move('Right');time.sleep(1.33);move(None);snap();logevent(event='opening_pay',stock=stock(screen()),pos=coord(screen(),(153,153,32),0));fire();time.sleep(.12);snap();goal=None;last_fire=-10;last_seen=time.monotonic();last_snap=0;last_restart=-10;lastpos=None;stuck=0;last_goal=None
 while time.monotonic()-start<duration-0.8:
  now=time.monotonic();t=now-start;img=screen();pos=coord(img,(153,153,32),0);s=stock(img)
  if pos is None:
   move(None)
   if now-last_seen>.9 and t-last_restart>2.7:
    logevent(event='no_actor_restart_attempt');snap();fire();last_restart=t;time.sleep(2.15);goal=None
   time.sleep(.08);continue
  last_seen=now;cargo=pos[2];r1=coord(img,(194,61,60),1);r2=coord(img,(121,221,251),2)
  if goal is None or goal<3 and (not s[goal] or cargo>=2) or goal==3 and cargo==0 or goal>=4 and (any(s) or cargo>0):
   if cargo>=2 or cargo>0 and (not any(s) or int(t//23)%2==0):goal=3
   elif any(s):goal=min((i for i in range(3) if s[i]),key=lambda i:cost(i,pos)-(5 if i==0 else 0))
   else:goal=4+int(t//8)%3
  tx,ty=nodes[targets[goal]];near=abs(pos[0]-tx)<=4 and abs(pos[1]-ty)<=6
  if near and t-last_fire>.35 and (goal<3 and s[goal] and cargo<2 or goal==3 and cargo>0):
   logevent(event='action_attempt',goal=goal,pos=pos,cargo=cargo,stock=s);fire();last_fire=t;time.sleep(.06);snap();goal=None
  elif near:
   if goal>=4:goal=4+(goal-4+1)%3
   move(None)
  else:
   k=direction(goal,pos);move(k)
  if t-last_snap>=.75:
   logevent(event='sample',pos=pos,rivals=[r1,r2],stock=s,goal=goal,dir=pressed,audio_bytes=raw.stat().st_size if raw.exists() else 0);last_snap=t
  if lastpos is not None and abs(lastpos[0]-pos[0])<.5 and abs(lastpos[1]-pos[1])<.5 and pressed:stuck+=1
  else:stuck=0
  if stuck>=15:
   # observed agent navigation recovery, no game state changes; reverse then replan.
   logevent(event='agent_recovery',pos=pos,goal=goal);move({'Left':'Right','Right':'Left','Up':'Down','Down':'Up'}[pressed]);time.sleep(.18);move(None);goal=None;stuck=0
  lastpos=pos;time.sleep(.055)
 move(None);snap();f.wait(timeout=10);logevent(event='capture_end',ffmpeg_exit=f.returncode)
finally:
 if start is not None:
  try:move(None)
  except Exception:pass
 p.terminate()
 try:p.wait(timeout=5)
 except subprocess.TimeoutExpired:p.kill();p.wait()
 if f is not None and f.poll() is None:f.terminate();f.wait()
# SDL disk float stereo exact bytes. offset measured from raw byte count immediately before capture.
raw=V/'longplay_tia.raw';audio_duration=raw.stat().st_size/352800
subprocess.run(['ffmpeg','-hide_banner','-loglevel','warning','-y','-i',str(V/'longplay_video.mp4'),'-f','f32le','-ar','44100','-ac','2','-ss',str(offset),'-i',str(raw),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-af','apad','-shortest',str(R/'longplay_final.mp4')],check=True)
print(json.dumps(dict(audio_duration=audio_duration,audio_offset=offset,video=str(R/'longplay_final.mp4'))),flush=True)
