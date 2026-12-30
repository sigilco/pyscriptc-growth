import random,statistics,subprocess,time,json
fns=['bench_empty','bench_len','bench_platform','bench_maxsize','bench_full']
def run(cmd):
 t=time.perf_counter();p=subprocess.run(cmd,capture_output=True);return (time.perf_counter()-t)*1000,p
out={}
for fn in fns:
 cur=f'/tmp/baseline-ab/current-sysvar/{fn}'; nov=f'/tmp/baseline-ab/nov-sysvar/{fn}'
 for b in [cur,nov]:
  ms,p=run(b)
  if p.returncode: raise SystemExit((fn,b,p.stderr[-200:]))
 samples={'current':[],'nov':[],'pair_ratio':[],'pair_diff':[]}
 rng=random.Random(17)
 for _ in range(100):
  order=['current','nov'];rng.shuffle(order)
  vals={}
  for side in order:
   ms,p=run(cur if side=='current' else nov)
   if p.returncode: raise SystemExit((fn,side,p.stderr[-200:]))
   vals[side]=ms;samples[side].append(ms)
  samples['pair_ratio'].append(vals['current']/vals['nov'])
  samples['pair_diff'].append(vals['current']-vals['nov'])
 print(fn)
 row={}
 for side in ['current','nov']:
  xs=sorted(samples[side]); row[side]={'median':round(statistics.median(xs),3),'p25':round(xs[int((len(xs)-1)*.25)],3),'p75':round(xs[int((len(xs)-1)*.75)],3),'min':round(xs[0],3)}
  print(' ',side,row[side])
 print(' current/nov median',round(statistics.median(samples['current'])/statistics.median(samples['nov']),3),'paired-ratio-median',round(statistics.median(samples['pair_ratio']),3),'paired-diff-median-ms',round(statistics.median(samples['pair_diff']),3))
 row['paired_ratio_median']=round(statistics.median(samples['pair_ratio']),3);row['paired_diff_median_ms']=round(statistics.median(samples['pair_diff']),3)
 out[fn]={**row,'samples':samples}
open('/tmp/sysvar-ab-result.json','w').write(json.dumps(out,indent=2))
