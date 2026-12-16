import csv,re,json,pathlib,hashlib,collections
D=pathlib.Path(__file__).parent;R=D/'RC4';s=(R/'bank0.asm').read_text();p=128;rows=[]
persistent={'px','py','route','phase','dir','cargo','owner','scoreLo','scoreHi','bestLo','bestHi','bestValid','lives','ready','fireHeld','mode','lastEvent','frame','minTimer','timerFault','stock','grace','latched','soundTime','turnReq','turnTime','moving'}
for m in re.finditer(r'^(\w+) ds (\d+)$',s,re.M):
 k,n=m.group(1),int(m.group(2));use='frame-local scratch/renderer' if k not in persistent else 'persistent across frames';
 if k in ['pPtr']:use='overscan old-axis membership (2 bytes), then renderer pointer (recomputed before visible kernel)'
 if k in ['upper','lower']:use='input/renderer phase-local scratch (no persistence assumed)'
 if k in ['runFlag','demo','fireInject','profile','endNode','switchY','renderMode','next0','next1']:use='legacy allocation or scratch; conservatively allocated, no reclaimed bytes claimed'
 for i in range(n):rows.append([f'${p+i:02X}',k,i,use]);
 p+=n
for i in range(p,244):rows.append([f'${i:02X}','unallocated',0,'no use claimed'])
for i in range(244,256):rows.append([f'${i:02X}','stack reserve',0,'stack only; no application allocation'])
assert len(rows)==128 and p==241
with open(R/'ram_ledger.csv','w') as f:w=csv.writer(f);w.writerow(['address','symbol','offset','conservative_lifetime']);w.writerows(rows)
# all JSR targets are local, direct calls. Source inspection: max three nested calls, no PHA/PHP; SEI at reset, no extra interrupt path.
for b in range(4):
 a=(R/f'bank{b}.asm').read_text();assert not re.search(r'^\s*(PHA|PHP)\b',a,re.I|re.M);print(b,collections.Counter(re.findall(r'^\s*jsr\s+(\w+)',a,re.I|re.M)))
