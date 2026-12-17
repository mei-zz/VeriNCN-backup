"""Assemble the immutable Stage 0 result from the fetched remote summary."""
import hashlib
import json
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[1]
PARTIAL = TASK / "CANDIDATE1_ABSORPTION_PARTIAL.json"
PROTOCOL = TASK / "CANDIDATE1_ABSORPTION_PROTOCOL.md"
EXECUTED_SCRIPT_SHA256 = "11a533b0c4c053fa5adc bca196a92df0f527966419fdd3cca017da8ed1643c14".replace(" ", "")
REMOTE_SOURCE_HASHES = {
    "HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py": "ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed",
    "HYPERGRAPH_RESEARCH/PBD_V30B/scripts/run30b.py": "0f2e5f5edcf8a6e20ac8c473e28359e6bae6718d63fdbed2c79a7be0927397f3",
    "HYPERGRAPH_RESEARCH/DA_NBR_V30A/scripts/run30.py": "5cc6401f402a97b4c836a3370333cfcff62bcaa97cd752cac4699bb99405e170",
    "HYPERGRAPH_RESEARCH/DA_NBR_V30A/scripts/precheck.py": "b6bfb6e41a55906fb97d0767a95697867bdfd1497fbb5efafd99e520edc42c8d",
    "HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py": "8a8e002c51891679b8cad2fc6f55de3342e93af39b0221ffa50d5ecc4072534d",
    "HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py": "b0c47242f77ba3156d6267a1503d6adc0ec323000b4c7f69f8e46fcfc9f901f2",
    "HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/scripts/benchmark173.py": "0a89c2028b6f374936c014cd681be58af5ba82af97db461fd360edf1dad5c770",
}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    partial = json.loads(PARTIAL.read_text(encoding="utf-8"))
    if partial.get("completed_datasets") != ["cora", "pubmed", "citeseer"]:
        raise SystemExit("STAGE0_DATASET_SET_INCOMPLETE")
    if any(x.get("population", {}).get("validation_or_test_arrays_loaded") is not False or
           x.get("population", {}).get("candidate_labels_loaded") is not False
           for x in partial["datasets"].values()):
        raise SystemExit("DATA_BOUNDARY_FAILURE")
    source_audit = {}
    for rel, expected_remote in REMOTE_SOURCE_HASHES.items():
        actual_local = sha(ROOT / Path(rel))
        if actual_local != expected_remote:
            raise SystemExit("LOCAL_REMOTE_SOURCE_MISMATCH:" + rel)
        source_audit[rel] = {
            "local_sha256": actual_local,
            "remote_sha256": expected_remote,
            "match": True,
        }
    protocol_hash = sha(PROTOCOL)
    if protocol_hash != "3ded663da0910525fed60e990b3b3fb4ba50ae803c43f46f1eb83b979acd86b9":
        raise SystemExit("PROTOCOL_HASH_CHANGED")
    result = {
        "state": "COMPLETE_DIAGNOSTIC",
        "task": "AUTONOMOUS_I3_FINAL_SEARCH_CANDIDATE1_STAGE0",
        "workspace": "DCDLP-main",
        "candidate": "R/G/P expert-logit pairwise products",
        "stage": "label-blind, inference-only absorption audit",
        "execution": {
            "remote_path": "/home/ubuntu/DCDLP-main",
            "conda_environment": "mei_env",
            "device": "Tesla V100-PCIE-16GB",
            "torch": "2.8.0+cu128 (preflight verified)",
            "new_training": False,
            "validation_opened": False,
            "test_opened": False,
            "labels_loaded": False,
            "executed_script_sha256": EXECUTED_SCRIPT_SHA256,
            "current_corrected_script_sha256": sha(TASK / "run_candidate1_absorption.py"),
            "protocol_sha256": protocol_hash,
            "source_sha256_local_remote": source_audit,
            "retrieval_note": "All three dataset summaries were atomically persisted remotely. The original runner completed feature analysis but exited during final source-manifest assembly because it named a local-only copied sprint01.py path. The fetched summaries are complete; the corrected source path is recorded in the current runner.",
            "attempt_1": "SSH channel timed out; remote process later stopped before writing a complete summary.",
            "attempt_2": "Cora, PubMed and CiteSeer diagnostics completed and were persisted; final JSON assembly hit the obsolete sprint01.py path. No model/data artifacts were changed.",
            "result_summary_sha256": sha(PARTIAL),
        },
        "interpretation_limit": "The checkpoint was trained on the same training graph. The diagnostic loaded no labels and computes no predictive metric, but it is in-sample representation geometry; the ridge residual is a proxy, not conditional independence or evidence of label relevance.",
        "datasets": partial["datasets"],
    }
    final_path = TASK / "CANDIDATE1_ABSORPTION_RESULTS.json"
    tmp = final_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(final_path)

    rows = []
    for ds, x in result["datasets"].items():
        for pair, stats in x["products"].items():
            absorb = stats["oof_absorption"]
            rows.append(
                f"| {ds} | {pair} | {x['population']['unique_candidates']:,} | {stats['std']:.4f} | "
                f"{stats['unique_fraction_1e-6']:.4f} | {stats['correlation_with_M3_score']:.3f} | "
                f"{absorb['oof_r2']:.4f} | {100*absorb['oof_residual_mse_over_target_variance']:.3f}% |"
            )
    table = "\n".join(rows)
    report = f"""# Candidate 1 — Stage 0 absorption result

**State:** COMPLETE_DIAGNOSTIC  
**Candidate:** pairwise products of frozen DSR R/G/P scalar expert logits  
**Training:** none  
**Validation/test access:** none  
**Workspace:** DCDLP-main

## Definition

For each expert logit, use train-candidate-only standardization and (z_k=\\tanh((r_k-\\mu_k)/\\sigma_k)). The three fixed candidate features are (z_Rz_G, z_Rz_P, z_Gz_P). The proposed extension would add a learned three-coefficient residual over these terms.

## Results

The table reports the product standard deviation, fraction of distinct rounded-to-1e-6 values, correlation with the frozen M3 score, out-of-fold R² from a fixed degree-2 ridge surrogate using the six router-context coordinates plus M3 score, and residual MSE as a fraction of product variance.

| Dataset | Product | Unique candidates | Product SD | Distinct fraction | Corr. with M3 | OOF R² | Residual variance proxy |
|---|---|---:|---:|---:|---:|---:|---:|
{table}

Every product exceeded absolute magnitude 1e-3 on 100% of candidates. Endpoint-swap maximum absolute error was exactly 0 for all three router weights and expert outputs in every dataset. The full candidate counts were Cora 427,269; PubMed 3,769,133; CiteSeer 377,857.

## Scientific interpretation

The products are nonconstant and mathematically enlarge the fixed additive DSR function class. The independent theory review supplies an exact score-fiber witness for that algebraic distinction. On the observed in-sample candidate populations, however, the fixed degree-2 surrogate predicts 97.17%–99.87% of product variance; only 0.135%–2.826% remains as out-of-fold residual MSE. Several products also have low rounded distinct-value coverage. This is not a formal conditional-independence result: it only evaluates this specified surrogate and this training-visible population.

The closest mathematical family is already-standard second-order/polynomial interaction decoding, including factorization-machine interactions. The project also contains a learned bilinear interaction between degree and common-neighbor branches. Therefore the current candidate has high prior-art overlap and no evidence that its small residual geometry is label-relevant. No Phase 1 training is justified as an Innovation 3 claim from this screen. The candidate remains an unvalidated decoder ablation idea, not a discovered innovation.

## Scope and limitations

- Checkpoints are the fixed seed-0, five-epoch B6/A6 models. No validation score, label, or test artifact was loaded.
- The candidate set consists only of unique training-feature-cache keys. The frozen checkpoint was trained on that graph, so this is in-sample geometry.
- OOF splits hash candidate keys, and each fold fits its own scaler and ridge coefficients. The score is a representation-absorption probe, not blind confirmation.
- No predictive metrics, capacity-matched training controls, replication, or independent confirmation exist for this candidate.
- Stage 0 used frozen train-only cache files read-only. All new code, logs, and reports remain within `AUTONOMOUS_I3_FINAL_SEARCH/`.

## Provenance

See [protocol](CANDIDATE1_ABSORPTION_PROTOCOL.md), [raw structured results](CANDIDATE1_ABSORPTION_RESULTS.json), the fetched remote attempt logs, and the local/remote source hash table embedded in the JSON. The initial package-finalization error was a stale source-copy path after all dataset results had already been persisted; it did not affect the computations.
"""
    (TASK / "CANDIDATE1_STAGE0_FINAL.md").write_text(report, encoding="utf-8")
    print("ASSEMBLED", final_path.name, "and CANDIDATE1_STAGE0_FINAL.md")


if __name__ == "__main__":
    main()
