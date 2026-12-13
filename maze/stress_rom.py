#!/usr/bin/env python3
"""Controller-only scripted Gopher2600 developer stress; no RAM writes."""
import os,re,sys,json,random,subprocess
from pathlib import Path
G=os.environ.get('GOPHER2600','gopher2600'); ROM='maze.bin'; n=int(sys.argv[1]) if len(sys.argv)>1 else 1200
MAP=['...##...','.##...#.','........','.#..##.#','..#..#..','.##..#..','.......#','#......#']
walk={y*8+x for y,r in enumerate(MAP) for x,c in enumerate(r) if c=='.'}
results=[]
for seed in [47,915,123]:
    rng=random.Random(seed);cmd=[];prev=None
    for i in range(n):
        if i%16==0:
            
            if prev:cmd+=['STICK LEFT NO'+prev]
            prev=rng.choice(['UP','DOWN','LEFT','RIGHT']);cmd+=['STICK LEFT '+prev]
        if i and i%300==0:cmd+=['PANEL HOLD RESET']
        if i and i%300==1:cmd+=['PANEL RELEASE RESET']
        cmd+=['STEP FRAME','TV FRAME']
        if i%30==29:cmd+=['RAM']
    cmd+=['QUIT']; file=f'stress-{seed}.script';Path(file).write_text('\n'.join(cmd)+'\n')
    p=subprocess.run([G,'headless',ROM],input=f'SCRIPT {file}\n',text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=max(60,n//10));out=p.stdout;Path(f'stress-{seed}.log').write_text(out)
    frames=[int(x) for x in re.findall(r'total: (\d+)',out)]
    rams=[];ram=[]
    for line in out.splitlines():
        if re.match(r'^000000[0-7]0 ',line):
            if line.startswith('00000000'):ram=[]
            ram.extend(int(x,16) for x in line.split('|')[0].split()[1:])
            if len(ram)==128:rams.append(ram)
    faults=[]
    for j,r in enumerate(rams):
        if not set(r[:5])<=walk or any(v not in [0,1,2,3,4,255] for v in r[5:13]) or [r[5:13].count(k) for k in range(5)]!=r[13:18] or r[18]>3 or len(set(r[1:5]))!=4:faults.append(j)
    hist={str(x):frames[1:].count(x) for x in set(frames[1:])}; d={'seed':seed,'commands':len(cmd),'frame_samples':len(frames),'normal_scanlines':hist,'ram_samples':len(rams),'invariant_faults':faults,'positions_per_actor':[len(set(r[j] for r in rams)) for j in range(5)],'errors':[l for l in out.splitlines() if l.startswith('* ')]};results.append(d);print(json.dumps(d),flush=True)
Path('stress-results.json').write_text(json.dumps(results,indent=2)+'\n')
