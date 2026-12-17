import json,sys,csv
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');c=connect()
try:
 source='''import pathlib,json,numpy as np
r=pathlib.Path('/home/ubuntu/DCDLP-main');t=r/'L3_WITNESS_CONTRAST_20261020';rows=[];feature=[]
for ds in ['cora','citeseer']:
 for arm in ['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES','NO_SOC','CAPACITY','SOC']:
  for seed in range(3):
   p=(t/'confirm'/ds/arm/('seed%d'%seed) if arm in ['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES'] else r/('SOC_EXTERNAL_LONG100_20261020' if arm=='SOC' else 'SOC_ATTRIBUTION100_20261020')/'results'/ds/arm/('seed%d'%seed))
   with np.load(p/'validation_epoch100.npz') as z:ps=z['positive'].astype(np.float64);ns=z['negative'].astype(np.float64)
   loss_pos=float(np.logaddexp(0,-ps).mean());loss_neg=float(np.logaddexp(0,ns).mean());frac=len(ps)/(len(ps)+ns.size)
   row=dict(dataset=ds,arm=arm,seed=seed,positive_ce=loss_pos,negative_ce=loss_neg,positive_ce_weighted=frac*loss_pos,negative_ce_weighted=(1-frac)*loss_neg,aggregate_ce=frac*loss_pos+(1-frac)*loss_neg,positive_logit_mean=float(ps.mean()),negative_logit_mean=float(ns.mean()))
   if arm in ['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES']:
    with np.load(p/'branch_probe_epoch100.npz') as z:
     n=int(z['positive_prefix_count']);v=z['branch_delta'];row.update(probe_positive_delta_mean=float(v[:n].mean()),probe_negative_delta_mean=float(v[n:].mean()),probe_positive_delta_sd=float(v[:n].std()),probe_negative_delta_sd=float(v[n:].std()))
   rows.append(row)
 with np.load(r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')) as z:nn=len(z['x']);pop=[z['valid_pos'].copy(),z['valid_neg'].reshape(-1,2).copy()]
 with np.load(t/'cache'/ds/'valid.npz') as z:keys=z['keys'];raw=z['raw']
 for label,pairs in zip(['positive','negative'],pop):
  kk=np.minimum(pairs[:,0],pairs[:,1])*nn+np.maximum(pairs[:,0],pairs[:,1]);ix=np.searchsorted(keys,kk);assert np.array_equal(keys[ix],kk);rr=raw[ix];count=rr[:,[20,21,21,20]];active=count>0;multi=count>=2
  feature.append(dict(dataset=ds,population=label,n=len(pairs),nonempty_both=float((rr[:,20:22].min(1)>0).mean()),degree_ge2_both=float((rr[:,20:22].min(1)>=2).mean()),effective_witness_count_active_mean=float(rr[:,12:16][active].mean()),max_weight_active_mean=float(rr[:,16:20][active].mean()),max_weight_multineighbor_mean=float(rr[:,16:20][multi].mean()),effective_fraction_multineighbor_mean=float((rr[:,12:16][multi]/count[multi]).mean())))
print(json.dumps(dict(score_rows=rows,feature_rows=feature,new_model_inference=False,test_opened=False)))
'''
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
 d=json.loads(out);(A/'analysis/SCORE_AND_WITNESS_DIAGNOSTICS.json').write_text(json.dumps(d,indent=2))
 for name,rr in [('SCORE_CLASS_DECOMPOSITION.csv',d['score_rows']),('WITNESS_FEATURE_POPULATIONS.csv',d['feature_rows'])]:
  fields=list(rr[0])+sorted(set().union(*(r.keys() for r in rr))-set(rr[0]))
  with (A/'analysis'/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rr)
 print(json.dumps(dict(citeseer=[r for r in d['score_rows'] if r['dataset']=='citeseer' and r['arm'] in ['WITNESS','NO_SOC','CAPACITY']],features=d['feature_rows'])))
finally:c.close()
