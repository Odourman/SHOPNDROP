import json,pathlib,re,sys
D=pathlib.Path(__file__).parent
policy=int(sys.argv[1]);lim=int(sys.argv[2]);P=D/f'long_policy{policy}'; rows=[]
for l in (P/'blocks.jsonl').read_text().splitlines():
 try:r=json.loads(l)
 except:continue
 if r['frame']>lim:break
 rows.append(r)
selected=set();prev=None;hits=[];acts=[]
for r in rows:
 b=bytes.fromhex(r['ram']);f=r['frame']
 if prev is not None and r['mode0']==0 and b[0x1a]<prev[0x1a]:
  # grace counts down exactly while active after a single hit; terminal may begin anywhere in block.
  if b[0x1a]:
   h=f-(90-b[0x69]);selected.update(range(max(3,h-10),h+13));hits.append((f,h,b[0x1a]))
  else:
   selected.update(range(max(3,f-r['n']-5),f+8));hits.append((f,None,b[0x1a]))
 if r['action'].startswith('pickup') or r['action']=='pay':
  if len(acts)<5:selected.update(range(f-2,f+4));acts.append((f,r['action']))
 prev=b
# sample ordinary paths
selected.update(range(130,136));selected.update(range(180,186));selected={x for x in selected if x<rows[-1]['frame']}
for color in ('normal','fixed'):
 B=D/f'vis{policy}_{color}';B.mkdir(exist_ok=True);(B/'snaps').mkdir(exist_ok=True)
 (B/'autoexec.script').write_text(f'exec {B}/replay.script replay\n')
 # frame is current boundary after 3 partial/cold frames. capture at scanline 230, before overscan Update.
 # separate nested scripts prefix exact frame index for unambiguous snapshots and associated RAM.
 (B/'sample.script').write_text('scanLine #230\ndump 80 ff 7\ndump {_scan} {_scan} 1\ndump {(_fCount&$ff)+$100} {(_fCount&$ff)+$100} 1\nsaveSnap\nframe #1\n')
 (B/'boundary.script').write_text('dump 80 ff 7\ndump {_scanEnd} {_scanEnd} 1\ndump {(_fCount&$ff)+$100} {(_fCount&$ff)+$100} 1\n')
 cmd=['base 16','frame #3'];t=3;controls=set();oldfire=False
 for r in rows:
  ds=set(k for k in (r['direction'],r.get('extra_direction')) if k);fire=r['fire'];
  for k in ('Up','Down','Left','Right'):
   if (k in ds)!=(k in controls):cmd.append('joy0'+k+' '+('0' if k in ds else '1'))
  if fire!=oldfire:cmd.append('joy0Fire '+('0' if fire else '1'))
  controls=ds;oldfire=fire;n=r['n'];end=t+n;assert end==r['frame'];
  while t<end:
   if t in selected:cmd.append(f'exec {B}/sample.script f{t:07d}');t+=1
   else:
    nxt=min([x for x in selected if t<x<end]+[end]);cmd.append('frame #'+str(nxt-t));t=nxt
  cmd.append(f'exec {B}/boundary.script b{t:07d}')
 (B/'replay.script').write_text('\n'.join(cmd)+'\n');(B/'selection.json').write_text(json.dumps(dict(policy=policy,frames=sorted(selected),hits=hits,actions=acts,end=t,rows=rows),indent=2));print(B,len(selected),t)
