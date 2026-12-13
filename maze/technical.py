#!/usr/bin/env python3
"""Exact ROM debugger deadline and stack/bank qualification. Fixtures, not exhaustive hardware proof."""
import os,re,subprocess,json,hashlib,concurrent.futures
from pathlib import Path
G=os.environ.get('GOPHER2600','gopher2600');ROM='maze.bin';sym={m.group(1):int(m.group(2),16) for l in Path('maze.sym').read_text().splitlines() if (m:=re.match(r'^(\w+)\s+([0-9a-f]{4})\b',l))}
F='0xf000 & BANK 2';VB=f'0x{sym["WaitVB"]:04x} & BANK 2';OS=f'0x{sym["WaitOS"]:04x} & BANK 2';E=f'0x{sym["VisibleEnd"]:04x} & BANK 2'
D=Path('technical');D.mkdir(exist_ok=True)
def poke(addr,*v):return f'POKE 0x{addr:02x} '+' '.join(str(x) for x in v)
def state(pos,owners=None,cargo=None,**kw):
 return [poke(0x80,*pos),poke(0x85,*(owners or [255]*8)),poke(0x8d,*(cargo or [0]*5)),poke(0x92,3,0,1),poke(0x9c,23,0,0,0),poke(0xeb,pos[0],0,255,pos[0]),poke(0xae,*pos[1:]),poke(0xb2,0,0,0,0),*[poke(int(k[1:],16),*v) for k,v in kw.items()]]
scenarios={
 'title':[],
 'crowded_money':state([22,16,17,19,20],a93=[60,0],a9c=[23,100]),
 'rightmost_horizontal':state([47,16,17,19,20],a93=[60,1],aeb=[46,7,255,46],a9c=[23,100]),
 'vertical_substep':state([57,0,7,16,23],a93=[60,1],aeb=[49,5,255,49]),
 'full_checkout_four':state([59,16,17,19,20],[0]*4+[255]*4,[4,0,0,0,0],a93=[60,3],a95=[0x99,0x99,1],aef=[0x98]),
 'simultaneous_checkout':state([59,59,18,21,32],[0,0,0,0,1,255,255,255],[4,1,0,0,0],a93=[60,3],a95=[0x50,0,0]),
 'nearest_scan':state([57,16,8,32,39],a94=[3],ad4=[3],ad6=[255]),
 'competitor_scan':state([57,16,8,32,39],a94=[3],ad4=[0],ad7=[255]),
 'fatal_mid_edge':state([57,58,16,20,23],[0,0,255,255,255,255,255,255],[2,0,0,0,0],a92=[1,0,1],aeb=[58,3,255,57]),
 'money_carry':state([1,2,6,16,23],a95=[0x99,0x99,0],aef=[0x99],a9c=[1,100]),
 'gameover_blast':state([57,0,7,16,23],a92=[0,60,1],a9e=[1,30],aeb=[58,4,255,58]),
 'gameover_record':state([57,0,7,16,23],a92=[0,60,128],a9e=[1,0],a98=[0x99,0x99,1,1],af0=[0x99]),
 'reset':state([57,0,7,16,23])+['PANEL HOLD RESET'],
 'all_moving':state([18,16,20,22,23],a93=[60,1],aae=[17,19,30,15],ab2=[3,3,11,19],a9c=[23,100]),
 'reverse_mid_edge':state([57,0,7,32,39],a93=[60,1],aeb=[58,3,255,57],af6=[3])+['STICK LEFT LEFT'],
 'moving_highest_x':state([47,16,17,19,30],a93=[60,1],aae=[16,17,19,31],ab2=[0,0,0,7]),
 'fast_rival_pay':state([57,59,16,20,23],[1]+[255]*7,[0,1,0,0,0],a94=[1],ade=[12]),
}
def run(name,commands):
 seq=[f'BREAK PC {F}','RUN','RUN','RUN','RUN',f'BREAK DROP PC {F}',*commands,'BREAK SP 0xf8',f'BREAK PC {VB}','RUN','CPU','TV','RIOT TIMER',f'BREAK DROP PC {VB}',f'BREAK PC {E}','RUN','CPU','TV',f'BREAK DROP PC {E}',f'BREAK PC {OS}','RUN','CPU','TV','RIOT TIMER',f'BREAK DROP PC {OS}',f'BREAK PC {F}','RUN','CPU','TV FRAME',f'BREAK DROP PC {F}','STEP FRAME','TV FRAME','STEP FRAME','TV FRAME','QUIT']
 f=D/(name+'.script');f.write_text('\n'.join(seq)+'\n');p=subprocess.run([G,'headless',ROM],input=f'SCRIPT {f}\n',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=25);o=p.stdout;(D/(name+'.log')).write_text(o)
 timers=re.findall(r'INTIM=0x([0-9a-f]+) remn=0x([0-9a-f]+).*?TIMINT=(\w+)',o)
 assert len(timers)==2,(name,o)
 vals=[dict(intim=int(i,16),remaining=int(j,16),underflow=k=='true',conservative_cycles=max(0,(int(i,16)-1)*64+int(j,16))) for i,j,k in timers]
 assert all(v['intim']>0 and not v['underflow'] for v in vals),(name,vals,o)
 assert 'break on SP' not in o and 'SP=f8' not in o,(name,o)
 totals=[int(v) for v in re.findall(r'total: (\d+)',o)]
 assert len(totals)==3 and totals[-2:]==[262,262],(name,totals,o)
 return dict(name=name,vblank=vals[0],overscan=vals[1],frame_lines=262,actual_following_frame_totals=totals[-2:],stack_floor_guard='PASS')
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:res=list(ex.map(lambda t:run(*t),scenarios.items()))
b=Path(ROM).read_bytes();assert len(b)==16384
for off,n in [(0xfb0,6),(0xfc0,6),(0xfc6,6),(0xfcc,6),(0xfd2,4),(0xfd6,6),(0xfdc,6),(0xfe2,6),(0xfe8,6),(0xffc,4)]:assert len({b[i*4096+off:i*4096+off+n] for i in range(4)})==1
assert b[-4:]==bytes([0xb0,0xff,0xb0,0xff]);assert sym['RamEnd']==0xf8
out=dict(rom_sha256=hashlib.sha256(b).hexdigest(),fixtures=res,bank_gate_bytes='PASS',ram_end=hex(sym['RamEnd']),stack_reserved=8,classification='directed debugger fixtures, stack floor guard and actual RIOT timer samples; not exhaustive cycle trace')
(D/'results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
