from campaign import *
import concurrent.futures
jobs=[(0,'Update'),(0,'TimerOK'),(2,'VTimerOK'),(2,'LineA'),(2,'LineB')]
def measure(j):
 b,l=j;s={m.group(1):int(m.group(2),16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]{4})\s',(R/f'bank{b}.sym').read_text(),re.M)};cmd=['STEP FRAME','STEP FRAME',poke('mode',0),f'BREAK PC 0x{s[l]:04x} & BANK {b}','RUN','TV','CPU','RIOT TIMER','TIA','QUIT'];p=subprocess.run([str(G),'headless',str(R/'fixture_F6.bin')],input='\n'.join(cmd)+'\n',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=12);(R/f'beam_{l}.log').write_text(p.stdout);(R/f'beam_{l}.script').write_text('\n'.join(cmd)+'\n');return dict(bank=b,label=l,output=p.stdout,rc=p.returncode)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:a=list(pool.map(measure,jobs))
(R/'beam.json').write_text(json.dumps(a,indent=2));print(a)
