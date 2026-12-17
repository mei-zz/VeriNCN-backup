"""Planetoid NCNC reproduction and JSC experiments. Test is a separate command."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import sys
import time

import numpy as np
import torch
import torch_geometric
import ogb
from sklearn.metrics import average_precision_score, roc_auc_score
from torch.nn import functional as F
from torch_geometric.utils import negative_sampling
from torch_geometric.data import Data
from torch_geometric.data.data import DataEdgeAttr, DataTensorAttr
from torch_geometric.data.storage import GlobalStorage

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "NeuralCommonNeighbor"))
from model import GCN, IncompleteCN1Predictor
from ogbdataset import loaddataset
from jsc_data import adjacency, assert_absent, digest, hide_edges, oracle_labels, target_removed
from jsc_model import JSCHead, MODES, RECOVERY, propose, proposal_embeddings, recovery_terms, permute_legal

OFFICIAL = {
    "Cora": dict(xdp=.7, tdp=.3, gnndp=.05, preedp=.4, pt=.75, alpha=1., scale=4.3,
                 offset=2.8, gnnlr=.0043, prelr=.0024, batch=1152),
    "Pubmed": dict(xdp=.3, tdp=0., gnndp=.1, preedp=0., pt=.5, alpha=.3, scale=5.3,
                   offset=.5, gnnlr=.0097, prelr=.002, batch=2048),
}
UPSTREAM = "11d597013750da17ce7468e344bec756a7af39a4"
DISCLAIMER = "Zero means non-CN in the observed training graph, not absence in the complete real network."


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf8")


def log(path, obj):
    with path.open("a", encoding="utf8") as out:
        out.write(json.dumps(obj, allow_nan=False) + "\n")


def csv_file(path, rows):
    if rows:
        with path.open("w", newline="", encoding="utf8") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def load(cfg, device):
    seed_all(cfg["seed"])
    with torch.serialization.safe_globals([Data, DataEdgeAttr, DataTensorAttr, GlobalStorage]):
        data, split = loaddataset(cfg["dataset"], False)
    raw_hash = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(Path(data_root(cfg["dataset"])).glob("ind.*"))}
    # Keep held-out labels outside the training routine.
    train = split["train"]["edge"].to(device)
    valid = {k: v.to(device) for k, v in split["valid"].items()}
    assert_absent(train, valid["edge"], data.num_nodes)
    return data.x.to(device), train, valid, split["test"], raw_hash


def data_root(dataset):
    return "dataset/" + ("PubMed" if dataset == "Pubmed" else dataset) + "/raw"


def source_hashes():
    files = ("run_jsc.py", "jsc_model.py", "jsc_data.py", "NeuralCommonNeighbor/model.py",
             "NeuralCommonNeighbor/utils.py", "NeuralCommonNeighbor/ogbdataset.py")
    return {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}


def build(cfg, x):
    d, h = cfg["dim"], cfg["official"]
    enc = GCN(x.shape[1], d, d, 1, h["gnndp"], ln=True, conv_fn="puregcn",
              jk=True, xdropout=h["xdp"], taildropout=h["tdp"]).to(x.device)
    base = IncompleteCN1Predictor(d, d, 1, 3, .05, h["preedp"], ln=True, cndeg=-1,
                                  use_xlin=True, tailact=True, pt=h["pt"], alpha=h["alpha"],
                                  scale=h["scale"], offset=h["offset"], trainresdeg=-1,
                                  testresdeg=-1, splitsize=8192).to(x.device)
    head = JSCHead(d, cfg["k"], cfg["eta"], cfg["identity_projection"]).to(x.device)
    return enc, base, head


def recovery(h, graph, hidden, query, head, base):
    losses, regs, stats = [], [], []
    prepared = proposal_embeddings(base, h)
    for edges in query.t().split(256, dim=1):
        edges = edges.sort(dim=0).values
        c = propose(base, h, graph, edges, head.k, prepared)
        d = head(h, edges, c, "recovery")
        y = oracle_labels(hidden, edges, c, h.shape[0]).to(h.dtype)
        nll, ind = recovery_terms(c.p, d["plus"], d["minus"], y, c.valid)
        count, recovered = c.valid.sum(-1), y.sum(-1).long()
        eligible = count >= 2
        losses.append(nll[eligible].sum())
        regs.append(d["delta"].square().sum())
        stats.append(torch.stack((count, recovered, nll.detach(), ind, ((c.p-y).square()*c.valid).sum(-1),
                                  d["delta"].detach().abs().sum(-1)), dim=1))
    stats = torch.cat(stats)
    total = stats[stats[:, 0] >= 2, 0].sum().clamp_min(1)
    return sum(losses) / total, sum(regs) / stats[:, 0].sum().clamp_min(1), stats


def summarize_recovery(stats, pattern, rate):
    data = stats.detach().cpu().numpy()
    buckets = [("all", data[:, 0] >= 2)]
    for lo, hi in ((2, 3), (4, 7), (8, 15), (16, 10000)):
        for positives in (0, 1, 2):
            use = (data[:, 0] >= lo) & (data[:, 0] <= hi)
            use &= data[:, 1] == positives if positives < 2 else data[:, 1] >= 2
            buckets.append((f"K{lo}-{hi}_positives{positives}", use))
    result = []
    for group, mask in buckets:
        rows = data[mask]
        count, pos, jn, ind, brier, delta = rows.sum(axis=0)
        if count:
            result.append(dict(split="synthetic-train-mask-validation", pattern=pattern,
                               mask_rate=rate, group=group, pairs=len(rows), candidates=int(count),
                               positive_recovered=int(pos), joint_nll=float(jn/count),
                               independent_nll=float(ind/count), brier=float(brier/count),
                               mean_abs_delta=float(delta/count),
                               candidate_count_distribution=json.dumps(np.bincount(rows[:, 0].astype(int)).tolist())))
    return result


def link_metrics(score, labels):
    pos, neg = score[labels == 1], score[labels == 0]
    return {**{f"hits{k}": float((pos > np.partition(neg, -k)[-k]).mean()) if len(neg) >= k else 1.
               for k in (20, 50, 100)},
            "auc": float(roc_auc_score(labels, score)),
            "ap": float(average_precision_score(labels, score))}


@torch.no_grad()
def evaluate(enc, base, head, x, graph, split, mode, dump=False):
    for m in (enc, base, head):
        m.eval()
    start = time.perf_counter()
    edges = torch.cat((split["edge"], split["edge_neg"]))
    y = np.arange(len(edges)) < len(split["edge"])
    h = enc(x, graph)
    scores, details = [], []
    for side in (split["edge"], split["edge_neg"]):
        for batch in side.split(8192):
            if mode == "off" and not dump:
                score, info = base(h, graph, batch.t()).flatten(), []
            else:
                score, info = head.score(base, h, graph, batch.t(), mode, diagnostics=dump)
            scores.append(score.cpu())
            details.extend(info)
    scores = torch.cat(scores).numpy()
    return link_metrics(scores, y), time.perf_counter()-start, scores, y, details


def dump_edges(run, cfg, epoch, val_output):
    _, _, scores, labels, details = val_output
    rows, samples = [], []
    for edges, c, d in details:
        norms = torch.stack([d[name].norm(dim=-1) for name in ("var_ind","var_dep","var_joint")], dim=-1).cpu()
        counts = c.valid.sum(-1).cpu()
        deg = c.degree[edges].cpu()
        p, delta, q1, q2, esum = [t.detach().cpu().numpy() for t in
                                  (c.p, d["delta"], d["plus"], d["minus"], d["e"].sum(-1))]
        shuffle = permute_legal(d["delta"], c.p, c.valid).cpu().numpy()
        nodes, roles, cns = c.node.cpu(), c.role.cpu(), c.cn_count.cpu()
        residual = d["residual"].cpu()
        for i, (u, v) in enumerate(edges.t().cpu().tolist()):
            k = int(counts[i])
            idx = len(rows)
            identifier = hashlib.sha256(f"{cfg['dataset']}:{cfg['seed']}:{u}:{v}".encode()).hexdigest()[:24]
            group = ("cn0" if not cns[i] else "cn1" if cns[i]==1 else "cn2+") + ("/K2+" if k >= 2 else "/K<2")
            rows.append(dict(dataset=cfg["dataset"], seed=cfg["seed"], epoch=epoch, edge_id_hash=identifier,
                             u=u, v=v, y_true=int(labels[idx]), base_logit=float(scores[idx]-cfg["eta"]*residual[i]),
                             new_logit=float(scores[idx]), cn_count=int(cns[i]), K=k,
                             mean_p=float(p[i, :k].mean()) if k else 0.,
                             mean_abs_delta=float(abs(delta[i, :k]).mean()) if k else 0.,
                             var_ind_norm=float(norms[i, 0]), var_dep_norm=float(norms[i, 1]),
                             var_joint_norm=float(norms[i, 2]), degree_u=int(deg[0,i]),
                             degree_v=int(deg[1,i]), group=group, split="valid"))
            # Deterministic hashing gives an approximately uniform sample within each group.
            if int(identifier[:8], 16) % 11 == 0:
                samples.extend(dict(edge_id_hash=identifier, k=int(nodes[i,j]), role=int(roles[i,j]),
                                    base_p=float(p[i,j]), delta=float(delta[i,j]), q_plus=float(q1[i,j]),
                                    q_minus=float(q2[i,j]), shuffled_delta=float(shuffle[i,j]),
                                    score_rank=j+1, known_vs_pred="predicted",
                                    embedding_projection_checksum=float(esum[i,j])) for j in range(k))
    csv_file(run/"per_edge_val.csv", rows)
    csv_file(run/"per_candidate_val_sample.csv", samples)
    subgroups = []
    for group in sorted(set(row["group"] for row in rows)):
        group_rows = [row for row in rows if row["group"] == group]
        y = np.array([row["y_true"] for row in group_rows])
        if len(np.unique(y)) == 2:
            metrics = link_metrics(np.array([row["new_logit"] for row in group_rows]), y)
            subgroups.append(dict(group=group, n=len(y), positives=int(y.sum()),
                                  auc=metrics["auc"], ap=metrics["ap"]))
    csv_file(run/"subgroup_metrics.csv", subgroups)


def checkpoint(run, name, models, opt, epoch, metrics):
    torch.save(dict(model=[m.state_dict() for m in models], optimizer=opt.state_dict(),
                    epoch=epoch, val=metrics, rng=dict(torch=torch.get_rng_state(),
                    cuda=torch.cuda.get_rng_state_all(), numpy=np.random.get_state(), python=random.getstate())),
               run/name)


def train(cfg, run, x, train_edges, valid):
    n = x.shape[0]
    full_graph = adjacency(train_edges, n)
    enc, base, head = build(cfg, x)
    models = (enc, base, head)
    mode = MODES[cfg["arm"]]
    has_recovery = cfg["arm"] in RECOVERY
    h = cfg["official"]
    opt = torch.optim.Adam([dict(params=enc.parameters(), lr=h["gnnlr"]),
                            dict(params=base.parameters(), lr=h["prelr"]),
                            dict(params=head.parameters(), lr=cfg["head_lr"])])
    base_parameters = sum(p.numel() for m in (enc, base) for p in m.parameters())
    model_parameters = base_parameters + (sum(p.numel() for p in head.parameters()) if cfg["arm"] != "B0" else 0)
    best = -math.inf
    elapsed_train = elapsed_val = 0.
    edges_scored = steps = 0
    link_epochs = cfg["burnin"] if cfg["arm"] == "B5" else cfg["epochs"]
    warm_start = has_recovery or cfg["arm"] == "B4"
    phases = [("warmup" if warm_start and i <= cfg["burnin"] else "link", i)
              for i in range(1, link_epochs+1)]
    if has_recovery:
        phases[cfg["burnin"]:cfg["burnin"]] = [("recovery", i) for i in range(1, cfg["pretrain"]+1)]
    for epoch, (phase, link_ep) in enumerate(phases, 1):
        start = time.perf_counter()
        schedule_seed = cfg["seed"]*100000 + link_ep + (20000 if phase == "recovery" else 0)
        seed_all(schedule_seed)
        enc.train(phase != "recovery")
        base.train(phase != "recovery")
        head.train()
        recover_this = has_recovery and phase in {"recovery", "link"}
        factor = cfg["backbone_lr_factor"] if warm_start and phase == "link" else 1.
        opt.param_groups[0]["lr"], opt.param_groups[1]["lr"] = h["gnnlr"]*factor, h["prelr"]*factor
        neg = negative_sampling(torch.stack(full_graph.coo()[:2]), n)
        perm = torch.randperm(len(train_edges), device=x.device)
        losses, recs = [], []
        # Upstream PermIterator drops incomplete batches during training.
        full = len(perm) // cfg["batch"] * cfg["batch"]
        if not full:
            raise ValueError("Training batch exceeds the number of train edges")
        for batch_id, ids in enumerate(perm[:full].split(cfg["batch"])):
            opt.zero_grad(set_to_none=True)
            visible = target_removed(train_edges, ids, n)
            pos, negatives = train_edges[ids], neg[:, ids].t()
            info = dict(epoch=epoch, batch=batch_id, phase=phase, seed=schedule_seed,
                        train_target_sha256=digest(pos), base_graph_sha256=digest(visible),
                        negative_sha256=digest(negatives))
            batch_mode = mode if phase == "link" else "off"
            link_loss = x.new_zeros(())
            if phase != "recovery":
                graph = adjacency(visible, n)
                emb = enc(x, graph)
                def score(edge):
                    if batch_mode == "off":
                        return base(emb, graph, edge.t()).flatten()
                    return head.score(base, emb, graph, edge.t(), batch_mode)[0]
                link_loss = F.softplus(-score(pos)).mean() + F.softplus(score(negatives)).mean()
                edges_scored += len(ids)*2
            joint_loss = reg = x.new_zeros(())
            if recover_this:
                mask_seed = schedule_seed*128 + batch_id + 2**28
                masked, hidden = hide_edges(visible, n, mask_seed, cfg["mask_rate"], cfg["mask_pattern"])
                assert_absent(masked, pos, n)
                graph = adjacency(masked, n)
                with torch.set_grad_enabled(phase != "recovery"):
                    emb = enc(x, graph)
                joint_loss, reg, rs = recovery(emb, graph, hidden, torch.cat((pos, negatives)), head, base)
                recs.append(rs)
                info.update(mask_seed=mask_seed, mask_graph_sha256=digest(masked), hidden_sha256=digest(hidden))
            loss = link_loss + (joint_loss if phase == "recovery" else cfg["lambda_joint"]*joint_loss) + cfg["lambda_reg"]*reg
            if not torch.isfinite(loss):
                raise FloatingPointError(f"Non-finite loss at {epoch}:{batch_id}")
            loss.backward()
            grad = torch.nn.utils.clip_grad_norm_(head.parameters(), 5.) if batch_mode != "off" or recover_this else x.new_zeros(())
            if not torch.isfinite(grad):
                raise FloatingPointError(f"Non-finite head gradient at {epoch}:{batch_id}")
            opt.step()
            steps += 1
            losses.append([loss.item(), link_loss.item(), joint_loss.item(), reg.item(), grad.item()])
            log(run/"graph_audit.jsonl", info)
        elapsed_train += time.perf_counter()-start
        tr = dict(zip(("loss","link_loss","joint_loss","delta_l2","head_grad"), np.mean(losses, axis=0).tolist()))
        if recs:
            rs = torch.cat(recs)
            tr.update(recovery_k_hist=torch.bincount(rs[:,0].long()).cpu().tolist(),
                      recovery_positive_hist=torch.bincount(rs[:,1].long()).cpu().tolist())
        log(run/"train.jsonl", dict(epoch=epoch, phase=phase, link_epoch=link_ep, **tr))
        metric, infer_time, *_ = evaluate(enc, base, head, x, full_graph, valid, batch_mode)
        elapsed_val += infer_time
        log(run/"val.jsonl", dict(epoch=epoch, phase=phase, seconds=infer_time, **metric))
        print(f"epoch={epoch} phase={phase} loss={tr['loss']:.5f} val={metric}", flush=True)
        eligible = (not warm_start or phase == "link" or
                    (cfg["arm"] == "B5" and epoch == len(phases)))
        if eligible and metric["hits100"] > best:
            best = metric["hits100"]
            checkpoint(run, f"best_epoch_{epoch:03d}.ckpt", models, opt, epoch, metric)
            best_epoch = epoch
    checkpoint(run, "last.ckpt", models, opt, epoch, metric)
    best_file = f"best_epoch_{best_epoch:03d}.ckpt"
    state = torch.load(run/best_file, map_location=x.device, weights_only=False)
    for m, weights in zip(models, state["model"]):
        m.load_state_dict(weights)
    _, inference_seconds, *_ = evaluate(enc, base, head, x, full_graph, valid, mode)
    val_output = evaluate(enc, base, head, x, full_graph, valid,
                          "baseline" if cfg["arm"] == "B0" else mode, dump=True)
    dump_edges(run, cfg, best_epoch, val_output)
    recovered = []
    with torch.no_grad():
        gen = torch.Generator(device=x.device).manual_seed(cfg["seed"]+900_000)
        chosen = torch.randperm(len(train_edges), generator=gen, device=x.device)[:min(cfg["batch"], len(train_edges))]
        visible = target_removed(train_edges, chosen, n)
        query = train_edges[chosen]
        # An independent mask seed for each mechanism; same query pairs for all arms.
        for i, pattern in enumerate(("independent","fixed","degree")):
            mask_seed = 91_000_000 + cfg["seed"]*10+i
            masked, hidden = hide_edges(visible, n, mask_seed, cfg["mask_rate"], pattern)
            assert_absent(masked, query, n)
            graph = adjacency(masked, n)
            _, _, stats = recovery(enc(x, graph), graph, hidden, query, head, base)
            log(run/"graph_audit.jsonl", dict(phase="mask_validation", pattern=pattern, mask_seed=mask_seed,
                                             base_graph_sha256=digest(visible), mask_graph_sha256=digest(masked),
                                             hidden_sha256=digest(hidden), train_target_sha256=digest(query)))
            if cfg["arm"] == "B0":
                stats[:, 2] = stats[:, 3]
                stats[:, 5] = 0.
            recovered.extend(summarize_recovery(stats, pattern, cfg["mask_rate"]))
    csv_file(run/"masked_recovery_summary.csv", recovered)
    timing = dict(train_seconds=elapsed_train, validation_seconds=elapsed_val, training_steps=steps,
                  train_link_edges=edges_scored, edges_per_second=edges_scored/elapsed_train,
                  selected_val_seconds=inference_seconds,
                  val_edges_per_second=(len(valid["edge"])+len(valid["edge_neg"]))/inference_seconds,
                  peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20 if x.is_cuda else 0,
                  parameters=model_parameters, base_parameters=base_parameters)
    write_json(run/"resource_profile.json", timing)
    write_json(run/"summary.json", dict(status="completed", best_checkpoint=best_file,
                                      best_epoch=best_epoch, val=state["val"], **timing))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", choices=OFFICIAL, default="Cora")
    p.add_argument("--arm", choices=MODES, default="B0")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--run", required=True, type=Path)
    p.add_argument("--epochs", type=int, default=100)
    p.add_argument("--dim", type=int, default=256)
    p.add_argument("--batch", type=int)
    p.add_argument("--k", type=int, default=16)
    p.add_argument("--eta", type=float, default=.1)
    p.add_argument("--head-lr", type=float, default=.002)
    p.add_argument("--lambda-joint", type=float, default=.2)
    p.add_argument("--lambda-reg", type=float, default=.001)
    p.add_argument("--burnin", type=int, default=5)
    p.add_argument("--pretrain", type=int, default=5)
    p.add_argument("--backbone-lr-factor", type=float, default=.25)
    p.add_argument("--mask-rate", type=float, default=.15)
    p.add_argument("--mask-pattern", choices=("independent","fixed","degree"), default="independent")
    p.add_argument("--identity-projection", action="store_true")
    p.add_argument("--test-lock", type=Path)
    a = p.parse_args()
    torch.set_num_threads(2)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    run = a.run
    if a.test_lock:
        cfg = json.loads((run/"config.json").read_text())
        frozen = json.loads(a.test_lock.read_text())["checkpoints"][str(run)]
        file = run/frozen["checkpoint"]
        if hashlib.sha256(file.read_bytes()).hexdigest() != frozen["sha256"]:
            raise RuntimeError("Checkpoint changed after test lock")
        if (run/"test_once.json").exists():
            raise FileExistsError("Locked test evaluation already completed")
        if json.loads((run/"metadata.json").read_text())["source_sha256"] != source_hashes():
            raise RuntimeError("Training source files changed before test")
        x, train_edges, valid, test, raw = load(cfg, device)
        provenance = dict(train=digest(train_edges), features=digest(x),
                          validation={k:digest(v) for k,v in valid.items()}, raw_planetoid=raw)
        if provenance != json.loads((run/"data_split_hashes.json").read_text()):
            raise RuntimeError("The dataset or split changed before test")
        models = build(cfg, x)
        state = torch.load(file, map_location=device, weights_only=False)
        for model, weights in zip(models, state["model"]):
            model.load_state_dict(weights)
        test = {k:v.to(device) for k,v in test.items()}
        assert_absent(train_edges, test["edge"], x.shape[0])
        result, seconds, *_ = evaluate(*models, x, adjacency(train_edges, x.shape[0]),
                                        test, MODES[cfg["arm"]])
        write_json(run/"test_once.json", dict(metrics=result, seconds=seconds, epoch=state["epoch"],
                                             test_sha256={k:digest(v) for k,v in test.items()}, **frozen))
        print(result, flush=True)
        return
    if a.k < 1 or (a.arm in RECOVERY and not (0 < a.burnin < a.epochs and a.pretrain > 0)):
        p.error("Require positive K and 0 < burnin < epochs with pretraining for recovery arms")
    cfg = {k:v for k,v in vars(a).items() if k not in ("run","test_lock")}
    cfg.update(official=OFFICIAL[a.dataset], batch=a.batch or OFFICIAL[a.dataset]["batch"],
               mode=MODES[a.arm], tlr=True, use_valedges_as_input=False,
               selection="earliest maximum validation Hits@100 after warmup/recovery",
               oracle_label_scope=DISCLAIMER)
    run.mkdir(parents=True, exist_ok=False)
    write_json(run/"config.json", cfg)
    x, train_edges, valid, _held_out, raw = load(cfg, device)
    del _held_out
    hashes = dict(train=digest(train_edges), features=digest(x), validation={k:digest(v) for k,v in valid.items()},
                  raw_planetoid=raw)
    write_json(run/"data_split_hashes.json", hashes)
    write_json(run/"metadata.json", dict(run_id=run.name, upstream=UPSTREAM, argv=sys.argv,
                                        torch=torch.__version__, pyg=torch_geometric.__version__, ogb=ogb.__version__,
                                        gpu=torch.cuda.get_device_name() if x.is_cuda else "CPU", source_sha256=source_hashes(),
                                        split_sizes=dict(train=len(train_edges), **{k:len(v) for k,v in valid.items()})))
    train(cfg, run, x, train_edges, valid)
    write_json(run/"manifest_sha256.json", {f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                                           for f in run.iterdir() if f.is_file()})


if __name__ == "__main__":
    main()
