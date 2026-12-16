"""Host-clock alignment of actual PCM. No change to native audible sample runs or video pace.
Only silence/gaps are inserted/removed based on independent captured byte-clock samples.
Raw PCM and raw video are archived. Event matches are audit evidence, not used as alignment anchors.
"""
import pathlib,json,numpy as np,subprocess,hashlib,collections
D=pathlib.Path(__file__).parent; B=D/'out/RC6/closure_capture_final'; logs=[json.loads(l) for l in (B/'longplay_input.jsonl').read_text().splitlines()]; src=np.memmap(B/'longplay_tia.raw',dtype='<f4',mode='r').reshape(-1,2); rate=44100; duration=390.01643233333334
clock=[(0,logs[0]['audio_offset'])]+[(x['t'],x['audio_bytes']/352800) for x in logs if 'audio_bytes' in x]+[(logs[-1]['t'],len(src)/rate)]; clock=np.asarray(clock); assert np.all(np.diff(clock[:,0])>0) and np.all(np.diff(clock[:,1])>=0)
# Remove duplicates in sample clock for inverse interpolation.
_,idx=np.unique(clock[:,1],return_index=True);clock=clock[idx];cal=json.load(open(B/'clock_calibration.json'));latency=cal['offset_seconds'];win=441;n=len(src)//win;x=np.asarray(src[:n*win]).reshape(n,win,2);std=x.std(axis=(1,2));active=np.where(std>.001)[0];runs=[]
for j in active:
 if not runs or j-runs[-1][1]>9:runs.append([int(j),int(j)])
 else:runs[-1][1]=int(j)
out=np.zeros((round(duration*rate),2),dtype='<f4');last=0;rows=[];loss=0
for a,b in runs:
 lo=max(0,(a-3)*win);hi=min(len(src),(b+4)*win);dst=round((float(np.interp(lo/rate,clock[:,1],clock[:,0]))-latency)*rate);desired=dst;dst=max(last,dst,0);end=min(len(out),dst+hi-lo);take=max(0,end-dst);out[dst:end]=src[lo:lo+take];loss+=(hi-lo)-take;rows.append(dict(src_lo=lo,src_hi=hi,dst_lo=dst,dst_hi=end,desired_dst=desired,copy_samples=take,audible_onset_src=a*win,sha256=hashlib.sha256(src[lo:lo+take].tobytes()).hexdigest()));last=end
# All audible 10ms windows must lie in an intact copied run (no sample alteration).
assert loss==0 and all(np.array_equal(out[r['dst_lo']:r['dst_hi']],src[r['src_lo']:r['src_hi']]) for r in rows)
# Match measured visual events to independently aligned raw onsets, without using events to move audio.
events=json.load(open(B/'audio_visual_events.json'));matched=[]
for e in events:
 if not e.get('matched'):continue
 a=round(e['audio_t']*rate);r=next((r for r in rows if r['src_lo']<=a<r['src_hi']),None)
 if r is None:continue
 actual=(r['dst_lo']+a-r['src_lo'])/rate;matched.append(dict(**e,aligned_audio_t=actual,aligned_residual=actual-e['video_t']))
report=dict(algorithm='Copy native audible PCM runs byte-for-byte; only quiet gaps adjusted according to buffered PCM-clock/host time log and constant host latency calibrated on first five clearly matched visual events; remaining events held out. No atempo, waveform stretch, pitch change, replacement or video retiming. AAC encoding is lossy; raw archived.',video_duration=duration,source_audio_seconds=len(src)/rate,output_audio_seconds=len(out)/rate,segments=len(rows),copied_sample_pairs=sum(r['copy_samples'] for r in rows),discarded_quiet_sample_pairs=len(src)-sum(r['copy_samples'] for r in rows),audible_sample_loss=loss,max_overlap_shift_seconds=max((r['dst_lo']-r['desired_dst'])/rate for r in rows),events_matched=len(matched),events_total=len(events),calibration_events=5,calibrated_host_latency_seconds=latency,holdout_events=len(matched)-5,holdout_p95_seconds=float(np.percentile([abs(e['aligned_residual']) for e in matched[5:]],95)),holdout_max_seconds=max(abs(e['aligned_residual']) for e in matched[5:]),p95_abs_aligned_residual=float(np.percentile([abs(e['aligned_residual']) for e in matched],95)),max_abs_aligned_residual=max(abs(e['aligned_residual']) for e in matched),median_aligned_residual=float(np.median([e['aligned_residual'] for e in matched])),limitations='Buffered host byte clock and 30fps capture imply finite sync uncertainty; event onset correspondence is nearest-match bounded audit, not a proof of exact phase. Unmatched and priority-overlapping cues not claimed. Raw game audio not replaced.')
(B/'aligned_pcm_segments.json').write_text(json.dumps(rows,indent=2));(B/'aligned_events.json').write_text(json.dumps(matched,indent=2));(B/'alignment_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True);path=B/'aligned_tia.raw';out.tofile(path);subprocess.run(['ffmpeg','-v','error','-y','-i',str(B/'longplay_video.mp4'),'-f','f32le','-ar','44100','-ac','2','-i',str(path),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-shortest','/mnt/data/SHOPNDROP_RC6_gameplay.mp4'],check=True)
