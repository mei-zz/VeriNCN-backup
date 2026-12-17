# coding: utf-8
"""Complete numeric delivery and bounded interpretation. No new training/test."""
import csv,json,hashlib,shutil,collections
from pathlib import Path
import numpy as np
from attribution65_prepare import OUT,SRC,OLD,REPO
P=OUT/'analysis';DS=['cora','citeseer','pubmed','collab','hgb_pubmed','lastfm'];ARMS=['M00','M10','M01','M11']
LABEL={'cora':'Cora','citeseer':'CiteSeer','pubmed':'Planetoid PubMed','collab':'ogbl-collab','hgb_pubmed':'HGB-PubMed','lastfm':'LastFM'}

def readcsv(name):return list(csv.DictReader((P/name).open(encoding='utf-8-sig')))
def writecsv(name,rows):
    with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def dump(name,j):(P/name).write_text(json.dumps(j,indent=2,ensure_ascii=False),encoding='utf8')

def main():
    inv=json.loads((OUT/'FETCHED_INVENTORY.json').read_text(encoding='utf8'));entries={};cost=[];failures=[]
    for x in json.loads((OUT/'REUSE_MANIFEST.json').read_text(encoding='utf8')):
        assert hashlib.sha256(Path(x['score']).read_bytes()).hexdigest()==x['source_score_sha256']
        entries[x['dataset'],x['arm'],x['seed']]=dict(result=json.loads(Path(x['result']).read_text(encoding='utf8')),reused=True)
    for host in inv:
        for c in host['cells']:
            r=c['result'];key=(r['dataset'],r['arm'],r['seed']);assert key not in entries
            entries[key]=dict(result=r,reused=False)
            cost.append(dict(dataset=r['dataset'],arm=r['arm'],seed=r['seed'],server=host['server'],
                training_history_seconds=sum(x['seconds'] for x in r['history']),reported_fit_wall_seconds=r['seconds'],
                peak_torch_allocated_mib=r['peak_gpu_mib'],parameters=r['parameters'],torch_version=r['torch_version'],gpu=r['gpu']))
        for error in host['errors']:failures.append(dict(server=host['server'],path=error['path'],error=error['error'],resolution='Exact missing cache restored; corresponding recovery_attempt1 formal fit COMPLETE'))
    assert len(entries)==72 and len(cost)==33 and len(failures)==2
    audit=[]
    for ds in DS:
        for seed in range(3):
            block={a:entries[ds,a,seed]['result'] for a in ARMS}
            params=[];inputs={};traces={};full_init={};base_init={};cit_init={}
            for a,r in block.items():
                pa=r.get('parameter_audit',{});original=pa.get('original_audit',pa)
                params.append(r.get('parameters',pa.get('total_parameters')))
                if r.get('input_hashes'):inputs[a]=r['input_hashes']
                values=[x.get('negative_hash',x.get('negative_sha256')) for x in r.get('trace',[])]
                if values and all(x is not None for x in values):traces[a]=values
                if original.get('initial_backbone_sha256',r.get('initial_backbone_sha256')):base_init[a]=original.get('initial_backbone_sha256',r.get('initial_backbone_sha256'))
                if ds in DS[:3] and original.get('initial_full_state_sha256'):cit_init[a]=original['initial_full_state_sha256']
                if not entries[ds,a,seed]['reused']:full_init[a]=pa['initial_full_state_sha256']
            assert len(set(params))==1
            common=set.intersection(*[set(x) for x in inputs.values()])
            assert all(len({x[k] for x in inputs.values()})==1 for k in common)
            assert len({tuple(x) for x in traces.values()})<=1
            assert len(set(full_init.values()))<=1 and len(set(base_init.values()))<=1 and len(set(cit_init.values()))<=1
            audit.append(dict(dataset=ds,seed=seed,parameters=params[0],inputs_match_available_records=True,
                common_input_fields=sorted(common),methods_with_input_hashes=sorted(inputs),methods_with_negative_trace=sorted(traces),
                negative_traces_match=True,new_arms_full_initialization_match=True,backbone_initializations_match_where_archived=True,
                citation_full_initializations_match_where_archived=True,legacy_missing_metadata=[a for a in ARMS if a not in inputs or a not in traces],
                budget_epochs=20,test_closed=all(x.get('test_opened') is False for x in block.values())))
    dump('PAIRING_AND_FAIRNESS_AUDIT.json',audit);dump('FAILURES_AND_RESOLUTION.json',failures);writecsv('NEW_FIT_COST.csv',cost)
    dump('COST_SUMMARY.json',dict(new_fits=33,historical_reused=39,
        sum_training_history_seconds=sum(x['training_history_seconds'] for x in cost),
        sum_reported_fit_wall_seconds=sum(x['reported_fit_wall_seconds'] for x in cost),
        peak_per_fit_torch_allocated_mib=max(x['peak_torch_allocated_mib'] for x in cost),
        interpretation='Sums of overlapping fit wall times, not exclusive GPU-hours or campaign elapsed time. Smoke/cache/transfer cost excluded.',
        lastfm_cache_preparation_seconds=210.74362754821777))
    per=readcsv('ALL_PER_SEED_METRICS.csv');effects=readcsv('FACTORIAL_EFFECTS_PAIRED_QUERY_CI.csv');means={};summary=[];aux=[]
    effect={(r['dataset'],r['effect'],r['metric']):r for r in effects}
    for ds in DS:
        means[ds]={}
        for a in ARMS:
            block=[r for r in per if r['dataset']==ds and r['arm']==a]
            vals=np.array([float(r['primary']) for r in block]);means[ds][a]=float(vals.mean())
        r=effect[ds,'full_vs_cos','primary'];joint=effect[ds,'interaction','primary']
        summary.append(dict(dataset=ds,primary_metric='Hits@50' if ds=='collab' else 'head-group MRR' if ds in ['hgb_pubmed','lastfm'] else 'MRR',
            **means[ds],FULL_minus_COS=float(r['value']),FULL_minus_COS_ci95_low=float(r['ci95_low']),FULL_minus_COS_ci95_high=float(r['ci95_high']),
            FULL_positive_seeds=int(r['positive_seeds']),interaction=float(joint['value']),interaction_ci95_low=float(joint['ci95_low']),interaction_ci95_high=float(joint['ci95_high']),interaction_positive_seeds=int(joint['positive_seeds'])))
        for metric in ['ap','auc']:
            m={a:np.array([float(r[metric]) for r in per if r['dataset']==ds and r['arm']==a]) for a in ARMS}
            for name,coef in [('router',[-.5,.5,-.5,.5]),('head',[-.5,-.5,.5,.5]),('interaction',[1,-1,-1,1]),('full_vs_cos',[-1,0,0,1])]:
                sm=sum(c*m[a] for a,c in zip(ARMS,coef))
                aux.append(dict(dataset=ds,metric=metric,effect=name,value=float(sm.mean()),seed0=float(sm[0]),seed1=float(sm[1]),seed2=float(sm[2]),positive_seeds=int((sm>1e-12).sum()),ci='not computed for nonlinear global AP/AUC in this attribution report'))
    writecsv('PRIMARY_2X2_SUMMARY.csv',summary);writecsv('AUXILIARY_FACTORIAL_EFFECTS.csv',aux)
    rescue=[]
    for ds in DS:
        with np.load(P/('QUERY_CONTRIBUTIONS_'+ds+'.npz'),allow_pickle=False) as z:
            hit='hits50' if ds=='collab' else 'hits1';n=len(z['query_ids'])
            for a,b in [('M10','M00'),('M01','M00'),('M11','M00'),('M11','M10'),('M11','M01')]:
                for seed in range(3):
                    h1,h0=z[a+'__'+hit][seed],z[b+'__'+hit][seed];v1,v0=z[a+'__primary'][seed],z[b+'__primary'][seed]
                    corrected=int((h1>h0).sum());damaged=int((h1<h0).sum());wrong=int((h0==0).sum());correct=int((h0==1).sum())
                    rescue.append(dict(dataset=ds,method=a,reference=b,seed=seed,queries=n,correctness_metric=hit,rescued=corrected,damaged=damaged,
                        baseline_wrong=wrong,baseline_correct=correct,rescue_rate=corrected/wrong if wrong else None,damage_rate=damaged/correct if correct else None,
                        rank_improved=int((v1>v0+1e-12).sum()),rank_worsened=int((v1<v0-1e-12).sum()),primary_delta=float((v1-v0).mean())))
    writecsv('RANK_RESCUE_DAMAGE_ALL_PAIRS.csv',rescue)
    # Keep context attribution separate from the unchanged external baseline gap.
    external=[]
    previous=list(csv.DictReader((OLD/'final_analysis/MEAN_SD_ALL_METRICS.csv').open(encoding='utf-8-sig')))
    for ds in DS:
        for a in ['NCNC','COUNT']:
            matches=[r for r in previous if r['dataset']==ds and r['arm']==a]
            if matches:
                b=float(matches[0]['primary_mean']);external.append(dict(dataset=ds,baseline=a,baseline_primary=b,FULL=means[ds]['M11'],FULL_minus_baseline=means[ds]['M11']-b,source='64 fixed20 same protocol; not newly trained'))
            else:external.append(dict(dataset=ds,baseline=a,baseline_primary=None,FULL=means[ds]['M11'],FULL_minus_baseline=None,source='NOT_AVAILABLE; do not infer external competitiveness'))
    writecsv('EXTERNAL_BASELINE_CONTEXT.csv',external)
    decision=dict(status='LIMITED_GO',retain='Original fixed FULL system and scoped context-scoring value',
        no_go_claim='Universal positive router/head synergy or stable six-network ranking improvement',
        stop_expansion='Do not automatically start candidate gating, ranking loss or additional response/high-order modules',
        evidence=dict(cora='Both context locations improve ranking; head marginal effect larger; negative interaction',
            citeseer='Positive interaction offsets individually adverse ablations; net FULL-vs-COS tiny',
            pubmed='No positive FULL-vs-COS MRR mean; preserve auxiliary AP gain',
            collab='FULL exceeds both single-location means, head conditional gain3/3; other effects seed-dependent; below NCNC',
            hgb_pubmed='Head-only M01 mean best of four; router addition reduces MRR; negative interaction, large seed variation',
            lastfm='Tiny near-ceiling grouped-MRR gain; no reliable positive interaction; shared random-ID inputs, not native semantics'),
        next='Freeze all results and the existing unified method; close only essential matched-baseline/definition gaps for scoped paper claims. No per-dataset version switching. Novelty not established by this experiment.',
        test_opened=False,new_neural_training_in_analysis=0,figures_or_manuscript_created=False)
    dump('DECISION.json',decision)
    lines=['# 65号完整结果与研究判断','',
        '实验全部完成：33/33新增拟合 + 39个已核验复用结果 = 72/72单元。六网、四配置、三个训练种子、固定20轮；所有验证评分已取回重算，最大重算误差4.44e-16。test关闭，未连接.245，本次分析未新训练、未画图、未修改论文。',
        '', '结论为LIMITED_GO：保留原固定FULL系统及范围明确的上下文评分贡献；“两处上下文普遍正协同、六网稳定提分”的主张不成立，不据此直接进入新门控。这个结论不要求所有数据集/指标都赢，也不删除现有实际增益。',
        '', '本轮归因对象是原始标量r=q−b在1523参数路由和独立33参数评分头中的输入位置，不是RESP_SET、COALITION/J或COSI的新实验。M00两处均以cosine替代r；M10只有路由保留r；M01只有评分头保留r；M11两处保留r。其他结构/候选输入依然保留，不能称M00完全没有上下文。',
        '', '四配置均值如下；各网络保持原主指标，不能将这些数值跨协议平均或挑选不同配置拼成统一模型。','',
        '| 数据集/主指标 | M00/COS | M10/仅路由 | M01/仅评分头 | M11/FULL | FULL−COS |','| --- | ---: | ---: | ---: | ---: | ---: |']
    for row in summary:
        ds=row['dataset'];lines.append('| %s / %s | %.6f | %.6f | %.6f | %.6f | %+.6f |'%(LABEL[ds],row['primary_metric'],row['M00'],row['M10'],row['M01'],row['M11'],row['FULL_minus_COS']))
    lines += ['', '路由平均效应=((M10−M00)+(M11−M01))/2；评分头平均效应=((M01−M00)+(M11−M10))/2；交互=M11−M10−M01+M00。联合高于单项不等于超加性。',
        '', '| 数据集 | 路由效应 | 评分头效应 | 交互效应及查询级95%区间 | 交互正向种子 |','| --- | ---: | ---: | --- | --- |']
    for ds in DS:
        rr=effect[ds,'router','primary'];hh=effect[ds,'head','primary'];ii=effect[ds,'interaction','primary']
        lines.append('| %s | %+.6f | %+.6f | %+.6f [%+.6f, %+.6f] | %s/3 |'%(LABEL[ds],float(rr['value']),float(hh['value']),float(ii['value']),float(ii['ci95_low']),float(ii['ci95_high']),ii['positive_seeds']))
    lines += ['', 'Cora：路由、评分头平均效应均3/3正向，评分头效应较大。仅评分头相对COS为+0.018383；在它上面再加入路由为+0.002980，区间跨0。交互−0.005412、三个种子均负，表现为性能边际收益递减；是否由信息重叠导致尚未确定。不能解释为新正协同机制。FULL仍有真实的+0.021363净增益。',
        '', 'CiteSeer：两种单独配置相对COS均3/3下降；交互+0.017358、3/3正向，但FULL−COS只有+0.000219、2/3正向。正交互主要补偿单项损失，没有形成相对简单控制的明确实用净增益。',
        '', 'Planetoid PubMed：FULL−COS为−0.000691；评分头单独加入为−0.002100、0/3正向。保留AP辅助收益，不将其替换为本轮MRR主终点。',
        '', 'collab：FULL比仅路由+0.003562、3/3正向，比仅评分头+0.002225、2/3正向；组合平均值有用。但FULL−COS的种子差值为−0.007456/+0.015079/+0.006191，交互也只有2/3正向。大量查询给出窄的条件区间，不能掩盖跨种子波动。FULL Hits@50 .634229仍低于匹配NCNC .640298。',
        '', 'HGB-PubMed：M01 .929476高于FULL .924897。M01−COS为+0.006908、2/3正向；在评分头已有r时再加入路由为−0.004579、1/3正向。交互−0.008034，种子差值−0.005809/+0.016015/−0.034307，不能称普遍路由失效，但不支持稳定联合收益。M01仍低于COUNT .934343和NCNC .939211，不把内部改善等同外部领先。',
        '', 'LastFM：四配置组内MRR接近饱和；FULL−COS为+0.000737，两个正向、一个持平，查询级区间[−0.000451,+0.001910]。仅路由+0.000902、3/3正向但幅度小，交互无可靠正向证据。当前指标是每个用户组内首个正例的MRR、固定合法负例；不是单正例全尾实体排序或全量推荐结果。原数据没有原生属性，四配置共同使用冻结随机ID64，不能声称原生语义在异质图泛化。本轮没有LastFM外部基线结果。',
        '', '两真实异质数据集使用原宿主的可见训练关系无向投影和固定目标关系，未增加显式关系类型或关系路径条件化。这一轮是迁移适用性归因，不是关系敏感新机制的验证。',
        '', '辅助结果完整保存在ALL_PER_SEED_METRICS.csv与AUXILIARY_FACTORIAL_EFFECTS.csv。FULL−COS的AP均值六网均正，但这是辅助分类结果；HGB中M01的AP/AUC也高于FULL，不能据此宣布联合位置必要。',
        '', '统计边界：2000次查询级配对bootstrap，所有四臂共享抽样索引，三种子对应列一起保留后求平均；n是查询数，不是查询数×3。引文网络n=263/227/2216，collab n=60084（固定共享负例池），HGB n=2123源节点组，LastFM n=1847用户组。区间为固定图和三个既有种子的点态描述区间，未进行多重比较校正，不是跨训练随机性的总体区间，也不证明图样本独立。逐种子差值和SD另列；没有报告或编造p值。AP/AUC为非线性全局指标，本轮只报逐种子值及均值效应，没有将单个候选AUC贡献当独立样本。',
        '', '公平性：18个数据集×种子块的四臂参数数一致，已有字段可核验的输入、负例轨迹和初始化一致；33个新臂初始参数配对一致。历史collab M11缺逐epoch负例轨迹和输入哈希，不能声称这些缺失字段也已逐字节验证；其协议/初始宿主证据与既有固定缓存保留。运行环境跨V100/P100、PyTorch2.8/2.6/2.5，属于已记录运行差异，不称完全相同硬件复现。',
        '', '失败与成本：只有.250两次早期collab smoke缺旧缓存，原ERROR保留；精确恢复后两个正式单元在独立recovery_attempt1完成。无未解决正式fit失败；三个服务器已空闲。NEW_FIT_COST.csv记录33次成本，累计值是并行拟合耗时之和，不是独占GPU小时。所有原始评分与checkpoint留在本地archive65；SRC镜像仅报告/CSV与源码。',
        '', '下一步：停止用新名字或更复杂模块寻求普遍协同。若以快速Q2/Q3论文收敛为目标，固定已有统一FULL，保留Cora/引文排序和collab条件评分贡献，同时明报异质负向控制；只补核心论文主张确实缺少的匹配最近邻比较。若坚持六网统一稳定排序提升作为核心主张，当前证据为NO_GO。不能把Cora/CiteSeer选FULL、HGB选M01、LastFM选M10拼接成统一模型。归因实验没有解决公式级原创性或证明投稿准备已完成。本次不自动启动阶段B门控或阶段C排序损失。',
        '', '复现：E:/Z/attribution65_fetch.py取回允许三台服务器的验证结果；E:/Z/attribution65_analyze.py计算配对指标；E:/Z/attribution65_report.py生成本报告。历史源码和结果不覆盖，不访问test。']
    (P/'FINAL_ANALYSIS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    (P/'STATISTICAL_SCOPE.json').write_text(json.dumps(dict(replicates=2000,resampling_unit='query/headgroup as declared per dataset',
        shared_indices=True,preserve_seed_columns=True,seeds=[0,1,2],seed_population_uncertainty_in_CI=False,multiplicity='unadjusted pointwise descriptive intervals',
        no_pvalues=True,no_causal_or_novelty_claim=True,analysis_training=0,test_opened=False),indent=2),encoding='utf8')
    for f in P.iterdir():
        if f.suffix in ['.md','.json','.csv']:
            target=SRC/'analysis'/f.name;shutil.copy2(str(f),str(target))
    print(json.dumps(dict(state='REPORT_COMPLETE',cells=72,new=33,reused=39,decision='LIMITED_GO',sum_training_seconds=sum(x['training_history_seconds'] for x in cost),max_fit_gpu_mib=max(x['peak_torch_allocated_mib'] for x in cost))))

if __name__=='__main__':main()
