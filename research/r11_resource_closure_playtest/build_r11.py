from pathlib import Path
import sys,json,re,subprocess,hashlib,itertools,collections
R=Path(__file__).resolve().parent; B=R/'R10_mesh_color_artC_loadhud_shelfHUD_fixearly_bigitems'; V=sys.argv[1]; O=R/V;O.mkdir(exist_ok=True)
D=json.load(open(B/'design.json')); source=[(B/f'bank{i}.asm').read_text() for i in range(4)]; assert hashlib.sha256((B/'prototype.bin').read_bytes()).hexdigest()=='6ee549a1e09003dd86a4a3a5f7a3549725b2062984fce18806db5f84666ee1e4'
flags=set(V.split('_')); lut='lut' in flags; pack='pack' in flags; policy='policy' in flags; reuse='ram' in flags; goal='goal' in flags; hud='hud' in flags

def tab(n,a):return n+'\n'+''.join('    .byte '+','.join('$%02x'%i for i in a[k:k+16])+'\n' for k in range(0,len(a),16))
def syms(p):return {l.split()[0]:int(l.split()[1],16) for l in p.read_text().splitlines() if len(l.split())>=2 and re.fullmatch('[0-9a-fA-F]{4}',l.split()[1])}
def replace_range(s,a,b,new):return s[:s.index('\n'+a+'\n')]+ '\n'+new.rstrip()+'\n'+s[s.index('\n'+b+'\n')+1:]
logic,render=source[:2];meta={};
if 'wall' in flags:
 for y,w in enumerate(D['walls']):
  if not w[7]:continue
  # solid cap extends outwards, vertical border moves one 4-clock cell outward.
  cap=y in (30,31,166,167);w[6]=1
  if not cap:w[7]=0
  for table in D['pf1']:
   table[y]|=0x20
   if not cap:table[y]&=0xef
 meta['wall_spacing']='outer PF1 wall moved 4 color clocks away from merchandise; caps extended, shared PF color retained'

# HUD preparation: preserve exact 5-byte rows, no loop overhead/stack on score.
if hud:
 one='OneDigit\n'+''.join(f'    lda DigitLeft+{i},x\n    sta hud1+{i}\n' for i in range(5))+'    jmp HUDRight\n'
 logic=replace_range(logic,'OneDigit','TwoDigits',one).replace('    ldy #0\nOneDigit','OneDigit')
 digits='Digits\n    tay\n    lda Times5,y\n    tay\n    lda Times5,x\n    tax\n'+''.join(f'    lda DigitLeft+{i},x\n    ora DigitRight+{i},y\n    sta hud1+{i}\n' for i in range(5))
 logic=replace_range(logic,'Digits','HUDRight',digits)
 right='''HUDRight
    ldx pcargo
    lda LoadBars,x
    sta hudload
    sta hudload+1
    sta hudload+2
    sta hudload+3
    lda #$aa
    sta hudload+4
    ldx lives
    lda LifeNarrow,x
    sta hudlife
    sta hudlife+2
    sta hudlife+3
    lda LifeWide,x
    sta hudlife+1
    sta hudlife+4
    lda mode
    beq PrepareDone
    lda fatalAge
    lsr
    lsr
    lsr
    cmp #4
    bcc FatalPhase
    lda #4
'''
 logic=replace_range(logic,'HUDRight','FatalPhase',right)
 logic=replace_range(logic,'LoadGlyph','ToLogic',tab('LoadBars',[0,0x80,0xa0,0xa8,0xaa])+tab('LifeNarrow',[0,1,9,73])+tab('LifeWide',[0,3,27,219])+'    echo "LOGIC_END ",*\n    org $ff80')
 logic=replace_range(logic,'Bar','Times5','')
# Pack PF data, use untouched visible algorithm; preserve art masks and padding.
if pack:
 tables={f'PF2_{i}':bytes(v[8:]) for i,v in enumerate(D['pf2'])}|{f'PF1_{i}':bytes(v[8:]) for i,v in enumerate(D['pf1'])}
 # Each exact sequence overlaps 22 zeros at boundary (different stock state rows).
 base=0xf180; blob=b''; loc={}
 for n,b in tables.items():
  ov=max(i for i in range(min(len(blob),len(b))+1) if blob[len(blob)-i:]==b[:i]);loc[n]=base+len(blob)-ov-8;blob+=b[ov:]
 pbase=base+len(blob); padding=170; arts=[*D['art0'][:3],D['art1'],D['art0'][3]]; artloc=[pbase+padding+i*(padding+12) for i in range(5)]
 new='    org $%04x\n'%base+tab('PackedPF',blob)+''.join(f'{n} = ${v:04x}\n' for n,v in loc.items())+''.join(f'    ds {padding},0\n'+tab(f'Art{i}',v) for i,v in enumerate(arts))+f'    ds {padding},0\n'
 a=render.index('    org $f200');b=render.index('\nFatalVisible\n');render=render[:a]+new+render[b:]
 a=logic.index('RivalArt =');b=logic.index('\nNodeX\n');logic=logic[:a]+f'RivalArt = ${artloc[3]:04x}\n'+tab('PoseLo',[artloc[i]&255 for i in [0,0,1,2,4,4]])+tab('PoseHi',[artloc[i]>>8 for i in [0,0,1,2,4,4]])+tab('PFLo',[loc[f'PF1_{i}']&255 for i in range(8)])+tab('PFHi',[loc[f'PF1_{i}']>>8 for i in range(8)])+tab('PF2Lo',[loc[f'PF2_{i}']&255 for i in range(2)])+tab('PF2Hi',[loc[f'PF2_{i}']>>8 for i in range(2)])+logic[b:];D['art_addresses']=artloc;D['padding']=padding;meta['packedPF_bytes']=len(blob);meta['originalPF_bytes']=1920;meta['packed_addresses']=loc
# Collision LUT using exact supercover and horizontal reflection normalization.
if lut:
 # Reachable upper Y values are even 10..152; compress switch LUT to 77 entries.
 logic=logic.replace('    ldx r1y\n    lda SwitchTable,x','    lda r1y\n    lsr\n    tax\n    lda SwitchTable,x');logic=replace_range(logic,'SwitchTable','Bits',tab('SwitchTable',D['switch'][:153:2]));meta['switch_bytes']=[256,77]
 def mask(rows,rf):return {(x*2+k,y) for y,v in enumerate(rows) for x in range(8) for k in (0,1) if v&(1<<(x if rf else 7-x))}
 poses=[(D['art0'][0],0),(D['art0'][0],1),(D['art0'][1],0),(D['art0'][2],0),(D['art0'][3],0),(D['art0'][3],1)];vel=sorted({(x-u,y-v) for x,y in [(0,0),(-2,0),(2,0),(0,-2),(0,2)] for u,v in [(0,0),(-2,0),(2,0),(0,-2),(0,2)]});pairs=[(0,0),(0,1),(2,0),(3,0),(4,0),(4,1)];norm=[0,1,1,0,2,2,3,3,4,5,5,4];flip=[0,0,1,1,0,1,0,1,0,0,1,1]
 masks=[];indices=[];rows=[]
 for p,f in pairs:
  ds={(x-u,y-v) for x,y in mask(*poses[p]) for u,v in mask(D['art1'],f)};table=[]
  for vx,vy in vel:
   sx=(vx>0)-(vx<0);sy=(vy>0)-(vy<0);n=max(abs(vx),abs(vy));off={(j*sx,j*sy) for j in range(n+1)}
   if sx and sy:off|={((j+1)*sx,j*sy) for j in range(n)}|{(j*sx,(j+1)*sy) for j in range(n)}
   res={(x+u,y+w) for x,y in ds for u,w in off}
   for y in range(-16,16,2):
    bits=sum(1<<((x+20)//2) for x in range(-20,20,2) if (x,y) in res)
    if bits not in masks:masks.append(bits)
    table.append(masks.index(bits))
  rows.append(table)
 # independently verify every original domain with interval oracle; same new-pose contract.
 count=hits=0
 for p,f in itertools.product(range(6),range(2)):
  ds={(x-u,y-v) for x,y in mask(*poses[p]) for u,v in mask(D['art1'],f)};q=p*2+f;flipx=-1 if flip[q] else 1
  for x,y,(vx,vy) in itertools.product(range(-20,21,2),range(-16,17,2),vel):
   X=x+vx;Y=y+vy;hit=False
   for xx in range(min(x,X),max(x,X)+1):
    for yy in range(min(y,Y),max(y,Y)+1):
     if (xx,yy) not in ds:continue
     low=0.;high=1.
     for z,v,c in [(x,vx,xx),(y,vy,yy)]:
      if not v:
       if abs(z-c)>=1:low=1.;high=0.;break
      else:
       u,w=(c-1-z)/v,(c+1-z)/v;low=max(low,min(u,w));high=min(high,max(u,w))
     if low<high:hit=True
   X*=flipx;nv=vel.index((vx*flipx,vy));actual=(-20<=X<20 and -16<=Y<16 and bool(masks[rows[norm[q]][nv*16+(Y+16)//2]]&(1<<((X+20)//2))))
   assert actual==hit,(p,f,x,y,vx,vy,actual,hit);count+=1;hits+=hit
 meta['swept_cases']=count;meta['swept_hits']=hits;meta['canonical_pairs']=len(pairs);meta['unique_swept_rows']=len(masks);meta['swept_data_bytes']=sum(map(len,rows))+3*len(masks)
 contact=r'''Contact
    ldx #0
ContactLoop
    stx collisionActor
    txa
    asl
    tax
    lda r1x,x
    sec
    sbc px
    sta endX
    clc
    adc #20
    cmp #40
    bcc BroadY
    jmp NextContact
BroadY
    lda r1y,x
    sec
    sbc py
    sta endY
    clc
    adc #16
    cmp #32
    bcc NearContact
    jmp NextContact
NearContact
    lda oldr1x,x
    sec
    sbc oldpx
    sta dx
    lda oldr1y,x
    sec
    sbc oldpy
    sta dy
    ldx collisionActor
    lda r1dir,x
    lsr
    sta temp
    lda pose
    cmp #2
    bcs ContactPose
    ldx pcargo
    beq ContactPose
    clc
    adc #4
ContactPose
    asl
    clc
    adc temp
    tax
    lda CanonPair,x
    tay
    lda SweepLo,y
    sta collisionPtr
    lda SweepHi,y
    sta collisionPtr+1
    lda FlipX,x
    beq NormalX
    lda #0
    sec
    sbc endX
    sta endX
    lda #0
    sec
    sbc dx
    sta dx
NormalX
    lda endX
    clc
    adc #20
    cmp #40
    bcc InX
    jmp NextContact
InX
    lsr
    sta bitmask
    lda endX
    sec
    sbc dx
    clc
    adc #4
    lsr
    tax
    lda endY
    sec
    sbc dy
    clc
    adc #4
    lsr
    clc
    adc VxBase,x
    tax
    lda endY
    clc
    adc #16
    lsr
    clc
    adc VelocityOffset,x
    tay
    lda (collisionPtr),y
    tay
    ldx bitmask
    cpx #8
    bcc LowMask
    cpx #16
    bcc MidMask
    lda SweepHigh,y
    jmp TestBit
MidMask
    lda SweepMiddle,y
    jmp TestBit
LowMask
    lda SweepLow,y
TestBit
    and XBits,x
    bne HitDone
NextContact
    ldx collisionActor
    inx
    cpx #2
    beq NoHit
    jmp ContactLoop
NoHit
    clc
    rts
HitDone
    sec
    rts
'''
 logic=replace_range(logic,'Contact','Sound',contact)
 table=tab('CanonPair',norm)+tab('FlipX',flip)+tab('VxBase',[0,5,10,15,20])+tab('VelocityOffset',[vel.index((x,y))*16 if (x,y) in vel else 0 for x in range(-4,5,2) for y in range(-4,5,2)])+tab('XBits',[1<<(x%8) for x in range(20)])+'SweepLo\n    .byte '+','.join('<Sweep'+str(i) for i in range(6))+'\nSweepHi\n    .byte '+','.join('>Sweep'+str(i) for i in range(6))+'\n'+''.join(tab(f'Sweep{i}',row) for i,row in enumerate(rows))+tab('SweepLow',[v&255 for v in masks])+tab('SweepMiddle',[(v>>8)&255 for v in masks])+tab('SweepHigh',[(v>>16)&255 for v in masks])
 # old Bits table unused after new lookup
 logic=replace_range(logic,'Bits','EventLength',''); logic=replace_range(logic,'CollLo','LoadBars' if hud else 'LoadGlyph',table)
# Remove dead activeY store, overlay render-only pointer region and fatal buffer; contact scratch uses same phase-local pointer storage.
if reuse:
 hdr=logic[:logic.index('    seg CODE')];lines=hdr.splitlines();vars=[l for l in lines if ' ds ' in l];drop={'activeY','fatalbuf','dx','dy','collisionActor','collisionPtr','bitmask','endX','endY','stepX','stepY'};ptrs=['p0ptr','p1ptr','p2ptr','pfL','pfR','pf2ptr'];vars=[l for l in vars if l.split()[0] not in drop|set(ptrs)]+[f'{k} ds 2' for k in ptrs];addr=128;ram={}
 for l in vars:n,_,v=l.split();ram[n]=addr;addr+=int(v)
 aliases={'fatalbuf':'p0ptr','dx':'p0ptr','dy':'p0ptr+1','collisionActor':'p1ptr','collisionPtr':'p2ptr','bitmask':'p1ptr+1','endX':'pfL','endY':'pfL+1','stepX':'pfR','stepY':'pfR+1'}
 for n,e in aliases.items():q=e.split('+');ram[n]=ram[q[0]]+(int(q[1]) if len(q)>1 else 0)
 hdr='    processor 6502\n    seg.u RAM\n    org $80\n'+'\n'.join(vars)+'\n'+''.join(f'{n} = {e}\n' for n,e in aliases.items())
 logic=logic.replace('    ldx #115\nClearGame',f'    ldx #{addr-129}\nClearGame');render=render.replace('    lda r1y\n    sta activeY\n','');D['ram']=ram;D['app_bytes']=addr-128;meta['overlay']=aliases
else:hdr=None
if 'goalsoft' in flags:
 logic=logic.replace('AtStock\n    lda owner,y','AtStock\n    tya\n    cmp goal1,x\n    beq GoalStock\n    lda goal1,x\n    cmp #4\n    bcs GoalStock\n    lda cargo1,x\n    clc\n    adc #1\n    cmp Capacity,x\n    bcs NoTxn\nGoalStock\n    lda owner,y')
if goal:
 # Do not let incidental stock take the capacity needed for committed destination.
 logic=logic.replace('AtStock\n    lda owner,y','AtStock\n    tya\n    cmp goal1,x\n    bne NoTxn\n    lda owner,y')
# policy compression (per-state dictionary 4-bit commands, 2 goal rows packed per byte)
source[:2]=[logic,render]
if policy:
 for k in (2,3):
  s=source[k];b=(B/f'bank{k}.bin').read_bytes();sy=syms(B/f'bank{k}.sym');orig=[b[sy[f'Policy{i}']-0xf000:sy[f'Policy{i}']-0xf000+79] for i in range(42)];dicts=[sorted(set(z)) for z in zip(*orig)];assert max(map(len,dicts))<=16
  packed=[[dicts[j].index(orig[2*i][j])|(dicts[j].index(orig[2*i+1][j])<<4) for j in range(79)] for i in range(21)]
  assert all(dicts[j][(packed[i//2][j]>>(4*(i%2)))&15]==orig[i][j] for i in range(42) for j in range(79))
  pre=s[:s.index('    tax\n    lda PolicyLo,x',s.index('HaveSecondary\n'))];pre+='''    lsr
    tax
    lda PolicyLo,x
    sta ptr
    lda PolicyHi,x
    sta ptr+1
    ldy pairid
    lda (ptr),y
    bcc LowNibble
    lsr
    lsr
    lsr
    lsr
LowNibble
    and #15
    tax
    lda DictLo,y
    sta ptr
    lda DictHi,y
    sta ptr+1
    txa
    tay
    lda (ptr),y
    jmp PlanReturn
'''
  # loads/STA/LDY preserve carry from LSR, so packed parity survives.
  tables='PolicyLo\n    .byte '+','.join('<Policy'+str(i) for i in range(21))+'\nPolicyHi\n    .byte '+','.join('>Policy'+str(i) for i in range(21))+'\n'+''.join(tab('Policy'+str(i),v) for i,v in enumerate(packed))
  tables+='DictLo\n'+''.join('    .byte '+','.join('<Dict'+str(i) for i in range(a,min(a+16,79)))+'\n' for a in range(0,79,16))+'DictHi\n'+''.join('    .byte '+','.join('>Dict'+str(i) for i in range(a,min(a+16,79)))+'\n' for a in range(0,79,16))+''.join(tab('Dict'+str(i),v) for i,v in enumerate(dicts))
  source[k]=pre+tables+s[s.index('    echo "PLAN_END '):];meta[f'bank{k}_policy']={'entries':3318,'packed':1659,'dictionary_bytes':sum(map(len,dicts)),'max_per_state':max(map(len,dicts)),'exact_decodes':3318}
if 'bank' in flags:
 assert hud and lut and policy
 logic=source[0];a=logic.index('    ; live signed 2 digit display');b=logic.index('RivalArt =');code='HUDProc\n'+logic[a:b];code=code.replace('PrepareDone\n    rts','PrepareDone\n    jmp HUDReturn');logic=logic[:a]+'    jmp ToHUD\n'+logic[b:]
 a=logic.index('\nTimes5\n');b=logic.index('\nCanonPair\n');data=logic[a:b];logic=logic[:a]+logic[b:]
 a=logic.index('\nLoadBars\n');b=logic.index('    echo "LOGIC_END ');data+=logic[a:b];logic=logic[:a]+'\n'+logic[b:];source[0]=logic
 q=source[2];i=q.index('    echo "PLAN_END ');source[2]=q[:i]+'    org $fa00\n'+code+data+'\n'+q[i:]
 gate='ToHUD\n    lda $1ff8\n    jmp $fa00\nHUDReturn\n    lda $1ff6\n    rts\n'
 source=[s.replace('    org $fffc',gate+'    org $fffc') for s in source];meta['bank_reallocation']='HUD and terminal prep plus glyph/fatal tables to bank2 $FA00; tail-call, same stack depth'
if hdr:
 source=[hdr+s[s.index('    seg CODE'):] for s in source]
for i,s in enumerate(source):
 p=O/f'bank{i}.asm';p.write_text(s);r=subprocess.run([str(R.parent/'kit/kit/bin/dasm'),p.name,'-f3',f'-obank{i}.bin',f'-lbank{i}.lst',f'-sbank{i}.sym'],cwd=O,capture_output=True,text=True);(O/f'bank{i}.log').write_text(r.stdout+r.stderr);print(i,r.stdout,r.stderr);assert r.returncode==0
rom=b''.join((O/f'bank{i}.bin').read_bytes() for i in range(4));assert len(rom)==16384;assert len({rom[i:i+4096] for i in range(0,16384,4096)})==4
(O/'prototype.bin').write_bytes(rom);D['sha256']=hashlib.sha256(rom).hexdigest();(O/'design.json').write_text(json.dumps(D,indent=2));meta['sha256']=D['sha256'];meta['app_bytes']=D['app_bytes'];meta['tails']=[0xff80-int(re.search(r'(?:LOGIC_END|RENDER_END|PLAN_END)\s+\$([a-f0-9]+)',(O/f'bank{i}.log').read_text()).group(1),16) for i in range(4)];(O/'resource.json').write_text(json.dumps(meta,indent=2));print(meta)
