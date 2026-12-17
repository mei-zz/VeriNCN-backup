"""Four validation-only interventions around the frozen full publication model."""
import os
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(name,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','8')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,csv,hashlib,importlib.util,itertools,json,sys,time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
OUT=ROOT/'result/innovation3/MECHANISM_120_20261017'
BASE=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017'
ARMS=('R_COUNT_ONLY','FIXED_FUSION','GLOBAL_FUSION','ROUTER_SHUFFLE')
DATASETS=('cora','pubmed','citeseer');LAST=None
sys.path.insert(0,str(BASE))
spec=importlib.util.spec_from_file_location('mechanism_frozen_common',BASE/'common.py')
f=importlib.util.module_from_spec(spec);sys.modules[spec.name]=f;spec.loader.exec_module(f)
original_make=f.make;original_verify=f.verify_lock;original_inputs=f.inputs


def location(ds,seed,arm,host='NCNC'):
    assert host=='NCNC' and arm in ARMS
    return HERE/'training'/ds/('seed_'+str(seed))/arm


def baseline(ds,seed):return BASE/'training/NCNC'/ds/('seed_'+str(seed))/'D_CONTEXT/result.json'


def verify():
    original_verify()
    lock=f.read(OUT/'SOURCE_FREEZE.json')
    for rel,digest in lock['files'].items():assert f.sha(ROOT/rel)==digest,'MECHANISM_SOURCE_CHANGED '+rel
    return lock


def sealed_inputs(phase,ds):
    assert phase!='TEST','MECHANISM_CAMPAIGN_TEST_CLOSED'
    return original_inputs(phase,ds)


def parameter_count(module):return sum(p.numel() for p in module.parameters())


def sanity(torch,pred,stores,arm):
    dsr=pred.base;store=stores['valid'];dsr.set_store(store)
    keys=store.keys[:min(32,len(store.keys))];pairs=torch.stack((keys//store.n,keys%store.n),1)
    before=f.statehash(torch,pred);cpu=torch.get_rng_state().clone();gpu=torch.cuda.get_rng_state().clone()
    with torch.no_grad():
        weights=dsr.alpha(pairs)
        assert torch.allclose(weights.sum(1),torch.ones(len(pairs),device='cuda'),atol=1e-6)
        assert torch.allclose(weights,dsr.alpha(pairs.flip(1)),atol=1e-7)
        if arm=='FIXED_FUSION':assert torch.allclose(weights,torch.full_like(weights,1/3))
        elif arm=='GLOBAL_FUSION':
            saved=dsr.global_logits.detach().clone()
            dsr.global_logits.copy_(torch.tensor([.3,-.1,.7],device='cuda'))
            expected=torch.softmax(dsr.global_logits,0).expand(len(pairs),3)
            assert torch.allclose(dsr.alpha(pairs),expected)
            dsr.global_logits.copy_(saved)
        elif arm=='ROUTER_SHUFFLE':
            last=dsr.router.net[2];saved=last.weight.detach().clone()
            last.weight.copy_(torch.arange(last.weight.numel(),device='cuda').reshape(last.weight.shape)*.01)
            rows=store.lookup(pairs);expected=dsr.router(store.context[store.donor_context[rows]])
            assert torch.allclose(dsr.alpha(pairs),expected,atol=1e-7)
            last.weight.copy_(saved)
        for branch in dsr.branches:assert torch.allclose(branch(pairs),torch.zeros(len(pairs),device='cuda'),atol=1e-7)
        assert torch.allclose(pred.delta(pairs.T),torch.zeros((len(pairs),1),device='cuda'),atol=1e-7)
    assert before==f.statehash(torch,pred),'SANITY_CHANGED_PARAMETERS'
    assert torch.equal(cpu,torch.get_rng_state()) and torch.equal(gpu,torch.cuda.get_rng_state()),'SANITY_CHANGED_RNG'
    return dict(initial_expert_and_semantic_residuals_zero=True,endpoint_swap=True,
                routing_intervention_correct=True,sanity_restored_weights_and_rng=True)


def make(ds,seed,arm,host='NCNC',test=False):
    global LAST
    assert arm in ARMS and host=='NCNC' and not test
    v,model,pred,opt,data,tr,scope,a,stores,audit=original_make(ds,seed,'D_CONTEXT',host,False)
    torch,nn=v.torch,v.nn;reference=f.read(baseline(ds,seed));ref=reference['parameter_audit']
    assert audit['initial_full_model_hash']==ref['initial_full_model_hash'],'REFERENCE_INITIALIZATION_MISMATCH'
    assert {k:f.ah(x) for k,x in a.items()}==reference['input_hashes']
    dsr=pred.base;original_experts=[f.statehash(torch,b) for b in dsr.branches]
    encoder_hash=f.statehash(torch,model);core_hash=f.statehash(torch,dsr.base);semantic_hash=f.statehash(torch,pred.head)
    details=dict(reference_initial_full_model_hash=audit['initial_full_model_hash'],
                 reference_source=str(baseline(ds,seed).relative_to(ROOT)),test_accessed=False)
    if arm=='R_COUNT_ONLY':
        norm=f.read(f.cache(ds,'train').parent/('norm_seed'+str(seed)+'.json'))
        mu=np.asarray(norm['mean'])[5:7];std=np.asarray(norm['std'])[5:7];values={}
        for store in stores.values():
            with np.load(f.cache(ds,store.context_split),allow_pickle=False) as z:
                assert np.array_equal(z['keys'],store.keys.cpu().numpy())
                values[id(store)]=torch.as_tensor(((z['raw'][:,5:7].astype(np.float64)-mu)/std).astype(np.float32),device='cuda')
        class CountExpert(nn.Module):
            def __init__(self):
                super().__init__();self.kind='COUNT_ONLY';self.store=None;self.values=values
                with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                    torch.manual_seed(3100100+100*seed)
                    self.encoder1=nn.Linear(2,6).cuda();self.encoder2=nn.Linear(6,7).cuda();self.head=nn.Linear(7,1).cuda()
                nn.init.zeros_(self.head.weight);nn.init.zeros_(self.head.bias)
            def forward(self,pairs):
                x=self.values[id(self.store)][self.store.lookup(pairs)]
                return self.head(torch.relu(self.encoder2(torch.relu(self.encoder1(x))))).flatten()
        dsr.branches[0]=CountExpert()
        assert parameter_count(dsr.branches[0])==75
        details.update(count_architecture='2->6 ReLU->7 ReLU->1',count_parameters=75,
                       count_inputs='train-occurrence standardized log1p(T), log1p(S)',
                       router_keeps_original_T_S=True,
                       capacity_note='75 declared, all coordinates connected by design; original R declares75 but51 structural active coordinates; no claim of equal effective capacity')
    elif arm=='FIXED_FUSION':
        del dsr.router;dsr.arm='A4'
        details.update(routing='fixed1/3',router_parameters=0,unreadable_padding=False)
    elif arm=='GLOBAL_FUSION':
        del dsr.router;dsr.arm='A5';dsr.global_logits=nn.Parameter(torch.zeros(3,device='cuda'))
        details.update(routing='global learned3 logits',router_parameters=3,unreadable_padding=False)
    else:
        dsr.arm='A9';power={}
        for split,store in stores.items():
            with np.load(f.OLD/'data/FINAL'/ds/(split+'_features.npz'),allow_pickle=False) as z:
                freq=z['frequency'][:,seed if split=='train' else 0].astype(np.float64)
            changed=torch.any(torch.abs(store.context-store.context[store.donor_context])>1e-7,dim=1).cpu().numpy()
            power[split]=dict(unique_changed_fraction=float(changed.mean()),
                              occurrence_weighted_changed_fraction=float(np.dot(changed,freq)/freq.sum()))
        details.update(routing='original frozen A9 whole-context donor, only router input moved',
                       shuffle_power=power,experts_and_semantic_features_unshuffled=True,
                       label_free_buckets='existing degree/GRAPH/P3/P4 strata; no new donor search')
    pred.set_store(stores['valid'])
    new_experts=[f.statehash(torch,b) for b in dsr.branches]
    assert new_experts[1:]==original_experts[1:]
    if arm!='R_COUNT_ONLY':assert new_experts==original_experts
    assert f.statehash(torch,model)==encoder_hash and f.statehash(torch,dsr.base)==core_hash
    assert f.statehash(torch,pred.head)==semantic_hash
    check=sanity(torch,pred,stores,arm)
    # Rebuild optimizer after replacement/removal so it owns exactly the live parameters.
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},
                          {'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    total=parameter_count(model)+parameter_count(pred)
    expected={'R_COUNT_ONLY':341,'FIXED_FUSION':258,'GLOBAL_FUSION':261,'ROUTER_SHUFFLE':341}[arm]
    assert total-audit['base_parameters']==expected
    audit.update(mechanism_arm=arm,reference_initial_full_model_hash=details['reference_initial_full_model_hash'],
                 initial_full_model_hash=f.statehash(torch,model,pred),total_parameters=total,added_parameters=expected,
                 initial_base_model_hash=f.statehash(torch,model,dsr),initial_expert_state_hashes=new_experts,
                 untouched_graph_path_and_semantic_initialization=True,intervention=details,sanity=check)
    audit['reference_slot_initializations']=audit['slots']
    audit['slots']=[dict(kind=b.kind,slot=i,state_sha256=new_experts[i]) for i,b in enumerate(dsr.branches)]
    LAST=(v,model,pred,stores,audit)
    return v,model,pred,opt,data,tr,scope,a,stores,audit


def install():
    f.make=make;f.train_path=location;f.verify_lock=verify;f.inputs=sealed_inputs


def train(ds,seed,arm):
    install();row=f.train(ds,seed,arm)
    reference=f.read(baseline(ds,seed))
    assert row['input_hashes']==reference['input_hashes'] and row['schedule_hash']==reference['schedule_hash']
    trace=row['trace'];reftrace=reference['trace']
    assert [r['negative_hash'] for r in trace]==[r['negative_hash'] for r in reftrace]
    row.update(mechanism_task=HERE.name,baseline_full_validation=reference['validation'],
               baseline_checkpoint_sha256=reference['checkpoint_sha256'],
               paired_permutation_match=[r['permutation_hash'] for r in trace]==[r['permutation_hash'] for r in reftrace],
               paired_rng_match=[(r['cpu_rng_hash'],r['cuda_rng_hash']) for r in trace]==[(r['cpu_rng_hash'],r['cuda_rng_hash']) for r in reftrace],
               new_test_accessed=False)
    if LAST is not None:
        v,model,pred,stores,audit=LAST;torch=v.torch
        row['last_minibatch_gradient_audit']={k:dict(grad_none=p.grad is None,nonzero=None if p.grad is None else int(torch.count_nonzero(p.grad)))
            for k,p in pred.base.named_parameters() if k.startswith('branches.0.') or k.startswith('router.') or k=='global_logits'}
        if seed==0:
            store=stores['valid'];alpha=[];experts=[];semantic=[];pred.eval()
            with torch.no_grad():
                for start in range(0,len(store.keys),2048):
                    keys=store.keys[start:start+2048];pairs=torch.stack((keys//store.n,keys%store.n),1)
                    alpha.append(pred.base.alpha(pairs).cpu().numpy())
                    experts.append(torch.stack([b(pairs) for b in pred.base.branches],1).cpu().numpy())
                    semantic.append(pred.delta(pairs.T).flatten().cpu().numpy())
            alpha=np.concatenate(alpha);experts=np.concatenate(experts)
            np.savez_compressed(location(ds,seed,arm)/'validation_mechanism_diagnostics.npz',keys=store.keys.cpu().numpy(),
                                router_alpha=alpha,expert_residuals=experts,weighted_expert_residuals=alpha*experts,semantic_residual=np.concatenate(semantic))
    f.write(location(ds,seed,arm)/'result.json',row);return row


def summarize():
    records=[];contrasts=[]
    for ds,arm in itertools.product(DATASETS,ARMS):
        diffs=[]
        for seed in range(10):
            path=location(ds,seed,arm)/'result.json';r=f.read(path);assert r['state']=='COMPLETE' and not r['new_test_accessed']
            assert f.sha(path.parent/'final.pt')==r['checkpoint_sha256']
            ref=r['baseline_full_validation'];met=r['validation']
            records.append(dict(dataset=ds,seed=seed,arm=arm,split='validation',epochs=5,**met,
                                total_parameters=r['parameter_audit']['total_parameters'],
                                added_parameters=r['parameter_audit']['added_parameters'],
                                paired_permutation_match=r['paired_permutation_match'],paired_rng_match=r['paired_rng_match'],
                                source=str(path.relative_to(ROOT))))
            diffs.append({m:ref[m]-met[m] for m in ('mrr','ce','hits10','hits20','auc','ap')})
        d=np.array([x['mrr'] for x in diffs]);rng=np.random.RandomState(20261017+DATASETS.index(ds)*10+ARMS.index(arm))
        boot=d[rng.randint(10,size=(10000,10))].mean(1);signs=np.array(list(itertools.product((-1,1),repeat=10)))
        contrasts.append(dict(dataset=ds,control=arm,delta_orientation='reference_full_minus_control',
                              mean_delta={m:float(np.mean([x[m] for x in diffs])) for m in diffs[0]},
                              per_seed_delta=diffs,mrr_wins=int((d>0).sum()),
                              mrr_ci=[float(np.quantile(boot,.025)),float(np.quantile(boot,.975))],
                              exact_p=float(np.mean(np.abs(signs@d/10)>=abs(d.mean())-1e-15))))
    high=0
    for i,j in enumerate(np.argsort([x['exact_p'] for x in contrasts])):
        high=max(high,min(1.,(12-i)*contrasts[j]['exact_p']));contrasts[j]['holm_p']=high
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'ALL_PER_SEED_METRICS.csv').open('w',newline='',encoding='utf-8-sig') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    f.write(OUT/'RESULTS.json',dict(state='COMPLETE',training_runs=120,records=records,paired_contrasts=contrasts,
                                  baseline='read-only existing full validation trajectories; no new baseline fits',
                                  test_accessed=False,new_split=False,no_automatic_extra_runs=True))
    lines=['# 120次机制消融结果','','现有正式划分；种子0–9；五epoch固定最终checkpoint；validation only。完整模型引用原正式实验validation记录。', '',
           '| 数据集 | 新对照 | 对照MRR | 原完整模型MRR | Full−对照 | 胜数 | Holm p |',
           '|---|---|---:|---:|---:|---:|---:|']
    for d in contrasts:
        rs=[r for r in records if r['dataset']==d['dataset'] and r['arm']==d['control']]
        control=np.mean([r['mrr'] for r in rs]);delta=d['mean_delta']['mrr']
        lines.append('| {} | {} | {:.6f} | {:.6f} | {:+.6f} | {}/10 | {:.6f} |'.format(d['dataset'],d['control'],control,control+delta,delta,d['mrr_wins'],d['holm_p']))
    lines+=['','## 解释范围','',
            'R_COUNT_ONLY保留router中的T/S，只替换R编码分支，检验超边对编码相对强计数替代的条件增量；75声明参数相同，但原R有零输入对应的不活跃坐标，不能称等有效容量。',
            'FIXED/GLOBAL分别只有0/3融合参数，未用闲置padding匹配83参数router；这些比较存在真实功能容量差异。ROUTER_SHUFFLE与完整模型结构和参数量相同，只移动路由上下文，专家与语义输入不动。实际干预变化率在每次parameter_audit中。',
            '正向结果支持本协议下的增量；未胜出结果保留，用于收窄机制表述，不自动删除整体设计或触发改公式/重采样。所有置信区间依赖固定图上的优化种子，不是新划分确认。CE差值为Full−对照，负值有利于Full。',
            '未开启新test，未生成新划分，未重训基线或修改I1/I2/I3原定义。所有诊断使用validation。']
    (OUT/'FINAL_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    (OUT/'C2C_HANDOFF.md').write_text('STATUS: EXECUTED\nTASK: MECHANISM_120_20261017\nTRAINING_COMPLETE: 120/120\nBASELINE: REUSED_FULL_VALIDATION\nNEW_SPLIT: NO\nNEW_TEST: NO\nFROZEN_DEFINITIONS_MODIFIED: NO\nNEXT_EXPECTED_STEP: REVIEW_MECHANISM_RESULTS\n',encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('train','summarize'));p.add_argument('--dataset',choices=DATASETS)
    p.add_argument('--seed',type=int,choices=range(10));p.add_argument('--arm',choices=ARMS);args=p.parse_args()
    if args.command=='train':train(args.dataset,args.seed,args.arm)
    else:verify();summarize()
