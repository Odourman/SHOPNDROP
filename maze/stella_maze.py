#!/usr/bin/env python3
"""Exact ROM Stella libretro driver, reusing the reference's qualified callback wrapper.
Controller-only random/rapid drivers never inspect RAM; directed agents read it but never write it.
"""
import argparse, json, random, subprocess, sys
from collections import Counter, deque
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from stella import Stella, NEUTRAL, UP, DOWN, LEFT, RIGHT, FIRE, RESET
MAP=['...##...','.##...#.','........','.#..##.#','..#..#..','.##..#..','.......#','#......#']
WALK={8*y+x for y,r in enumerate(MAP) for x,c in enumerate(r) if c=='.'}
SPAWN=(0,7,18,21,32,39,50,53); CASH=59; CAPS=(4,1,2,3,4)

def neighbors(p):
    x,y=p%8,p//8
    return [(q,a) for q,a in ((p-8,UP),(p+8,DOWN),(p-1,LEFT),(p+1,RIGHT)) if q in WALK and abs(q%8-x)+abs(q//8-y)==1]

def distances(t):
    d={t:0};q=deque([t])
    while q:
        p=q.popleft()
        for n,_ in neighbors(p):
            if n not in d:d[n]=d[p]+1;q.append(n)
    assert set(d)==WALK
    return d
DIST={t:distances(t) for t in WALK}

def bcd(r,lo,hi):
    a,b=r[lo],r[hi];assert (a&15)<10 and (a>>4)<10 and (b&15)<10 and (b>>4)<10
    return (b>>4)*1000+(b&15)*100+(a>>4)*10+(a&15)
def score(r):return (bcd(r,21,22)+10000*((r[0x6f]>>4)*10+(r[0x6f]&15)))*(-1 if r[23] else 1)
def best(r):return (bcd(r,24,25)+10000*((r[0x70]>>4)*10+(r[0x70]&15)))*(-1 if r[26] else 1)

class Driver:
    def __init__(self,style,seed):self.style=style;self.rng=random.Random(seed);self.last=NEUTRAL;self.purchases=0;self.stage=0
    def decide(self,r,frame):
        if self.style in ('random','rapid'):
            # Inputs depend only on seed and frame, not memory or observed outcome.
            if frame%1800==1799:return RESET
            if frame%120==119:return FIRE
            if frame% (8 if self.style=='random' else 2)==0:self.last=self.rng.choice((NEUTRAL,UP,DOWN,LEFT,RIGHT))
            return self.last
        if frame<30:return NEUTRAL
        if r[30]:return FIRE if r[30]==2 or not r[31] else NEUTRAL
        p=r[0x6b] if r[0x6c] else r[0];rivals=r[1:5];load=r[13];grace=r[19]
        if p not in WALK:return NEUTRAL
        if self.style=='collision' or self.style=='capture' and 11000<=frame<14500:
            target=min(rivals,key=lambda x:DIST[x][p]);return min(neighbors(p),key=lambda q:DIST[target][q[0]])[1] if p!=target else NEUTRAL
        if self.style=='capture' and 7000<=frame<11000 and r[29] and r[28] in WALK:target=r[28]
        else:
            threshold=4 if self.style=='aggressive' else (1,4,2,4)[self.purchases%4]
            free=[SPAWN[i] for i,v in enumerate(r[5:13]) if v==255]
            if load and (load>=threshold or not free):target=CASH
            elif free:target=min(free,key=lambda t:(DIST[t][p]+(DIST[CASH][t] if self.style=='cautious' else DIST[CASH][t]//3),t))
            else:target=CASH
        if p==target:return NEUTRAL
        def weight(q):
            n,a=q;danger=0 if grace else sum(18 if n==e else 4 if DIST[e][n]==1 else 0 for e in rivals)
            if self.style=='aggressive':danger//=3
            return DIST[target][n]+danger,a
        return min(neighbors(p),key=weight)[1]

def verify(r):
    assert set(r[:5])<=WALK,('position',list(r[:5]))
    assert len(set(r[1:5]))==4,('rival_overlap',list(r[:5]))
    reservations=[]
    for i in range(4):
        q,d,f=r[1+i],r[0x2e+i],r[0x32+i]
        if f:
            assert (f&7) and f<24 and d in {n for n,_ in neighbors(q)},('rival_edge',i,q,d,f)
            assert d not in r[1:5],('rival_destination',i,q,d)
            reservations.append(d)
    assert len(set(reservations))==len(reservations),('reserved_overlap',reservations)
    assert all(v in (0,1,2,3,4,255) for v in r[5:13]),('owner',list(r[5:13]))
    assert [r[5:13].count(i) for i in range(5)]==list(r[13:18]),('cargo',list(r[:18]))
    assert all(v<=cap for v,cap in zip(r[13:18],CAPS))
    assert r[18]<=3 and r[19]<=60 and r[30]<=2 and r[23]<=1 and r[26]<=1
    assert r[30]!=1 or r[18]==0
    s=score(r);b=best(r)
    assert -999999<=s<=999999 and -999999<=b<=999999
    assert all((r[i]&15)<10 and (r[i]>>4)<10 for i in [0x6f,0x70])
    assert r[0x6c]<=7 and r[0x6b] in WALK
    if r[0x6c]:assert r[0x6b] in {n for n,_ in neighbors(r[0])}
    assert s or r[23]==0
    if r[30]==1 and r[27]:assert b<=s
    return s

def run(a):
    m=Stella(a.core,a.rom,bool(a.video or a.images));driver=Driver(a.profile,a.seed);counts=Counter();timeline=[];kinds=set();prev=None;tape=bytearray();pending=None
    if a.images:Path(a.images).mkdir(parents=True,exist_ok=True)
    i=0; stall=0; rival_stall=0
    while i<a.frames and (not a.active_target or counts['active']<a.active_target):
        if i==30 and a.video:
            assert m.image is not None
            m.width,m.height=m.image.size
            m.pipe=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{m.width}x{m.height}','-r',str(m.fps),'-i','-','-vf','scale=640:480:flags=neighbor','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',a.video+'.video.mp4'],stdin=subprocess.PIPE)
            m.sound=open(a.video+'.pcm','wb')
        action=driver.decide(list(m.ram) if a.profile not in ('random','rapid') else None,i)
        tape.append(action);m.step(action);r=list(m.ram)
        if pending and m.image and a.images:m.image.save(Path(a.images)/(pending+'.png'));pending=None
        if i>=10:
            s=verify(r);counts['active']+=r[30]==0;counts['input_'+str(action)]+=1
            counts['best_observed']=min(counts.get('best_observed',0),s);counts['max_score']=max(counts.get('max_score',0),s);counts['max_progress']=max(counts.get('max_progress',0),r[0x5e]);events=[]
            if prev is not None:
                ps=score(prev)
                if r[30]==0 and prev[30]==0 and action!=RESET:
                    stall=stall+1 if r[5:13]==prev[5:13] else 0
                    rival_stall=rival_stall+1 if r[14:18]==prev[14:18] else 0
                    counts['max_inventory_stall_frames']=max(counts['max_inventory_stall_frames'],stall)
                    counts['max_rival_transaction_gap_frames']=max(counts['max_rival_transaction_gap_frames'],rival_stall)
                else:stall=0;rival_stall=0
                if prev[30] and not r[30]:events.append('start' if prev[30]==2 else 'restart')
                if r[18]<prev[18]:events.append('hit');counts['spill']+=bool(prev[13])
                if r[30]==1 and not prev[30]:events.append('game_over')
                if not r[30] and not prev[30] and action!=RESET:
                    if s<ps:events.append('full_checkout' if prev[13]==4 else 'partial_checkout');driver.purchases+=1
                    if s>ps:events.append('money');counts['money_positive']+=s>0
                    if r[13]>prev[13]:events.append('pickup')
                    for who in range(1,5):
                        counts['rival_checkout']+=r[13+who]<prev[13+who]
                        counts['rival_pickup']+=r[13+who]>prev[13+who]
                    if r[0x5e]>prev[0x5e]:
                        events.append('progress')
                        if r[0x5e] in (4,12):events.append('difficulty_'+str(r[0x5e]))
                    if len({p//8 for p in r[1:5]})==1:
                        counts['all_four_same_y']+=1
                        if a.images and counts['all_four_same_y']==1 and m.image:m.image.save(Path(a.images)/'natural-four-same-y.png')
            for ev in events:
                counts[ev]+=1
                if ev not in kinds or ev in ('game_over','money','full_checkout','partial_checkout') and len(timeline)<2000:timeline.append(dict(frame=i,event=ev,score=s,lives=r[18],cargo=r[13],positions=r[:5]))
                if a.images and ev not in kinds:pending=ev
                kinds.add(ev)
            prev=r
        i+=1
        if i%50000==0:print(f'{a.profile}: {i} frames / {counts["active"]} active',file=sys.stderr,flush=True)
    if a.active_target:assert counts['active']>=a.active_target,counts
    if m.pipe:
        m.pipe.stdin.close();assert m.pipe.wait()==0;m.sound.close()
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',a.video+'.video.mp4','-f','s16le','-ar',str(round(m.rate)),'-ac','2','-i',a.video+'.pcm','-af','apad','-shortest','-c:v','copy','-c:a','aac','-b:a','112k','-movflags','+faststart',a.video],check=True)
        assert Path(a.video+'.pcm').stat().st_size>10000
    if a.replay:Path(a.replay).write_bytes(tape)
    result=dict(engine='Stella libretro',profile=a.profile,seed=a.seed,frames=i,fps=m.fps,audio_rate=m.rate,audio_sample_frames=m.audio_samples,video_frames=m.video_frames,counts=dict(counts),timeline=timeline,controller_only=a.profile in ('random','rapid'))
    m.close();print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--rom',required=True);p.add_argument('--frames',type=int,default=600);p.add_argument('--active-target',type=int,default=0);p.add_argument('--profile',choices=('cautious','tactical','aggressive','collision','capture','random','rapid'),default='tactical');p.add_argument('--seed',type=int,default=47);p.add_argument('--images');p.add_argument('--video');p.add_argument('--replay');run(p.parse_args())
