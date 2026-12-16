import pathlib,json,collections,numpy as np,re,sys
from PIL import Image
from native_batch import parse,val
D=pathlib.Path(__file__).parent
G=json.loads((D/'out/RC4/geometry.json').read_text()); fixed_colors=[(158,19,18),(230,230,62),(106,174,237)]; normals=[(153,153,32),(194,61,60),(121,221,251)]
def masks(r,b):
 out=[]; px=val(r,'px',3);py=val(r,'py',3);cargo=val(r,'cargo',3);dirs=val(r,'dir',3);pages=[6+cargo[0],6+cargo[1],9+cargo[2]]
 if not val(r,'lives'):pages[0]=14 if val(r,'ready') else 13
 elif val(r,'grace') or val(r,'latched'):pages[0]=12
 for i in range(3):
  m=np.zeros((228,320),bool);startx=(px[i]-7)*2;offset=100-(py[i]//2);page=b[pages[i]*256:(pages[i]+1)*256]
  for y in range(5,96):
   v=page[offset+y];yy=28+2*(y-5)
   if i<2:
    if dirs[i]&1:v=int(f'{v:08b}'[::-1],2)
    for k in range(8):
     if v&(128>>k):m[yy:yy+2,startx+2*k:startx+2*k+2]=True
   elif v&1:
    w=2*(1<<((v>>4)&3));m[yy+1:yy+3,startx:startx+w]=True
  out.append(m)
 return out

def img(p):return np.array(Image.open(p).convert('RGB'))
def samplefiles(d):return {int(re.search(r'_f(\d+)_',p.name).group(1)):p for p in d.rglob('*.png') if re.search(r'_f(\d+)_',p.name)}
def data(d,kind,n):return parse((d/f'fixture_F6_dbg_{kind}{n:07d}.dump').read_text().splitlines())
report={};records=[]
for ver in ['RC4','RC5','RC6']:
 B=(D/f'out/{ver}/bank1.bin').read_bytes();suff='' if ver=='RC4' else '_'+ver.lower();tot=collections.Counter(); by_identity=[collections.Counter() for _ in range(3)];examples=[];boundary_mismatches=[];missing_pairs=[];normcolors=collections.Counter();wall_missing=[];event_data=[]
 for p in [0,1,3]:
  normal=D/f'vis{p}_normal{suff}';fixed=D/f'vis{p}_fixed{suff}';nf=samplefiles(normal);ff=samplefiles(fixed);selection=json.loads((normal/'selection.json').read_text());
  for row in selection['rows']:
   n=row['frame']
   try:a=data(normal,'b',n);z=data(fixed,'b',n)
   except Exception as e:boundary_mismatches.append([p,n,'missing',str(e)]);continue
   # Compare all persistent gameplay RAM (some renderer scratch depends on exact stop point; image colors do not affect it).
   if a[0].hex()!=row['ram'] or z[0]!=a[0] or a[3]!=262 or z[3]!=262:boundary_mismatches.append([p,n,'state/raster',a[0].hex(),z[0].hex(),row['ram'],a[3],z[3]])
   tot['boundaries']+=1
  for n in selection['frames']:
   if n not in nf or n not in ff:missing_pairs.append([p,n]);continue
   r,c,i,scan,fc=data(fixed,'f',n);r2,_,_,scan2,fc2=data(normal,'f',n)
   assert r==r2 and scan==scan2==230 and fc==fc2==n%256,(p,n)
   a=img(ff[n]);normalimg=img(nf[n]);tot['pairs']+=1
   if val(r,'mode')==1:continue
   expected=masks(r,B);actual=[np.all(a==col,axis=2) for col in fixed_colors]
   # Exclude HUD and bottom debugger grey/beam area; actor poses are in safe visible region when correctly placed.
   region=np.zeros((228,320),bool);region[28:206]=True
   # TIA P0 > P1 > Ball under score mode. Actual masks compare to raw and priority-clipped masks.
   visible=[expected[0],expected[1]&~expected[0],expected[2]&~(expected[0]|expected[1])]
   # ROM data used for raw expected image; independently test intended alignment for special pages.
   alignment_bug=bool((val(r,'grace') or val(r,'latched') or not val(r,'lives')) and ver=='RC4')
   if alignment_bug:tot['special_art_displaced_frames']+=1
   good=True;detail=[]
   for j in range(3):
    exp=visible[j]&region;act=actual[j]&region;raw=expected[j]&region;miss=int((exp&~act).sum());extra=int((act&~exp).sum());occl=int((raw&~exp).sum());nraw=int(raw.sum());nobs=int(act.sum());by_identity[j].update(frames=1,expected=nraw,observed=nobs,occluded=occl,missing=miss,extra=extra,zero=int(nobs==0),complete=int(miss==0 and extra==0));good &= (miss==extra==0)
    detail.append([nraw,nobs,occl,miss,extra]);
   if good:tot['mask_exact']+=1
   else:
    tot['mask_mismatch']+=1
    if len(examples)<20:examples.append([p,n,detail,list(r[:6]),val(r,'grace'),val(r,'cargo',3),val(r,'lives')])
   # Compare walls only in non-actor pixels, outside debugger grey/beam region.
   w=np.zeros((228,320),bool);w[28:210]=np.repeat(np.repeat(np.asarray(G['stock_masks'][val(r,'stock')])[5:96],2,axis=0),8,axis=1).astype(bool);w &= region & ~(expected[0]|expected[1]|expected[2]); left=w.copy();left[:,160:]=False;right=w.copy();right[:,:160]=False
   missw=int((left&~np.all(normalimg==normals[0],axis=2)).sum()+(right&~np.all(normalimg==normals[1],axis=2)).sum());tot['wall_pixels_checked']+=int(w.sum());tot['wall_rgb_mismatch_pixels']+=missw
   if missw and len(wall_missing)<10:wall_missing.append([p,n,missw])
   records.append(dict(version=ver,policy=p,frame=n,mode=val(r,'mode'),pos=list(r[:6]),lives=val(r,'lives'),grace=val(r,'grace'),latched=val(r,'latched'),event=val(r,'newEvent'),hit=val(r,'hitNow'),cargo=val(r,'cargo',3),details=detail,wall_mismatch=missw,aligned=not alignment_bug))
 report[ver]=dict(counts=dict(tot),identities=[dict(x) for x in by_identity],boundary_mismatches=boundary_mismatches[:5],boundary_mismatch_count=len(boundary_mismatches),missing_pairs=missing_pairs,examples=examples,wall_examples=wall_missing)
(D/'mask_audit.json').write_text(json.dumps(report,indent=2));(D/'mask_records.jsonl').write_text('\n'.join(map(json.dumps,records))+'\n');print(json.dumps(report,indent=2))
