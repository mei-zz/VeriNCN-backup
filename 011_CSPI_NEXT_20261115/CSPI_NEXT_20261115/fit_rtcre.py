"""Train a lightweight candidate-relation readout on a frozen host. Validation only."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
from sklearn.metrics import roc_auc_score, average_precision_score
import pyarrow as pa, pyarrow.parquet as pq

BASE = Path('/home/zhoulihui/crsi_partition_20261114')
sys.path[:0] = [str(BASE), str(Path('/home/zhoulihui/cspi_stage0_20261115'))]
from rtcre_model import RelationEncoder, SummaryHead, MLPControl

DEV = torch.device('cuda')
torch.set_num_threads(2)


def read(p): return json.loads(Path(p).read_text())
def write(p, d): Path(p).write_text(json.dumps(d, indent=2) + '\n')
def journal(p, d):
    with Path(p).open('a') as f: f.write(json.dumps(d) + '\n')


def metrics(s, y):
    s = np.asarray(s, dtype=np.float64); y = np.asarray(y, dtype=bool)
    pos, neg = s[y], s[~y]
    return dict(**{f'hits{k}': float((pos > np.partition(neg, -k)[-k]).mean()) for k in (20, 50, 100)},
                ap=float(average_precision_score(y, s)), auc=float(roc_auc_score(y, s)),
                pauc1=float(roc_auc_score(y, s, max_fpr=.01)))


def load(p):
    d = torch.load(p, map_location='cpu', weights_only=False)
    node,role,p,valid,cn,bridge=d['candidate']
    out = dict(query=d['query'].to(DEV), h=d['h'].to(DEV),
               candidate=[node.long().to(DEV),role.long().to(DEV),p.float().to(DEV),valid.bool().to(DEV),cn.float().to(DEV),bridge.float().to(DEV)],
               response=d['response'].float().to(DEV), variance=d['variance'].float().to(DEV),
               degree=d['degree'].float().to(DEV), base=d['base_logit'].float().to(DEV), n_pos=d['n_pos'])
    return out


def head_for(kind, dim):
    if kind in ('real', 'shuffled', 'unary'):
        return RelationEncoder(dim, width=32, layers=2, relation_mode=kind).to(DEV)
    if kind == 'summary':
        return SummaryHead(dim, width=32).to(DEV)
    if kind == 'mlp':
        return MLPControl(dim, width=32, hidden=32).to(DEV)
    raise ValueError(kind)


def forward(head, d):
    node, role, p, valid, cn, bridge = d['candidate']
    return head(d['h'], node, role, valid, p, cn, d['degree'], d['response'], d['variance'], bridge, d['query'])


def evaluate(head, d, kind):
    if kind == 'none':
        s = d['base'].detach().cpu().numpy()
    else:
        head.eval()
        with torch.no_grad():
            s = (d['base'] + forward(head, d)).detach().cpu().numpy()
    y = np.arange(len(s)) < d['n_pos']
    return metrics(s, y), s


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--kind', choices=('none', 'summary', 'mlp', 'unary', 'real', 'shuffled'), required=True)
    p.add_argument('--epochs', type=int, default=20)
    p.add_argument('--hard', action='store_true')
    p.add_argument('--run', type=Path, required=True)
    a = p.parse_args()
    a.run.mkdir(parents=True, exist_ok=False)
    m = read(a.cache / 'manifest.json')
    vd = load(a.cache / 'validation.pt')
    dim = vd['h'].shape[1]
    head = head_for(a.kind, dim) if a.kind != 'none' else None
    params = sum(x.numel() for x in head.parameters()) if head else 0
    config = dict(kind=a.kind, hard=a.hard, cache=str(a.cache), host=m.get('host_run'), checkpoint=m.get('checkpoint'),
                  epochs=a.epochs, params=params, test=False)
    write(a.run / 'config.json', config)
    if a.kind == 'none':
        val, score = evaluate(None, vd, 'none')
        pq.write_table(pa.table(dict(u=vd['query'][:, 0].cpu().numpy(), v=vd['query'][:, 1].cpu().numpy(),
                                     label=(np.arange(len(score)) < vd['n_pos']), logit=score)), a.run / 'per_edge_best.parquet')
        write(a.run / 'summary.json', dict(val=val, last=val, best_epoch=0, params=0, config=config))
        print('NONE', val, flush=True); return
    opt = torch.optim.Adam(head.parameters(), lr=.002)
    best, best_ep = -1., 0
    rows = m['batches']
    for ep in range(1, a.epochs + 1):
        head.train()
        batch_rows = [r for r in rows if r['epoch'] == (ep - 1) % 2 + 1]
        losses = []
        for row in batch_rows:
            d = load(a.cache / row['file'])
            opt.zero_grad(set_to_none=True)
            s = d['base'] + forward(head, d)
            n = d['n_pos']
            loss = torch.nn.functional.softplus(-s[:n]).mean() + torch.nn.functional.softplus(s[n:]).mean()
            if a.hard:
                hard = s[n:].topk(max(1, len(s[n:]) // 100)).values
                loss = loss + .1 * torch.nn.functional.softplus(hard[None, :] - s[:n, None]).mean()
            assert torch.isfinite(loss)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(head.parameters(), 5.)
            opt.step(); losses.append(float(loss.detach()))
        val, _ = evaluate(head, vd, a.kind)
        row = dict(epoch=ep, loss=float(np.mean(losses)), **val)
        journal(a.run / 'curve.jsonl', row)
        if val['hits100'] > best:
            best, best_ep = val['hits100'], ep
            torch.save(dict(model=head.state_dict(), epoch=ep, val=val), a.run / 'best.ckpt')
        torch.save(dict(model=head.state_dict(), epoch=ep, val=val), a.run / 'last.ckpt')
        print(a.kind, ep, row, flush=True)
    ck = torch.load(a.run / 'best.ckpt', map_location=DEV, weights_only=False)
    head.load_state_dict(ck['model'])
    val, score = evaluate(head, vd, a.kind)
    pq.write_table(pa.table(dict(u=vd['query'][:, 0].cpu().numpy(), v=vd['query'][:, 1].cpu().numpy(),
                                 label=(np.arange(len(score)) < vd['n_pos']), logit=score)),
                   a.run / 'per_edge_best.parquet')
    write(a.run / 'summary.json', dict(val=val, last=row, best_epoch=best_ep, params=params, config=config))
    print('DONE', a.kind, val, flush=True)


if __name__ == '__main__':
    main()





