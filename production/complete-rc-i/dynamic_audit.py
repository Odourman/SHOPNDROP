import json,collections
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import label
D=Path(__file__).parent;R=D/'RC4';g=json.loads((R/'geometry.json').read_text());masks=np.repeat(np.repeat(np.array(g['stock_masks'],bool)[:,5:96,:],2,axis=1),8,axis=2);wall=np.logical_and.reduce(masks);out=[]
for p in sorted((R/'corrected_capture/longplay_snaps').glob('*.png'),key=lambda p:p.stat().st_mtime):
 im=np.array(Image.open(p).convert('RGB'))[28:210];obs=im.max(axis=2)>0
 best=min(range(8),key=lambda i:np.sum(masks[i]^obs));m=masks[best];missing=int(np.sum(m&~obs));extra=obs&~m
 if missing>1000:continue # title/other screen, explicitly excluded
 # actual RGB only; background split in score mode shares actor colors. No independent RAM pose oracle.
 colors=[(153,153,32),(194,61,60),(121,221,251)];counts=[int(np.sum(extra&np.all(im==c,axis=2))) for c in colors];recognized=np.logical_or.reduce([np.all(im==c,axis=2) for c in colors]);wall_rgb=[int(np.sum(m&np.all(im==c,axis=2))) for c in colors];comp,n=label(extra);sizes=np.bincount(comp.ravel())[1:];out.append(dict(file=p.name,stock_mask=best,wall_missing=missing,expected_wall_pixels=int(m.sum()),fixed_wall_missing=int(np.sum(wall&~obs)),extra_pixels=int(extra.sum()),extra_by_identity_color=counts,extra_unclassified=int(np.sum(extra&~recognized)),wall_rgb=wall_rgb,component_sizes=sorted(sizes.tolist(),reverse=True)))
summary=dict(frames=len(out),fixed_wall_missing=sum(x['fixed_wall_missing'] for x in out),expected_wall_pixels=sum(x['expected_wall_pixels'] for x in out),all_wall_missing=sum(x['wall_missing'] for x in out),frames_missing_color=[sum(x['extra_by_identity_color'][i]==0 for x in out) for i in range(3)],unclassified_extra=sum(x['extra_unclassified'] for x in out));(R/'dynamic_rgb.json').write_text(json.dumps(dict(summary=summary,frames=out),indent=2));print(summary)
