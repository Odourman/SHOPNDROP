#!/usr/bin/env python3
"""Conservative control-flow traversal of actual assembled RC4 bytes, using DASM listing instruction boundaries.
All conditional branch outcomes traversed; no assumption that abstract branches are feasible.
F6 switch on absolute store $fff6..$fff9, next opcode fetched from new bank. Reset vectors from every bank.
"""
import pathlib,re,collections,json,csv,hashlib
D=pathlib.Path(__file__).parent;R=D/'out/RC6';ROM=(R/'fixture_F6.bin').read_bytes();assert len(ROM)==16384
B=[ROM[i:i+4096] for i in range(0,len(ROM),4096)]
# Official opcodes used by this program, mnemonic, mode, size, cycle base; branch penalties separate.
# Parse listing to establish instruction boundaries, check opcode identity using independent official opcode map.
OP={}
def add(m,entries):
 for token in entries.split():
  x,mode,size,cy=token.split(':');OP[int(x,16)]=(m,mode,int(size),int(cy))
for m,base in [('ORA',0),('AND',0x20),('EOR',0x40),('ADC',0x60),('STA',0x80),('LDA',0xa0),('CMP',0xc0),('SBC',0xe0)]:
 for off,mode,size,cy in [(1,'ix',2,6),(5,'zp',2,3),(9,'imm',2,2),(13,'abs',3,4),(17,'iy',2,5),(21,'zpx',2,4),(25,'aby',3,4),(29,'abx',3,4)]:
  if m=='STA' and mode=='imm':continue
  if m=='STA' and mode in ['abx','aby','iy']:cy+=1
  OP[base+off]=(m,mode,size,cy)
for m,b in [('ASL',0),('ROL',0x20),('LSR',0x40),('ROR',0x60),('DEC',0xc0),('INC',0xe0)]:
 for off,mode,size,cy in [(6,'zp',2,5),(10,'acc',1,2),(14,'abs',3,6),(22,'zpx',2,6),(30,'abx',3,7)]:
  if m in ['DEC','INC'] and mode=='acc':continue
  OP[b+off]=(m,mode,size,cy)
for m,e in [('BIT','24:zp:2:3 2c:abs:3:4'),('STX','86:zp:2:3 96:zpy:2:4 8e:abs:3:4'),('STY','84:zp:2:3 94:zpx:2:4 8c:abs:3:4'),('LDX','a2:imm:2:2 a6:zp:2:3 b6:zpy:2:4 ae:abs:3:4 be:aby:3:4'),('LDY','a0:imm:2:2 a4:zp:2:3 b4:zpx:2:4 ac:abs:3:4 bc:abx:3:4'),('CPX','e0:imm:2:2 e4:zp:2:3 ec:abs:3:4'),('CPY','c0:imm:2:2 c4:zp:2:3 cc:abs:3:4'),('JMP','4c:abs:3:3 6c:ind:3:5'),('JSR','20:abs:3:6'),('RTS','60:imp:1:6'),('BRK','00:imp:1:7'),('RTI','40:imp:1:6'),('PHA','48:imp:1:3'),('PHP','08:imp:1:3'),('PLA','68:imp:1:4'),('PLP','28:imp:1:4')]:add(m,e)
for m,op in [('BPL',0x10),('BMI',0x30),('BVC',0x50),('BVS',0x70),('BCC',0x90),('BCS',0xb0),('BNE',0xd0),('BEQ',0xf0)]:OP[op]=(m,'rel',2,2)
for m,op in [('CLC',0x18),('SEC',0x38),('CLI',0x58),('SEI',0x78),('CLV',0xb8),('CLD',0xd8),('SED',0xf8),('TAX',0xaa),('TAY',0xa8),('TXA',0x8a),('TYA',0x98),('TXS',0x9a),('TSX',0xba),('INX',0xe8),('INY',0xc8),('DEX',0xca),('DEY',0x88),('NOP',0xea)]:OP[op]=(m,'imp',1,2)
listing={};symbols=[];issues=[];classified=[]
for b in range(4):
 sy={m.group(1):int(m.group(2),16) for m in re.finditer(r'^(\w+)\s+([0-9a-f]{4})\s',(R/f'bank{b}.sym').read_text(),re.M)};symbols.append(sy)
 for l in (R/f'bank{b}.lst').read_text().splitlines():
  # actual opcode rows, listing has tabs and possible label before mnemonic
  m=re.match(r'^\s*(\d+)\s+([0-9a-f]{4})\s+((?:[0-9a-f]{2} ){0,3}[0-9a-f]{2})\s+(.+)$',l)
  if not m:continue
  line,addr,h,src=m.groups();p=int(addr,16);bs=bytes.fromhex(h);mn=src.strip().split()[0].upper()
  if mn not in set(x[0] for x in OP.values()):continue
  if p<0xf000:continue
  op=OP.get(bs[0]);assert op and op[0]==mn and op[2]==len(bs),(b,p,l,op)
  assert B[b][p-0xf000:p-0xf000+len(bs)]==bs,(b,p,l)
  listing[b,p]=(bs,op,src.strip(),int(line));classified.extend((b,p+i) for i in range(len(bs)))
assert len(classified)==len(set(classified))
# Execute over-approximate call-aware CFG; one state per bank, PC, return stack. Stack entries include return bank.
roots=[]
for b in range(4):
 for vector in [0xfffc,0xfffe]:
  v=int.from_bytes(B[b][vector-0xf000:vector-0xf000+2],'little');roots.append((b,v,()))
seen=set();todo=roots[:];edges=[];gates=[];branch_cross=[];deepest=0;deep_examples=[];stackless_exceptions=[];seen_instructions=set()
while todo:
 b,p,stack=todo.pop();key=(b,p,stack)
 if key in seen:continue
 seen.add(key)
 if len(stack)>deepest:deepest=len(stack);deep_examples=[key]
 elif len(stack)==deepest and len(deep_examples)<15:deep_examples.append(key)
 assert len(stack)<=6,(b,p,stack)
 assert (b,p) in listing,(b,hex(p),stack)
 bs,(mn,mode,n,cy),src,line=listing[b,p];seen_instructions.add((b,p));q=p+n;dest=int.from_bytes(bs[1:],'little');succ=[]
 if mode=='rel':
  delta=bs[1] if bs[1]<128 else bs[1]-256;t=q+delta
  succ=[(b,q,stack),(b,t,stack)]
  if (q&0xff00)!=(t&0xff00):branch_cross.append((b,p,t))
 elif mn=='JSR':succ=[(b,dest,stack+((b,q),))]
 elif mn=='RTS':
  assert stack,(b,p);rb,rp=stack[-1];assert b==rb;succ=[(rb,rp,stack[:-1])]
 elif mn=='JMP':assert mode=='abs';succ=[(b,dest,stack)]
 elif mn=='STA' and mode=='abs' and 0xfff6<=dest<=0xfff9:
  nb=dest-0xfff6;assert not stack,(b,p,stack);gates.append((b,p,nb,q));succ=[(nb,q,stack)]
 elif mn in ['BRK','RTI','PHA','PHP','PLA','PLP','CLI','TSX']:raise AssertionError((b,p,mn))
 else:
  if mn=='TXS':assert (b,p)==(0,0xf004) and not stack;stackless_exceptions.append((b,p))
  # Direct absolute cartridge access must never touch a hotspot except gates. Indexed reads separately audited.
  if mode=='abs' and mn not in ['JMP','JSR'] and 0xfff6<=dest<=0xfff9:raise AssertionError((b,p,src))
  succ=[(b,q,stack)]
 for k in succ:edges.append((key,k));todo.append(k)
# Source/listing RAM use table; static per-symbol occurrence list and phase, preserving every address.
ram=[];sy=symbols[0]
for m in re.finditer(r'^(\w+) ds (\d+)$',(R/'bank0.asm').read_text(),re.M):
 name,n=m.group(1),int(m.group(2));start=sy[name];ram.append((name,start,n))
refs=collections.defaultdict(list);indexed=[];pagemaybe=[];memory_writes=[];base_ref=[]
for (b,p),(bs,(mn,mode,n,cy),src,line) in sorted(listing.items()):
 operand=src.split(None,1)[1] if len(src.split(None,1))>1 else ''
 if mode in ['zp','zpx','zpy','ix','iy','abs','abx','aby']:
  a=int.from_bytes(bs[1:],'little');rw='W' if mn in ('STA','STX','STY') else 'RW' if mn in ('INC','DEC','ASL','LSR','ROL','ROR') else 'R'
  if mode in ('ix','iy'):rw='PTR_R'
  for name,start,l in ram:
   # base indexed + literal offset can be one below array for known y=1..3
   if re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',operand):refs[name].append(dict(bank=b,pc=f'{p:04x}',op=mn,mode=mode,operand=operand,access=rw,reachable=(b,p) in seen_instructions))
  if mode in ['abx','aby','ix','iy']:
   indexed.append(dict(bank=b,pc=f'{p:04x}',op=mn,mode=mode,base=f'{a:04x}',operand=operand,possible_page_cross=(mode in ('abx','aby','iy') and (a&255)!=0)))
  if rw in ('W','RW') and (b,p) in seen_instructions:memory_writes.append(dict(bank=b,pc=f'{p:04x}',mode=mode,base=f'{a:04x}',operand=operand))
# Save all machine-code evidence.
E=D/'static_rc6';E.mkdir(exist_ok=True)
with (E/'instruction_coverage.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['bank','pc','hex','mnemonic','mode','cycles_base','reachable','source_line','source']);
 for (b,p),(bs,(mn,mode,n,cy),src,line) in sorted(listing.items()):w.writerow([b,f'{p:04x}',bs.hex(),mn,mode,cy,int((b,p) in seen_instructions),line,src])
with (E/'cfg_edges.jsonl').open('w') as f:
 for s,t in edges:f.write(json.dumps([s,t])+'\n')
(E/'ram_refs.json').write_text(json.dumps({name:dict(start=f'{start:02x}',size=n,refs=refs[name]) for name,start,n in ram},indent=2));(E/'indexed_memory.json').write_text(json.dumps(indexed,indent=2));(E/'memory_writes.json').write_text(json.dumps(memory_writes,indent=2))
summary=dict(rom_sha256=hashlib.sha256(ROM).hexdigest(),listing_instructions=len(listing),instruction_bytes=len(classified),reachable_instructions=len(seen_instructions),cfg_states=len(seen),cfg_edges=len(edges),max_nested_jsr=deepest,stack_bytes=deepest*2,min_sp=255-deepest*2,deepest_examples=deep_examples,bank_transitions=sorted(set(gates)),branch_page_crossings=sorted(set(branch_cross)),unused_named_ram=[name for name,_,_ in ram if not refs[name]],indexed_accesses=len(indexed),root_vectors=roots,limitations='Abstract branches overapproximated; indexed effective-address/liveness and timer paths need separate range proof. SEI at reset, no CLI/BRK/RTI/explicit push, 6507 no IRQ/NMI external pins.')
(E/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
