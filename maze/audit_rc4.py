#!/usr/bin/env python3
"""Static row-code resource proof, not an emulator or exhaustive bus trace."""
from pathlib import Path
import hashlib,itertools,re,json
MAP=['...##...','.##...#.','........','.#..##.#','..#..#..','.##..#..','.......#','#......#']
walk={8*y+x for y,r in enumerate(MAP) for x,c in enumerate(r) if c=='.'}
xs=[16,32,48,64,96,112,128,144]
rom=Path('maze.bin').read_bytes();sym={m.group(1):int(m.group(2),16) for l in Path('maze.sym').read_text().splitlines() if (m:=re.match(r'^(\w+)\s+([0-9a-f]{4})\b',l))}
assert len(rom)==16384 and sym['RamEnd']==0xf8
# Derive every single actor's possible fine-X occupancy from actual legal edges.
# If any pair has disjoint tile reservations it may coexist; their base-9 digits
# must not overlap. Pairwise disjointness implies the same for four actors.
byrow=[[] for _ in range(8)]
for origin in sorted(walk):
 for dest in [origin]+[q for q in walk if abs(q//8-origin//8)+abs(q%8-origin%8)==1]:
  for phase in ([0] if origin==dest else range(1,8)):
   contact=dest if phase>=4 else origin;r=contact//8;x=xs[origin%8]
   if phase and abs(dest-origin)==1:x+=(xs[dest%8]-x)*phase//8
   slot,off=divmod(x//4,4);states=[0]*10;states[slot]=1+off
   if off and slot<9:states[slot+1]=4+off
   wall=[0]+[8 if c=='#' else 0 for c in MAP[r][:4]]+[0]+[8 if c=='#' else 0 for c in MAP[r][4:]]
   assert all(not(a and b) for a,b in zip(states,wall)),(origin,dest,phase,states,wall)
   byrow[r].append((frozenset((origin,dest)),states))
pairs=0
for row in byrow:
 for (a,sa),(b,sb) in itertools.combinations(row,2):
  if a.isdisjoint(b):
   pairs+=1;assert all(not(x and y) for x,y in zip(sa,sb)),(a,b,sa,sb)
# All indexed lookups on the critical visible path are page-local.
tables={n:81 for t in ('Head','Shoulder','Basket','Wheel') for n in (t+'GlyphL',t+'GlyphR')}
tables.update({t+'GlyphG':8 for t in ('Head','Shoulder','Basket','Wheel')});tables.update({'AccentLo':8,'AccentHi':8,'StockLeft':32,'StockRight':32})
tables.update({f'Stock{t}PF{i}':32 for t in ('Top','Mid','Bottom') for i in (1,2)})
checks={n:{'address':hex(sym[n]),'entries':k,'page_local':(sym[n]&255)+k-1<256} for n,k in tables.items()};assert all(x['page_local'] for x in checks.values())
report={'rom_sha256':hashlib.sha256(rom).hexdigest(),'reachable_tile_positions':len(walk),'single_actor_phases':sum(map(len,byrow)),'legal_same_row_pairs':pairs,'pairwise_digit_conflict':0,'page_local_tables':checks,'banks_free_before_ffb0':{n:0xffb0-sym[n] for n in ('LogicEnd','HUDEnd','VideoEnd','PresentationEnd')},'limitations':'Pairwise proof of row-code occupancy under distinct origin/reservation invariant. Does not prove every hardware write or emulator scanline; actual raster fixtures and tapes separate.'}
print(json.dumps(report,indent=2))
