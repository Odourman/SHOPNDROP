#!/usr/bin/env python3
"""Exact ROM native Stella debugger controller-pin campaign; no game RAM/ROM writes.
Block frames are conservatively counted only when both endpoint modes are active and inputs stable.
Host append shim changes .dump file output mode only. Each sample has native RAM, CPU, input pins,
previous raster line count and native frame-counter low byte (read via debugger pseudo-registers).
"""
import os,sys,time,json,subprocess,pathlib,re,hashlib,heapq,math,random,collections,signal,struct,gzip
D=pathlib.Path(__file__).resolve().parent; R=D/'out/RC6'; K=pathlib.Path((D/'kitpath').read_text().strip()); ROM=R/'fixture_F6.bin'; EXPECT='8a0f3a9399936e88bfe4a5e459fee01e5269384537c2bfffc5aea5bed8f90074';assert hashlib.sha256(ROM.read_bytes()).hexdigest()==EXPECT
G=json.loads((R/'geometry.json').read_text()); N=[tuple(x) for x in G['nodes']]; T=G['targets']; E=G['edges']; AD=[[] for _ in N]; LEG=set(); LINKS=collections.defaultdict(list)
for a,b in E:
 x,y=N[a];xx,yy=N[b];dx=(xx>x)-(xx<x);dy=(yy>y)-(yy<y);w=abs(xx-x)*2+abs(yy-y)*1.2;AD[a].append((b,w));AD[b].append((a,w));LEG.add((x,y));
 while (x,y)!=(xx,yy):
  p=(x,y);q=(x+dx,y+dy);LINKS[p].append(q);LINKS[q].append(p);LEG.add(q);x,y=q
SYM={m.group(1):int(m.group(2),16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]{4})\s',(R/'bank0.sym').read_text(),re.M)}
def val(r,k,n=1):a=SYM[k]-128;return r[a] if n==1 else list(r[a:a+n])
def parse(lines):
 assert len(lines)==14,(len(lines),lines[-4:]); r=[]
 for l in lines[:8]:r.extend(int(x,16) for x in l.split(': ')[1].replace('-','').split())
 assert len(r)==128; cpu=[int(x,16) for x in lines[9].split(': ')[1].replace('-','').split()]; inp=[int(x,16) for x in lines[11].split(': ')[1].replace('-','').split()];scan=int(lines[12].split(':')[0],16);fc=int(lines[13].split(':')[0],16)-256;return bytes(r),cpu,inp,scan,fc
DUMP='dump 80 ff 7\ndump {_scanEnd} {_scanEnd} 1\ndump {(_fCount&$ff)+$100} {(_fCount&$ff)+$100} 1\n'
DIRS={'Right':(1,0),'Left':(-1,0),'Up':(0,-1),'Down':(0,1)}
# shortest path over all centers with per-direction native pacing; goal choice can penalize risky routes.
def next_step(pos,target,rivals,policy,grace):
 if pos==target:return None,0
 # Dijkstra on 994 points, stop at start; direct path and risk weighted from actual observed state.
 d={target:0}; q=[(0,target)]; prev={}
 while q:
  dist,u=heapq.heappop(q)
  if dist!=d[u]:continue
  if u==pos:break
  for v in LINKS[u]:
   w=2 if u[0]!=v[0] else 1.2
   if policy==2 and not grace:
    for rx,ry in rivals:
     if abs(v[0]-rx)<15 and abs(v[1]-ry)<15:w+=2.5
   nd=dist+w
   if nd<d.get(v,1e9):d[v]=nd;prev[v]=u;heapq.heappush(q,(nd,v))
 if pos not in prev:return None,0
 nxt=prev[pos]; delta=(nxt[0]-pos[0],nxt[1]-pos[1]); direction=next(k for k,v in DIRS.items() if v==delta);n=1; u=nxt
 while u!=target and u in prev:
  v=prev[u]
  if (v[0]-u[0],v[1]-u[1])!=delta:break
  # Replan at every junction even if continuing straight.
  if len(LINKS[u])>2:break
  n+=1;u=v
 return direction,n

def distance(pos,target):
 # graph distance (only used in goal ranking); reuse exact movement geometry
 d={pos:0};q=[(0,pos)]
 while q:
  w,u=heapq.heappop(q)
  if w!=d[u]:continue
  if u==target:return w
  for v in LINKS[u]:
   z=w+(2 if u[0]!=v[0] else 1.2)
   if z<d.get(v,1e9):d[v]=z;heapq.heappush(q,(z,v))
 return 1e9

def main():
 name=sys.argv[1];goal_active=int(sys.argv[2]);policy=int(sys.argv[3]); seed=int(sys.argv[4]);B=D/name;B.mkdir(exist_ok=False); rng=random.Random(seed)
 env=dict(os.environ,SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='x11',SHOP_DUMP_PREFIX=str(B/'fixture_F6_dbg_'),LD_PRELOAD=str(D/'append_dump.so'),HOME=str(B),XDG_CONFIG_HOME=str(B/'config'),XDG_DATA_HOME=str(B/'data'),XDG_CACHE_HOME=str(B/'cache'),LD_LIBRARY_PATH=str(K/'lib'))
 (B/'autoexec.script').write_text('exec '+str(B/'initial.script')+' batch\n');(B/'initial.script').write_text('base 16\nframe #3\n'+DUMP)
 f=open(B/'stella.log','w'); p=subprocess.Popen([str(K/'bin/stella'),'-basedir',str(B),'-userdir',str(B),'-debug','-bs','F6','-format','NTSC','-audio.enabled','0','-video','software','-dbg.res','1200x800','-autopause','0',str(ROM)],env=env,stdout=f,stderr=f)
 xd=str(K/'bin/xdotool');dump=B/'fixture_F6_dbg_batch.dump';t0=time.monotonic();of=0;fr=0;seq=0;act=0;counts=collections.Counter();errors=[];prev=None;control=(frozenset(),False);goal=None;lastgoal=None;patrol=0;minTimer=255;done=False;logs=open(B/'blocks.jsonl','w',buffering=1);tape=open(B/'input.script','w',buffering=1)
 def waitdump(n=14):
  nonlocal of
  deadline=time.monotonic()+30
  while time.monotonic()<deadline:
   if p.poll() is not None:raise RuntimeError('Stella terminated '+str(p.returncode))
   if dump.exists():
    with dump.open('rb') as h:h.seek(of);b=h.read()
    if len(b.splitlines())>=n and b.endswith(b'\n'):
     lines=b.decode().splitlines(); assert len(lines)==n,(len(lines),n);of+=len(b);return parse(lines)
   time.sleep(.002)
  raise TimeoutError('no dump at '+str(of))
 def status():
  summary=dict(rom=EXPECT,policy=policy,seed=seed,frames=fr,active_lower_bound=act,counts=dict(counts),minTimer=minTimer,errors=errors[-30:],seconds=time.monotonic()-t0,complete=done)
  temp=B/'status.tmp';temp.write_text(json.dumps(summary,indent=2));temp.rename(B/'status.json')
 try:
  prev=waitdump();assert prev[3]==262; fr=3
  w=subprocess.check_output([xd,'search','--onlyvisible','--pid',str(p.pid)],env=env,text=True).strip().splitlines()[-1];subprocess.run([xd,'windowfocus',w],env=env,check=True)
  from Xlib import display,X,XK
  from Xlib.ext import xtest
  disp=display.Display();keys=[disp.keysym_to_keycode(XK.string_to_keysym('space' if ch==' ' else ch)) for ch in 'exec b batch'];keys.append(disp.keysym_to_keycode(XK.string_to_keysym('Return')))
  def trigger():
   for k in keys:
    xtest.fake_input(disp,X.KeyPress,k);xtest.fake_input(disp,X.KeyRelease,k)
   disp.sync()
  # Native command flow only. Controller pin commands are active-low, no direct memory/state manipulation.
  while act<goal_active and fr<goal_active*3+1000:
   r,cpu,inp,scan,fc=prev;mode=val(r,'mode');fireHeld=val(r,'fireHeld');pos=tuple([r[0],r[3]]);rivals=[(r[1],r[4]),(r[2],r[5])];own=val(r,'owner',3);cargo=own.count(1);direction=None;extra_direction=None;fire=False;n=1; action=''
   if mode==1 or mode==3:
    goal=None
    if mode==3 and val(r,'ready')>0:n=val(r,'ready')+1;action='terminal_wait'
    elif fireHeld:n=2;action='restart_release'
    else:fire=True;n=1;action='restart_press' if mode==3 else 'title_press'
   elif mode==2:
    goal=None;n=max(1,val(r,'ready')+1);action='ready'
   elif mode==0:
    if pos not in LEG:raise RuntimeError('illegal pos '+str(pos))
    stock=[i for i in range(3) if own[i]==0]
    if goal is None or goal<3 and (own[goal]!=0 or cargo>=2) or goal==3 and cargo==0 or goal>=4 and (stock or cargo):
     if cargo>=2 or (cargo and (not stock or policy==0 or policy==2 and rng.random()<.30)):goal=3
     elif stock:
      if policy==1:goal=min(stock,key=lambda i:(distance(pos,N[T[i]])-20*[5,3,2][i],i))
      elif policy==2:goal=min(stock,key=lambda i:distance(pos,N[T[i]])+rng.randrange(25))
      elif policy==3:goal=rng.choice(stock)
      else:goal=min(stock,key=lambda i:distance(pos,N[T[i]]))
     else:goal=4+rng.randrange(len(N))
    tgt=N[T[goal]] if goal<4 else N[goal-4]
    if goal<4 and pos==tgt:
     if fireHeld:action='rearm';n=1
     else:fire=True;n=1;action='pay' if goal==3 else 'pickup_'+str(goal)
    elif pos==tgt:goal=None;action='patrol_replan';n=1
    else:
     direction,steps=next_step(pos,tgt,rivals,policy,val(r,'grace'));rate=6 if direction in ('Right','Left') else 10;phase=val(r,'phase');n=max(1,math.ceil((12*steps-phase)/rate));n=min(n,80)
     # Variations: sample smaller chunks near rivals or occasional neutral/reversal/diagonal inputs.
     if policy==2 and rng.random()<.025:n=1;direction=None;action='neutral_probe'
     else:action='move'
     if policy==3:
      # Deliberate varying hold, diagonal early turns, reversals and neutral, always through native pins.
      x=rng.random()
      if x<.10:fire=True;action='move_held_fire'
      elif x<.17:
       extra_direction=rng.choice(('Up','Down') if direction in ('Right','Left') else ('Left','Right'));n=min(n,rng.randrange(2,13));action='diagonal'
      elif x<.22:
       direction={'Right':'Left','Left':'Right','Up':'Down','Down':'Up'}[direction];n=min(n,rng.randrange(1,10));action='reverse'
      elif x<.25:direction=None;n=rng.randrange(1,8);action='neutral'
   else:raise RuntimeError('invalid mode '+str(mode))
   # Keep one constant controller state for a block; no hidden restart can occur in an active->active block.
   commands=[];pressed=frozenset(k for k in (direction,extra_direction) if k is not None)
   for k in DIRS:
    if (k in control[0])!=(k in pressed):commands.append('joy0'+k+' '+('0' if k in pressed else '1'))
   if control[1]!=fire:commands.append('joy0Fire '+('0' if fire else '1'))
   control=(pressed,fire);commands.append('frame #'+str(n));script='\n'.join(commands)+'\n'+DUMP;(B/'b.script').write_text(script);tape.write(script)
   trigger()
   new=waitdump();r2,c2,in2,sl2,fc2=new;seq+=1;fr+=n
   nm=val(r2,'mode');np0=(r2[0],r2[3]);newowner=val(r2,'owner',3);score=val(r,'scoreHi')*256+val(r,'scoreLo');score2=val(r2,'scoreHi')*256+val(r2,'scoreLo');lives=val(r,'lives');lives2=val(r2,'lives');timer=val(r2,'minTimer');minTimer=min(minTimer,timer)
   if (fc2-fc)%256!=n:errors.append([seq,'frame_count',fc,fc2,n])
   if sl2!=262:errors.append([seq,'raster',sl2])
   if val(r2,'timerFault')!=val(r,'timerFault') or timer<=1:errors.append([seq,'timer',val(r2,'timerFault'),timer])
   if c2[2]<0xf4:errors.append([seq,'stack',c2[2]])
   if any((r2[i],r2[3+i]) not in LEG for i in range(3)):errors.append([seq,'illegal',list(r2[:6])])
   if any(o not in range(4) for o in newowner) or any(newowner.count(i)>2 for i in range(1,4)) or val(r2,'cargo',3)!=[newowner.count(i) for i in range(1,4)] or val(r2,'stock')!=sum(1<<i for i,o in enumerate(newowner) if not o):errors.append([seq,'ownership',newowner])
   if (in2[0]&0xf0)!=(0xf0 &~sum({'Right':0x80,'Left':0x40,'Up':0x10,'Down':0x20}[k] for k in pressed)) or bool(in2[12]&0x80)==fire:errors.append([seq,'input_pin',direction,fire,in2])
   if mode==0 and nm in (0,3) and (not fire or fireHeld):
    if score2>score or any(b==1 and a!=1 for a,b in zip(own,newowner)):errors.append([seq,'uncommanded_transaction',fire,fireHeld,own,newowner,score,score2])
   if mode==3 and nm==2 and (score2 or lives2!=3 or newowner!=[0,0,0] or val(r2,'bestLo')!=val(r,'bestLo') or val(r2,'bestHi')!=val(r,'bestHi')):errors.append([seq,'restart_reset',score2,lives2,newowner])
   if mode==0 and nm==0:act+=n;counts['active_blocks']+=1
   else:counts['excluded_transition_frames']+=n
   if mode==nm==0 and not (abs(np0[0]-pos[0])+abs(np0[1]-pos[1])<=n):errors.append([seq,'movement',pos,np0,n])
   if mode==0 and lives2<lives:counts['hits']+=lives-lives2
   if mode==0 and nm==3:counts['fatal']+=1
   if mode==3 and nm==2:counts['restart']+=1
   if mode==1 and nm==2:counts['title_start']+=1
   if mode==0 and nm in (0,3):
    if score2<score:errors.append([seq,'score_reversal',score,score2])
    if score2>score:counts['player_payment']+=1
    if newowner!=own:counts['owner_changed_blocks']+=1
    for a,b in zip(own,newowner):
     if a!=b:
      if b in (2,3):counts['cpu_pickup_observed']+=1
      if a in (2,3) and b!=a:counts['cpu_release_observed']+=1
      if b==1:counts['player_pickup_observed']+=1
    for i in (2,3):
     if own.count(i)>newowner.count(i):counts['cpu_unload_blocks']+=1
   counts['action_'+action]+=1;counts['mode_end_'+str(nm)]+=1;counts['raster_samples_'+str(sl2)]+=1
   if action.startswith('pickup') or action=='pay':
    ev=val(r2,'newEvent');counts['action_event_'+str(ev)]+=1
    if ev in (1,2):counts['successful_fire']+=1;goal=None
    elif ev in (5,6,8):goal=None
   logs.write(json.dumps(dict(seq=seq,frame=fr,n=n,mode0=mode,mode1=nm,action=action,direction=direction,extra_direction=extra_direction,fire=fire,goal=goal,active=act,ram=r2.hex(),cpu=c2,input=in2,raster=sl2,fc=fc2,events=val(r2,'newEvent'),errors=errors[-1:] if errors else []),separators=(',',':'))+'\n')
   prev=new
   if seq%20==0 or errors:status()
   if errors:raise RuntimeError(str(errors[-1]))
  done=act>=goal_active;status()
 finally:
  status();logs.close();tape.close();p.terminate()
  try:p.wait(timeout=5)
  except subprocess.TimeoutExpired:p.kill();p.wait()
  f.close()
 print((B/'status.json').read_text())
if __name__=='__main__':main()
