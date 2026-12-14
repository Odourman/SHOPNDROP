from pathlib import Path
import hashlib,json,re,subprocess
R=Path(__file__).parent; B=R/'R13E6_record'; base='38e816e9ea3fff411827e9b0f9b5d6518749daa518f68e044391d1d0b442a62a';assert hashlib.sha256((B/'prototype.bin').read_bytes()).hexdigest()==base
prices={'R14A_control':[1,2,3,4],'R14B_distance':[4,2,3,1],'R14C_moderate':[3,2,3,2]}; out=[]
for v,price in prices.items():
 for repeat in (False,True):
  O=R/(v+('_repeat' if repeat else ''));O.mkdir(exist_ok=True)
  for i in range(4):
   s=(B/f'bank{i}.asm').read_text();
   if i==0:s,n=re.subn(r'(?<=\nPrices\n)    \.byte \$01,\$02,\$03,\$04', '    .byte '+','.join('$%02x'%x for x in price),s);assert n==1
   (O/f'bank{i}.asm').write_text(s);p=subprocess.run([str(R.parent/'kit/kit/bin/dasm'),f'bank{i}.asm','-f3',f'-obank{i}.bin',f'-sbank{i}.sym',f'-lbank{i}.lst'],cwd=O,capture_output=True,text=True);(O/f'bank{i}.log').write_text(p.stdout+p.stderr);assert p.returncode==0,(v,i,p.stdout,p.stderr)
  rom=b''.join((O/f'bank{i}.bin').read_bytes() for i in range(4));assert len(rom)==16384 and len({rom[i:i+4096] for i in range(0,16384,4096)})==4
  old=(B/'prototype.bin').read_bytes();diff=[(i,x,y) for i,(x,y) in enumerate(zip(old,rom)) if x!=y];assert all(0x7ab<=i<=0x7ae for i,_,_ in diff);assert rom[0x7ab:0x7af]==bytes(price);h=hashlib.sha256(rom).hexdigest();(O/'prototype.bin').write_bytes(rom);D=json.loads((B/'design.json').read_text());D['prices']=price;D['sha256']=h;(O/'design.json').write_text(json.dumps(D,indent=2));
  if repeat:assert rom==(R/v/'prototype.bin').read_bytes()
  else:out.append(dict(variant=v,prices=price,sha256=h,changed_bytes=diff,app_ram=116,stack_reserve=12,tails=[124,1,388,540]));
assert out[0]['sha256']==base
(R/'R14_ROM_MANIFEST.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
