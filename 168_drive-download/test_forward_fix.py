import sys, torch
sys.path.insert(0,'/home/ubuntu2/DCDLP_RESP/L3_RESP_SET_COLLAB100_20261021')
import runner as r
for arm in ['RESP_SET']:
    model,pred,opt,data,tr,scope,initial,a=r.build(0,arm)
    h=model(data.x,data.adj_t);edge=tr[:8].T
    out=pred(h,data.adj_t,edge);print('runner',arm,'edge',tuple(edge.shape),'out',tuple(out.shape),flush=True)
    assert out.numel()==edge.shape[1]
import runner_mix as rm
for arm in ['MIX_SET','RG_SET']:
    model,pred,opt,data,tr,scope,initial,a=rm.build(0,arm)
    h=model(data.x,data.adj_t);edge=tr[:8].T
    out=pred(h,data.adj_t,edge);print('runner_mix',arm,'edge',tuple(edge.shape),'out',tuple(out.shape),flush=True)
    assert out.numel()==edge.shape[1]
print('FORWARD_FIX_OK')
