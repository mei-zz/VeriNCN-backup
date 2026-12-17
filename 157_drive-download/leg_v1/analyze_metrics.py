"""Compare completed LEG-V1 validation runs on their matched candidate pools."""
import json
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from sklearn.metrics import average_precision_score, roc_auc_score


ROOT = Path("research/runs")
ARMS = (
    ("screen2_r1", "NCNC_continue", "NCNC 同预算续训"),
    ("screen2_r1", "v3", "原 v3 r1"),
    ("leg_v1", "anchored", "LEG 真实结构"),
    ("leg_v1", "independent", "LEG 独立更新"),
    ("leg_v1", "shuffled", "LEG 保持角色置乱"),
    ("leg_v1", "no_feedback", "LEG 取消侧别回写"),
)
METRICS = ("hits20", "hits50", "hits100", "auc", "ap")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]


def batch_hashes(run):
    keys = ("epoch", "batch", "link_epoch", "target_hash", "negative_hash", "graph_hash")
    return [tuple(row[k] for k in keys) for row in jsonl(run / "seed_and_neg_sampling_hashes.jsonl")]


def vector(table, field):
    return table[field].to_numpy()


def pool_metrics(scores, labels):
    neg, pos = scores[~labels], scores[labels]
    hits = [np.mean(pos > np.partition(neg, -k)[-k]) for k in (20, 50, 100)]
    return np.array([*hits, roc_auc_score(labels, scores), average_precision_score(labels, scores)])


def table(dataset, seed):
    paths = {arm: ROOT / batch / f"{dataset}_{arm}_s{seed}" for batch, arm, _ in ARMS}
    summary = {arm: read(run / "summary.json") for arm, run in paths.items()}
    reference = paths["anchored"]
    conf = read(reference / "config_resolved.yaml")
    for run in paths.values():
        other = read(run / "config_resolved.yaml")
        assert other["epochs"] == conf["epochs"] == 2
        assert other["base_checkpoint_sha256"] == conf["base_checkpoint_sha256"]
        assert read(run / "split_and_graph_hashes.json") == read(reference / "split_and_graph_hashes.json")
        assert batch_hashes(run) == batch_hashes(reference)
    data = {arm: pq.read_table(run / "per_edge_val.parquet") for arm, run in paths.items()}
    target = data["anchored"]
    y = vector(target, "label")
    for d in data.values():
        for key in ("u", "v", "label"):
            assert np.array_equal(vector(target, key), vector(d, key))
    scores = {arm: vector(d, "logit") for arm, d in data.items()}
    metrics = {arm: pool_metrics(s, y) for arm, s in scores.items()}
    for arm, m in metrics.items():
        np.testing.assert_allclose(m, [summary[arm]["val"][key] for key in METRICS], atol=1e-7)

    print(f"\n## {dataset} · seed {seed}\n")
    print(f"共同候选池为 {sum(y)} 个正例和 {sum(~y)} 个负例。匹配了 {len(batch_hashes(reference))} 个训练批次。")
    print("\n| 模型 | Hits@20 | Hits@50 | Hits@100 | ROC-AUC | AP | pAUC@1% | 训练秒 | 推理边/s | 峰值 MiB | 参数 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    base_report = Path("/home/collaborator/jsc_ncn_v2/runs/formal_40_v1")
    base_count = read(base_report / f"{dataset}_B0_s{seed}" / "summary.json")["parameters"]
    for _, arm, label in ARMS:
        s = summary[arm]
        count = base_count if arm == "NCNC_continue" else s["parameters"]
        pauc = roc_auc_score(y, scores[arm], max_fpr=0.01)
        print(f"| {label} | " + " | ".join(f"{x*100:.3f}" for x in metrics[arm]) +
              f" | {pauc*100:.3f} | {s['train_seconds']:.2f} | {s['val_edges_per_second']:.0f}"
              f" | {s['peak_allocated_mib']:.1f} | {count:,} |")

    print("\n真实结构臂的配对差以百分点计。新增和丢失是超过各自模型负例第 100 高分的正边数量。")
    print("\n| 真实结构减去 | ΔHits@20 | ΔHits@50 | ΔHits@100 | ΔAUC | ΔAP | 新增 / 丢失 Hits@100 正边 |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    hit = {arm: vector(d, "hit") for arm, d in data.items()}
    for _, arm, label in ARMS:
        if arm == "anchored":
            continue
        delta = metrics["anchored"] - metrics[arm]
        gained = (y & hit["anchored"] & ~hit[arm]).sum()
        lost = (y & ~hit["anchored"] & hit[arm]).sum()
        print(f"| {label} | " + " | ".join(f"{x*100:+.3f}" for x in delta) +
              f" | {gained} / {lost} |")

    diag = pq.read_table(reference / "joint_diagnostics.parquet")
    assert diag["edge_hash"].to_pylist() == target["edge_hash"].to_pylist()
    support = vector(diag, "leg_supported_count") > 0
    cn = vector(target, "cn")
    degree = vector(target, "degree")
    print("\n子组固定为真实结构臂逐边记录中的结构属性，各模型使用自己的全局负例阈值。")
    print("\n| 正边子组 | 数量 | NCNC 续训 | v3 r1 | LEG 真实 | LEG 独立 | LEG 置乱 | LEG 取消侧别回写 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for title, mask in (
        ("CN=0", cn==0), ("CN>0", cn>0), ("有可用结构消息", support),
        ("无可用结构消息", ~support), ("端点最大度≤5", degree<=5),
        ("端点最大度>5", degree>5),
    ):
        chosen = y & mask
        print(f"| {title} | {chosen.sum()} | " +
              " | ".join(f"{100*hit[arm][chosen].mean():.3f}" if chosen.any() else "—"
                         for _, arm, _ in ARMS) + " |")

    print("\n| 新模块诊断 | 目标边覆盖 | 候选腿覆盖 | 平均绝对 log-odds 修正 | 更新前 NLL（已校准） | 更新后 NLL | ΔNLL | 合成腿样本数 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for _, arm, label in ARMS[2:]:
        s = summary[arm]
        rows = jsonl(paths[arm] / "heldout_pair_nll.jsonl")
        n = sum(d["legs"] for d in rows)
        before = sum(d["legs"]*d["leg_nll_before"] for d in rows)/n
        after = sum(d["legs"]*d["leg_nll"] for d in rows)/n
        print(f"| {label} | {s['leg_edge_coverage']:.2%} | {s['leg_candidate_coverage']:.2%} | "
              f"{s['mean_abs_leg_logit_shift']:.6f} | {before:.8f} | {after:.8f} | {after-before:+.8f} | {n} |")
    print(f"\n置乱臂中 {summary['shuffled']['leg_reassigned_fraction']:.2%} 的受支持腿改变了消息对应。")


def main():
    print("# LEG-V1 多指标配对验证")
    print("\n8/8 项完成。所有结果来自验证集或训练图合成诊断。")
    print("Hits@K 是超越全局负例第 K 高分的正边比例。表中排序、AUC、AP 均乘以 100。")
    print("pAUC@1% 使用 scikit-learn 在 FPR≤1% 的标准化面积，是事后诊断。")
    print("NCNC 参数按实际启用的基础打分模型计。续训程序实例化的闲置头不计入。")
    print("遮蔽 NLL 以每个已支持缺失腿的计数加权。不同臂联合续训后候选集合可能略变，")
    print("因此 NLL 优先看每臂内更新前后变化。耗时与吞吐为实际记录，受到并行负载影响。")
    for dataset, seed in (("Cora", 1), ("Pubmed", 0)):
        table(dataset, seed)


if __name__ == "__main__":
    main()

