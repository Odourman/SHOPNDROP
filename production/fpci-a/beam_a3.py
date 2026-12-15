from run_native import *
N='A3_classic_C15'; jobs=[(0,l) for l in ['Update','TimerOK']]+[(2,l) for l in ['VTimerOK','LineA','LineB']]
def measure(j):
 bank,label=j;pc=syms(N,bank)[label];cmd=['STEP FRAME','STEP FRAME',f'BREAK PC 0x{pc:04x} & BANK {bank}','RUN','TV','CPU','RIOT TIMER','TIA','QUIT'];r=subprocess.run([str(G),'headless',str(D/N/'fixture_F6.bin')],input='\n'.join(cmd)+'\n',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=10);(D/N/f'beam_{label}.log').write_text(r.stdout);(D/N/f'beam_{label}.script').write_text('\n'.join(cmd)+'\n');return dict(bank=bank,label=label,pc=hex(pc),rc=r.returncode,output=r.stdout)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as p:result=list(p.map(measure,jobs))
(D/'beam_a3.json').write_text(json.dumps(result,indent=2));print(result)
