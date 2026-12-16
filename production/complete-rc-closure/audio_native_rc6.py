import pathlib,re,subprocess,json,collections,concurrent.futures,hashlib
D=pathlib.Path(__file__).parent;R=D/'out/RC6';K=pathlib.Path((D/'kitpath').read_text().strip());G=K/'bin/gopher2600';S={m.group(1):int(m.group(2),16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]{4})\s',(R/'bank0.sym').read_text(),re.M)};rom=(R/'fixture_F6.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()=='8a0f3a9399936e88bfe4a5e459fee01e5269384537c2bfffc5aea5bed8f90074'
T=lambda k:rom[S[k]-0xf000:S[k]-0xf000+9]
priority,ctrl,freq,length=[T(k) for k in ['CuePriority','CueCtrl','CueFreq','CueLen']]
B=D/'audio_native_rc6';B.mkdir(exist_ok=True)
def poke(k,n):return f'POKE 0x{S[k]:04x} 0x{n:02x}'
audio_re=re.compile(r'ch0: ([01]+) @ ([01]+) \^ ([01]+)  ch1: ([01]+) @ ([01]+) \^ ([01]+)')
def run(case):
 old,new,lives=case;sc=['STEP FRAME','STEP FRAME',f'BREAK PC 0x{S["AudioTick"]:04x} & BANK 0',f'BREAK PC 0x{S["BuildHUD"]:04x} & BANK 0','RUN',poke('newEvent',old),'RUN','AUDIO','RAM','TV','CPU','RIOT TIMER','RUN',poke('newEvent',new),poke('lives',lives),'RUN','AUDIO','RAM','TV','CPU','RIOT TIMER','QUIT'];name=f'{old}_{new}_{lives}';(B/f'{name}.script').write_text('\n'.join(sc)+'\n');p=subprocess.run([str(G),'headless',str(R/'fixture_F6.bin')],input='\n'.join(sc)+'\n',stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=25);(B/f'{name}.log').write_text(p.stdout);a=[tuple(int(v,2) for v in m.groups()) for m in audio_re.finditer(p.stdout)];blocks=[];buf=[]
 for m in re.finditer(r'^([0-9a-f]{8})  (.*?)  \|',p.stdout,re.M):
  off=int(m.group(1),16)
  if off==0:buf=[]
  if off!=len(buf):continue
  buf.extend(bytes.fromhex(m.group(2)))
  if len(buf)==128:blocks.append(bytes(buf));buf=[]
 oldtimer=max(0,length[old]-1);n=4 if new==3 and lives==0 else new;selected=n if n and (not oldtimer or priority[n]>=priority[old]) else old;timer=(length[selected] if selected==n and n and (not oldtimer or priority[n]>=priority[old]) else oldtimer);expected=(ctrl[selected],freq[selected],5 if timer else 0,0,0,0);r=blocks[-1] if blocks else bytes(128);last=r[S['lastEvent']-128];st=r[S['soundTime']-128];expectedlast=selected;ok=p.returncode==0 and len(a)==2 and len(blocks)==2 and a[-1]==expected and st==max(timer-1,0) and last==expectedlast and not any(l.startswith('* ') for l in p.stdout.splitlines());return dict(old=old,new=new,lives=lives,observed=a,expected=expected,remaining=st,expected_remaining=max(timer-1,0),last=last,expected_last=expectedlast,pass_=ok)
cases=[(old,new,3) for old in range(9) for new in range(9)]+[(0,3,0),(2,3,0),(7,3,0)]
with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:a=list(pool.map(run,cases))
summary=dict(count=len(a),passed=sum(x['pass_'] for x in a),failed=[x for x in a if not x['pass_']],limitation='Debugger fixture injects event/lives at exact AudioTick PC, native audio register writes; does not imply real recording sync. All transitions use original ROM code.')
(B/'results.json').write_text(json.dumps(dict(summary=summary,cases=a),indent=2));print(summary)
