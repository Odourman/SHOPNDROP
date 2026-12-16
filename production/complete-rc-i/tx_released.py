from campaign import *
exec((D/'transactions.py').read_text().split('# Each case has a short SCRIPT')[0])
cmd=[];selected=[]
for i,(c,(init,fire)) in enumerate(zip(cases,sequences)):
 if fire:continue
 cmd+=init+frame;selected.append(c)
a,b,e=run(cmd,'released_transactions');assert len(a)==len(b)==len(selected),(len(a),len(b),len(selected),e)
for c,r,l in zip(selected,a,b):
 o=sample(r,l);c['observed']=o;c['pass']=all(o[k]==v for k,v in c['expected'].items()) and l==262 and not o['timerFault'] and o['minTimer']>1
out=dict(total=len(selected),passed=sum(c['pass'] for c in selected),minTimer=min(c['observed']['minTimer'] for c in selected),errors=e,failures=[c for c in selected if not c['pass']]);(D/'released_transactions.json').write_text(json.dumps(dict(summary=out,cases=selected),indent=2));print(out,flush=True)
