import json,numpy as np
from pathlib import Path
D=Path(__file__).parent; B=D/'out/RC6/closure_capture_final'; l=[json.loads(s) for s in (B/'longplay_input.jsonl').read_text().splitlines()];src=np.memmap(B/'longplay_tia.raw',dtype='<f4',mode='r').reshape(-1,2);rate=44100;clock=np.array([(0,l[0]['audio_offset'])]+[(x['t'],x['audio_bytes']/352800) for x in l if 'audio_bytes' in x]+[(l[-1]['t'],len(src)/rate)]);_,idx=np.unique(clock[:,1],return_index=True);clock=clock[idx];win=441;std=src[:len(src)//win*win].reshape(-1,win,2).std((1,2));on=np.where(np.r_[False,(std[1:]>.006)&(std[:-1]<=.006)])[0]/100;on=on[np.r_[True,np.diff(on)>.04]];events=json.load(open(B/'audio_visual_events.json'));used=set();re=[];updated=[]
for e in events:
 pred=np.interp(e['video_t'],clock[:,0],clock[:,1]);k=int(np.argmin(abs(on-pred)));delta=on[k]-pred;e={k:v for k,v in e.items() if k not in ('matched','audio_t','clock_prediction','residual','host_residual')};e['matched']=bool(abs(delta)<=.6 and k not in used)
 if e['matched']:
  used.add(k);t=np.interp(on[k],clock[:,1],clock[:,0]);e.update(audio_t=float(on[k]),clock_prediction=float(pred),residual=float(delta),host_residual=float(t-e['video_t']));re.append(e)
 updated.append(e)
cal=np.median([e['host_residual'] for e in re[:5]]);(B/'audio_visual_events.json').write_text(json.dumps(updated,indent=2));(B/'clock_calibration.json').write_text(json.dumps(dict(calibration_events=re[:5],offset_seconds=float(cal),holdout_count=len(re[5:]),holdout_p95_seconds=float(np.percentile([abs(e['host_residual']-cal) for e in re[5:]],95)),unmatched=[e for e in updated if not e['matched']]),indent=2))
