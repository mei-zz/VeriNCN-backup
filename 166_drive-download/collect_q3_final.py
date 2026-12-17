import json,glob,numpy as np
base='/home/ubuntu2/DCDLP_RESP/CITATION_SCREEN_20261021/results'
for ds in ['citeseer','cora','pubmed']:
    print('\n==',ds);data={}
    for arm in ['OLD_L3','RAW_SET','L3_RAW_SUM']:
        for pat in [f'{base}/{ds}/{arm}/seed*_n20_e100_rl0p0/result.json',f'{base}/{ds}/{arm}/seed*_n20_e100/result.json']:
            for f in sorted(glob.glob(pat)):
                r=json.load(open(f));m=r['validation'].get('100')
                if m:data.setdefault(arm,{})[r['seed']]=m
    seeds=sorted(set(data.get('OLD_L3',{}))&set(data.get('RAW_SET',{}))&set(data.get('L3_RAW_SUM',{})))
    print(' common seeds',seeds)
    for arm in data:
        print(' ',arm,sorted(data[arm].keys()))
    for arm in ['OLD_L3','RAW_SET','L3_RAW_SUM']:
        if not data.get(arm):continue
        print(' ',arm,{k:round(float(np.mean([data[arm][s][k] for s in seeds])),6) for k in ['mrr','ap','auc','ce']})
    for a,b in [('L3_RAW_SUM','RAW_SET'),('L3_RAW_SUM','OLD_L3')]:
        d={k:[data[a][s][k]-data[b][s][k] for s in seeds] for k in ['mrr','ap','auc','ce']}
        print(' ',a,'-',b,{k:(round(float(np.mean(v)),6),sum(x>0 for x in v)) for k,v in d.items()},'vals_mrr',[round(x,5) for x in d['mrr']])
