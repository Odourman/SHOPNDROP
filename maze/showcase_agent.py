#!/usr/bin/env python3
"""Read-only predictive controller agent. Predicts rival movement but never writes RIOT RAM."""
import argparse, heapq, random, json, os, sys
import stella_maze as base
from stella_maze import *
SCHEDULES={'A':([4,12,20,28],[4,9,14,20,25,30],[2,4,10,14,18,22,26,30]),'B':([4,9,14,20,25,30],[0,4,8,12,16,20,24,28],[0,2,4,8,10,12,16,18,20,24,26,28]),'C':([4,15,26],[4,12,20,28],[2,4,10,15,21,26])}
ORDER=[UP,DOWN,LEFT,RIGHT]
DIR={a:i for i,a in enumerate(ORDER)}
ADJ={p:[next((q for q,aa in neighbors(p) if aa==a),p) for a in ORDER] for p in WALK}
VALUE=[5,4,7,6,3,2,1,0]
ROUTE={t:{p:min(ADJ[p],key=lambda q:DIST[t][q]) for p in WALK} for t in SPAWN+(CASH,)}
BALANCE=os.environ.get('BALANCE','B')
MOTION=os.environ.get('MOTION','1')=='1'
def predict(r,horizon):
    p=list(r[1:5]);owners=list(r[5:13]);loads=list(r[14:18]);targets=list(r[0x56:0x5a]);clock=r[20];rng=r[0x54];steps=r[0x55-1] # replaced by symbol-verified offsets below
    rng=r[0x53];steps=r[0x54] # actual offsets supplied by maze.sym
    stage=0 if r[0x5e]<4 else 1 if r[0x5e]<12 else 2
    out=[]
    dests=list(r[0x2e:0x32]); phases=[x&7 for x in r[0x32:0x36]] if MOTION else [0]*4
    for i in range(horizon):
        clock=(clock+1)&255;rng=((rng<<1) ^ (0x1d if rng&128 else 0))&255
        if BALANCE=='RC1':tick=(clock&3)==0 if stage==0 else (clock&1)==0 and (stage==2 or clock&7!=6)
        else:tick=(clock&31) in SCHEDULES[BALANCE][stage]
        if MOTION:
            for k in range(4):
                if phases[k]:
                    phases[k]=(phases[k]+1)&7
                    if not phases[k]:p[k]=dests[k]
        if tick:
            steps=(steps+1)&255;k=steps&3;who=k+1;t=targets[k]
            if phases[k]:tick=False;t=targets[k] if targets[k]<=8 else 8
            elif loads[k]>=CAPS[who]:t=8
            elif t>=8 or owners[t]!=255:
                free=[j for j in range(8) if owners[j]==255]
                if free:
                    if who<=2:t=min(free,key=lambda j:(DIST[SPAWN[j]][p[k] if who==1 else r[0]],-j))
                    elif who==3:t=next(j for j in VALUE if j in free)
                    else:t=min(free,key=lambda j:(j-(rng^steps))&7)
                else:t=8 if loads[k] else rng&7
            targets[k]=t;dest=SPAWN[t] if t<8 else CASH;q=ROUTE[dest][p[k]];other={p[j] for j in range(4) if j!=k}|{dests[j] for j in range(4) if j!=k and phases[j]}
            if q in other:q=next((ADJ[p[k]][(who+j)&3] for j in range(4) if ADJ[p[k]][(who+j)&3] not in other and ADJ[p[k]][(who+j)&3]!=p[k]),p[k])
            if tick:
                if MOTION and q!=p[k]:dests[k]=q;phases[k]=1
                elif not MOTION:p[k]=q
        for k,q in enumerate(p):
            if phases[k]:continue
            if q in SPAWN and loads[k]<CAPS[k+1]:
                j=SPAWN.index(q)
                if owners[j]==255:owners[j]=k+1;loads[k]+=1
            if q==CASH and loads[k]:
                for j,v in enumerate(owners):
                    if v==k+1:owners[j]=255
                loads[k]=0;targets[k]=255
        out.append(tuple(dests[k] if phases[k]>=4 else p[k] for k in range(4)))
    return out
class StrategicDriver(Driver):
    def __init__(self,style,seed):super().__init__(style,seed);self.recent=deque(maxlen=10);self.last=None;self.mode=None;self.goal=None;self.lastlife=3
    def decide(self,r,frame):
        if frame<30:return NEUTRAL
        if r[30]:self.recent.clear();self.goal=None;return FIRE if r[30]==2 or not r[31] else NEUTRAL
        if self.style=='showcase' and 15500<=frame<17000:
            p=r[0x6b] if r[0x6c] else r[0];target=min(r[1:5],key=lambda q:DIST[q][p]);return min(neighbors(p),key=lambda q:DIST[target][q[0]])[1] if p!=target else NEUTRAL
        if r[0x6c]:return NEUTRAL
        p=r[0];load=r[13];grace=r[19];rivals=r[1:5]
        if p!=self.last:self.recent.append(p);self.last=p
        if r[18]!=self.lastlife:self.recent.clear();self.goal=None;self.lastlife=r[18]
        f=predict(r,48); free=[SPAWN[j] for j in range(8) if r[5+j]==255]
        # Beam search on a time-expanded graph, including wait. Compare exact forecast occupancy
        # over each 8-frame edge and penalize future intersections, not just next cell.
        goals=[CASH] if load else free
        if self.style=='fullcart':goals=[CASH] if load>=4 or not free and load else free
        if self.style=='cash_hunt':
            if r[29]:goals=[r[28]]
            else:goals=[q for q in WALK if q!=CASH and min(DIST[e][q] for e in rivals)>=3 and q not in free] or [p]
        if self.style=='showcase' and 10500<=frame<12000 and r[29]:goals=[r[28]]
        if not goals:goals=[q for q in WALK if q!=p and min(DIST[e][q] for e in rivals)>=3] or list(WALK)
        def heuristic(q):return min(DIST[g][q]+(DIST[CASH][g]*0.55 if not load and g in free else 0) for g in goals)
        beam=[(0.,p,NEUTRAL,False)]
        for depth in range(6):
            nodes={}
            for cost,q,first,done in beam:
                for v,a in [(q,NEUTRAL)]+neighbors(q):
                    c=cost+1+(0.35 if a==NEUTRAL else 0)+0.13*self.recent.count(v)
                    for j in range(8):
                        t=depth*8+j;loc=q if j<3 else v
                        if BALANCE!='RC1' and abs(q%8-v%8)==1 and {q%8,v%8}=={3,4} and j in (2,3,4):loc=None
                        if loc is not None and t>=grace:
                            d=min(DIST[e][loc] for e in f[t]);c+=60 if d==0 else 0.6 if d==1 else 0
                        if r[29]>t and loc==r[28] and r[28] not in goals:c+=0.8
                    reached=done or v in goals
                    if not done and reached:c-=8+0.3*(6-depth)
                    if not reached:c+=0.12*heuristic(v)
                    k=(v,reached);ff=a if depth==0 else first
                    if k not in nodes or c<nodes[k][0]:nodes[k]=(c,v,ff,reached)
            beam=sorted(nodes.values(),key=lambda z:z[0]+(0 if z[3] else heuristic(z[1])*1.2))[:15]
        return min(beam,key=lambda z:z[0]+(0 if z[3] else heuristic(z[1])*1.2))[2]
if __name__=='__main__':
 base.Driver=StrategicDriver
 p=argparse.ArgumentParser();p.add_argument('--core',required=True);p.add_argument('--rom',required=True);p.add_argument('--frames',type=int,default=20000);p.add_argument('--seed',type=int,default=47);p.add_argument('--video');p.add_argument('--images');p.add_argument('--replay');p.add_argument('--profile',default='strategic');p.add_argument('--active-target',type=int,default=0);a=p.parse_args();base.run(a)
