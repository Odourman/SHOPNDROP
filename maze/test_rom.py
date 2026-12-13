#!/usr/bin/env python3
"""Gopher2600 developer tests; fixtures are explicit, not controller-only."""
import os,re,subprocess,sys,json
from pathlib import Path
G=os.environ.get('GOPHER2600','gopher2600')
ROM='maze.bin'
FRAME='0xf000 & BANK 2'
# Execute to game-frame entry, modify RAM only when requested, then run one frame.
def probe(commands,n=1):
    seq=[f'BREAK PC {FRAME}','RUN',*commands,*(['RUN']*n),'RAM','TV FRAME','QUIT']
    Path('directed.script').write_text('\n'.join(seq)+'\n');out=subprocess.check_output([G,'headless',ROM],input=b'SCRIPT directed.script\n',stderr=subprocess.STDOUT,timeout=30).decode()
    if '* unrecognised' in out or '* ports:' in out: raise AssertionError(out)
    ram=[]
    for line in out.splitlines():
        if re.match(r'^000000[0-7]0 ',line):
            ram.extend(int(x,16) for x in line.split('|')[0].split()[1:])
    assert len(ram)==128,out
    return ram,out

def poke(addr,*values):return f'POKE 0x{addr:02x} '+' '.join(str(v) for v in values)
def base(pos,owners=None,cargo=None,**kwargs):
    return [poke(0x80,*pos),poke(0x85,*(owners or [255]*8)),poke(0x8d,*(cargo or [0]*5)),poke(0x94,1),poke(0x9e,0),poke(0xec,0),poke(0xae,*pos[1:]),poke(0xb2,0,0,0,0),*([poke(int(k[1:],16),*v) for k,v in kwargs.items()])]
def value(r):return (-1 if r[0x17] else 1)*(int(f'{r[0x6f]:02x}{r[0x16]:02x}{r[0x15]:02x}'))
def invariant(r):
    assert all(v in [0,1,2,3,4,255] for v in r[5:13]);assert [r[5:13].count(i) for i in range(5)]==r[13:18]
results=[]
def check(name,cmd,expect,n=1):
    r,out=probe(cmd,n);invariant(r);assert expect(r),f'{name}: {r[:40]}\n{out}'
    results.append({'test':name,'result':'PASS','score':value(r),'lives':r[18],'positions':r[:5],'cargo':r[13:18]})
    Path('fixture-'+name+'.log').write_text(out)
# Avoid spawn at unrelated actors unless test deliberately requests it.
check('partial_checkout',base([59,1,6,16,23],[0]+[255]*7,[1,0,0,0,0]),lambda r:value(r)==-40 and r[13]==0 and r[5]==255)
check('full_checkout',base([59,1,6,16,23],[0]*4+[255]*4,[4,0,0,0,0]),lambda r:value(r)==-370 and r[13]==0 and r[5:9]==[255]*4)
check('rival_checkout',base([57,59,6,16,23],[1]+[255]*7,[0,1,0,0,0]),lambda r:value(r)==0 and r[14]==0 and r[5]==255)
# Player first wins shared stock; grace prevents contact penalty in this isolated test.
check('shared_stock',base([0,0,6,16,23],a93=[10]),lambda r:r[5]==0 and r[13]==1 and r[14]==0)
check('empty_hit',base([1,1,6,16,23],a95=[0x50,1,1]),lambda r:r[18]==2 and r[19]==60 and value(r)==-150 and r[0]==1)
check('loaded_hit',base([1,1,6,16,23],[0,0,255,255,255,255,255,255],[2,0,0,0,0],a95=[0x50,1,1]),lambda r:r[18]==2 and r[13]==0 and r[5:7]==[255,255] and value(r)==-150)
check('grace',base([1,1,6,16,23],a93=[10]),lambda r:r[18]==3 and r[19]==9)
check('last_life',base([1,1,6,16,23],a92=[1],a95=[0x50,1,1]),lambda r:r[18]==0 and r[30]==1 and r[31]==30 and r[24:27]==[0x50,1,1])
check('money_negative_to_positive',base([1,2,6,16,23],a95=[0x40,0,1],a9c=[1,100]),lambda r:value(r)==60 and r[29]==0)
check('money_negative_stays_negative',base([1,2,6,16,23],a95=[0,5,1],a9c=[1,100]),lambda r:value(r)==-400 and r[29]==0)
check('purchase_positive_to_negative',base([59,1,6,16,23],[0]+[255]*7,[1,0,0,0,0],a95=[0x20,0,0]),lambda r:value(r)==-20)
check('positive_saturation',base([1,2,6,16,23],a95=[0x90,0x99,0],a9c=[1,100],aef=[0x99]),lambda r:value(r)==999999)
check('negative_saturation',base([59,1,6,16,23],[0]+[255]*7,[1,0,0,0,0],a95=[0x90,0x99,1],aef=[0x99]),lambda r:value(r)==-999999)
check('exact_zero',base([1,2,6,16,23],a95=[0,1,1],a9c=[1,100]),lambda r:value(r)==0 and r[23]==0)
check('record_keep_negative',base([1,1,6,16,23],a92=[1],a95=[0x50,1,1],a98=[0,2,1,1]),lambda r:r[24:27]==[0,2,1])
check('record_replace_negative',base([1,1,6,16,23],a92=[1],a95=[0x50,2,1],a98=[0,2,1,1]),lambda r:r[24:27]==[0x50,2,1])
check('record_negative_beats_positive',base([1,1,6,16,23],a92=[1],a95=[0x50,0,1],a98=[0,1,0,1]),lambda r:r[24:27]==[0x50,0,1])
check('record_positive_lower_better',base([1,1,6,16,23],a92=[1],a95=[0x50,0,0],a98=[0,1,0,1]),lambda r:r[24:27]==[0x50,0,0])
check('rival_blocked_alternative',base([57,16,8,32,39],ad4=[3],ad6=[0])+[poke(0x94,3)],lambda r:r[1]==16 and r[0x2e] not in (16,8,32,39) and (r[0x32]&7)==1)
check('crowded_same_y_money_stock',base([22,16,17,19,20],a93=[10],a9c=[23,100])+[poke(0x94,0)],lambda r:r[:5]==[22,16,17,19,20] and r[7]==255 and r[8]==255 and r[29]>0,3)
# Check the actual normal frame total in the crowded fixture log.
assert 'total: 262' in Path('fixture-crowded_same_y_money_stock.log').read_text()
check('move_during_grace',base([57,16,17,19,20],a93=[60])+[poke(0x94,7),'STICK LEFT RIGHT'],lambda r:r[0]==57 and r[0x6b]==58 and r[0x6c]==1 and r[18]==3 and r[19]==59)
check('six_digit_carry',base([1,2,6,16,23],a95=[0x90,0x99,0],a9c=[1,100]),lambda r:value(r)==10090)
check('six_digit_borrow',base([59,1,6,16,23],[0]+[255]*7,[1,0,0,0,0],a95=[0,0,0],aef=[1]),lambda r:value(r)==9960)
check('six_digit_record',base([1,1,6,16,23],a92=[1],a95=[0,0,1],aef=[2],a98=[0x99,0x99,1,1],af0=[1]),lambda r:r[0x70]==2 and r[26]==1)
check('mid_edge_hit',base([57,58,16,20,23],aeb=[58,3]),lambda r:r[0]==57 and r[0x6c]==4 and r[0x6e]==58 and r[18]==2)
check('mid_edge_fatal',base([57,58,16,20,23],a92=[1],aeb=[58,3]),lambda r:r[0]==57 and r[0x6c]==4 and r[18]==0 and r[30]==1,3)
check('blocked_left_no_fallthrough',base([57,16,17,19,20],a93=[60])+['STICK LEFT LEFT'],lambda r:r[0]==57 and r[0x6c]==0)
check('eight_step_arrival',base([57,16,17,19,20],a93=[60])+['STICK LEFT RIGHT'],lambda r:r[0]==58 and r[0x6c]==0,8)
# Controller direction is qualified independently of RAM fixtures.
r,out=probe(['PANEL HOLD RESET'],1);invariant(r);assert r[30]==0,r[:32]
r,out=probe(['POKE 0x9e 0','STICK LEFT RIGHT'],8);invariant(r);assert r[0]==58,r[:5];results.append({'test':'controller_right','result':'PASS','positions':r[:5]});Path('controller-right.log').write_text(out)
print(json.dumps(results,indent=2));Path('fixture-results.json').write_text(json.dumps(results,indent=2)+'\n')
