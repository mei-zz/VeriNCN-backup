import json,glob,os,numpy as np
base='/home/ubuntu2/DCDLP_RESP/CITATION_SCREEN_20261021/results'
for ds in ['citeseer','cora','pubmed']:
    print('\n==',ds)
    rows={}
    for arm in ['RAW_SET','L3_RAW_SUM']:
        for pat in [f'{base}/{ds}/{arm}/seed*_n20_e100_rl0p0/result.json',f'{base}/{ds}/{arm}/seed*_n20_e100/result.json']:
            for f in sorted(glob.glob(pat)):
                r=json.load(open(f));m=r['validation'].get('100');
                if m: rows.setdefault(arm,{})[r['seed']]=m
    for arm in rows:print(arm,sorted(rows[arm].keys()))
    seeds=sorted(set(rows.get('RAW_SET',{}))&set(rows.get('L3_RAW_SUM',{})))
    for s in seeds:
        a=rows['RAW_SET'][s];b=rows['L3_RAW_SUM'][s]
        print(' seed',s,'RAW',{k:round(a[k],6) for k in ['mrr','ap','auc','ce']},'SUM',{k:round(b[k],6) for k in ['mrr','ap','auc','ce']},'delta',{k:round(b[k]-a[k],6) for k in ['mrr','ap','auc','ce']})
    if seeds:
        for k in ['mrr','ap','auc','ce']:
            d=[rows['L3_RAW_SUM'][s][k]-rows['RAW_SET'][s][k] for s in seeds]
            print(' ',k,'mean delta',round(float(np.mean(d)),6),'positive',sum(x>0 for x in d),'/',len(d),'vals',[round(x,5) for x in d])
