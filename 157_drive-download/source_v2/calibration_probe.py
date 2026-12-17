"""Validation-only marginal calibration probe, separate from the frozen training matrix."""
import argparse
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from run_jsc import build, load
from jsc_data import adjacency, hide_edges, oracle_labels, target_removed
from jsc_model import propose, proposal_embeddings, recovery_terms


@torch.no_grad()
def view(x, train, ids, models, seed, rate, pattern):
    enc, base, head = models
    visible = target_removed(train, ids, len(x))
    visible, hidden = hide_edges(visible, len(x), seed, rate, pattern)
    graph = adjacency(visible, len(x))
    emb = enc(x, graph)
    prepared = proposal_embeddings(base, emb)
    rows = []
    for edges in train[ids].t().split(256, dim=1):
        edges = edges.sort(dim=0).values
        c = propose(base, emb, graph, edges, head.k, prepared)
        z = oracle_labels(hidden, edges, c, len(x))
        delta = head(emb, edges, c, "recovery")["delta"]
        eligible = c.valid.sum(1) >= 2
        amplitude = delta / torch.minimum(c.p, 1-c.p)
        rows.append(tuple(a[eligible].double() for a in (c.p, z, c.valid, amplitude)))
    return tuple(torch.cat(column) for column in zip(*rows))


def fit(views):
    logits, labels = (torch.cat([view[i][view[2].bool()] for view in views]) for i in range(2))
    logits = logits.logit()
    log_slope = torch.zeros((), dtype=torch.double, requires_grad=True)
    intercept = torch.zeros_like(log_slope, requires_grad=True)
    opt = torch.optim.LBFGS([log_slope, intercept], max_iter=100, line_search_fn="strong_wolfe")

    def objective():
        opt.zero_grad()
        predicted = logits * log_slope.exp() + intercept
        loss = F.binary_cross_entropy_with_logits(predicted, labels) + 1e-4*log_slope.square()
        loss.backward()
        return loss

    opt.step(objective)
    return float(log_slope.detach().exp()), float(intercept.detach())


def score(view, slope=1., intercept=0.):
    p, z, valid, amplitude = view
    p = (p.logit()*slope+intercept).sigmoid().clamp(1e-6,1-1e-6)
    delta = torch.minimum(p,1-p)*amplitude
    joint, independent = recovery_terms(p,p+delta,p-delta,z,valid)
    total = valid.sum()
    return dict(candidates=int(total), positives=int((z*valid).sum()),
                mean_p=float((p*valid).sum()/total), brier=float(((p-z).square()*valid).sum()/total),
                joint_nll=float(joint.sum()/total), independent_nll=float(independent.sum()/total))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    torch.set_num_threads(2)
    run = args.run
    cfg = json.loads((run/"config.json").read_text())
    summary = json.loads((run/"summary.json").read_text())
    x, train, _, _, _ = load(cfg, torch.device("cpu"))
    models = build(cfg, x)
    state = torch.load(run/summary["best_checkpoint"], map_location="cpu", weights_only=False)
    for model, weights in zip(models, state["model"]):
        model.load_state_dict(weights)
        model.eval()
    order = torch.randperm(len(train),generator=torch.Generator().manual_seed(593013))
    batch = min(cfg["batch"], len(order)//2)
    rate = cfg["mask_rate"]
    fit_views = [view(x, train, order[:batch], models, 99_000_000+s, rate,"independent")
                 for s in range(3)]
    slope, intercept = fit(fit_views)
    report = dict(dataset=cfg["dataset"], seed=cfg["seed"], slope=slope, intercept=intercept,
                  checkpoint=summary["best_checkpoint"], heldout_masks={})
    for idx, pattern in enumerate(("independent","fixed","degree")):
        data = view(x, train, order[batch:2*batch], models, 99_000_010+idx, rate, pattern)
        report["heldout_masks"][pattern] = dict(raw=score(data), calibrated=score(data,slope,intercept))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
