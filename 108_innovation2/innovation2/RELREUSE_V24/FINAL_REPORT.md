# V24 shared relation mechanism dissection

FINAL_STATUS: None
REASON: Evidence only, awaiting user classification as explicitly requested: algebraic equivalence passes but mapped float32 training trajectories differ, no structural mechanism survives, and generic capacity does not explain both datasets. No scientific status added to the original list.
SURVIVING_STRUCTURE: NONE

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|
| cora | SHARED_vs_RAW | 0.004218121534 | 2/3 | 0.005441052399 |
| cora | SUM_vs_SHARED | -9.199379623e-05 | 1/3 | 0 |
| cora | COLLAPSED_vs_SHARED | -0.003888477462 | 1/3 | -0.003384363841 |
| cora | DECWIDE_vs_SHARED | -0.001075786011 | 1/3 | 0.000347352433 |
| cora | TWO_vs_SHARED | -0.015052257 | 1/3 | -0.01387094002 |
| cora | TWO_vs_DECWIDE | -0.01397647098 | 1/3 | -0.01421829246 |
| cora | TWO_vs_RAW | -0.01083413546 | 1/3 | -0.008429887624 |
| cora | TWO_vs_TIED | -0.001864119487 | 0/3 | 9.153640332e-05 |
| cora | DEPTH_vs_SHARED | -0.01610145814 | 0/3 | -0.002811132326 |
| cora | DEPTH_vs_DECWIDE | -0.01502567213 | 0/3 | -0.003158484759 |
| cora | DEPTH_vs_RAW | -0.01188333661 | 0/3 | 0.002629920073 |
| cora | DEPTH_vs_NOREUSE | -0.002801321788 | 1/3 | -0.003570896763 |
| pubmed | SHARED_vs_RAW | 0.001814125408 | 2/3 | 0.001344639533 |
| pubmed | SUM_vs_SHARED | -0.002091999884 | 1/3 | -0.000363693166 |
| pubmed | COLLAPSED_vs_SHARED | -0.001754351356 | 0/3 | -0.000806609155 |
| pubmed | DECWIDE_vs_SHARED | -0.01064459161 | 0/3 | -0.001934409854 |
| pubmed | TWO_vs_SHARED | -0.009154494106 | 0/3 | -0.003430713223 |
| pubmed | TWO_vs_DECWIDE | 0.001490097504 | 2/3 | -0.001496303369 |
| pubmed | TWO_vs_RAW | -0.007340368698 | 0/3 | -0.00208607369 |
| pubmed | TWO_vs_TIED | 0.001996023594 | 3/3 | -0.0001008180047 |
| pubmed | DEPTH_vs_SHARED | -0.006568587721 | 0/3 | 0.0004066781594 |
| pubmed | DEPTH_vs_DECWIDE | 0.00407600389 | 2/3 | 0.002341088013 |
| pubmed | DEPTH_vs_RAW | -0.004754462312 | 0/3 | 0.001751317692 |
| pubmed | DEPTH_vs_NOREUSE | 0.004856509233 | 2/3 | 0.002859543518 |

## Source and exact algebra

# V24 mandatory decoder source audit

DECODER_CLASS: CLASS_A_LINEAR_COLLAPSIBLE

Audit completed BEFORE implementation of V24 variants.

Canonical source: `CHRI_V18/scripts/chri_features.py`, `RelationPredictor`; deterministic pooling in `CHRI_V18_1R/scripts/deterministic_aggregation.py`. Historical shared duplicate: `MERI_V22/scripts/meri22.py`, `MERIPredictor.__init__/forward` arm DUP.

1. R_RAW is a batch-by32 tensor: mean16 and max16 of full/full relation tokens, using canonical target masking and deterministic segment reductions. Empty incident-pair sets yield zeros.
2. Z is batch-by321: normalized frozen B257, endpoint-u pooled32 and endpoint-v pooled32. RAW concatenates [Z,R] into353. No R-specific normalization occurs.
3. RAW decoder graph: concat[Z,R] -> Linear(353,64,bias=True) -> ReLU -> Linear(64,32,bias=True) -> ReLU -> Linear(32,1,bias=True). Add frozen NCNC logit B[:,0] outside the decoder. Final linear weight/bias initially zero. No dropout, LayerNorm, BatchNorm, branch projection, gates or other stateful decoder operations. Hyperedge and relation pooling occur BEFORE this decoder.
4. Historical shared duplicate computes the SAME FF tokens through the SAME phi. DUP's second mean/max pool reproduces R exactly under the current verified context validity policy (all extant contexts valid; missing interactions yield zero). Decoder input is literally [Z,R,R],385 dimensions. First Linear(385,64) merges both R slots BEFORE its ReLU; remaining layers are identical to RAW.
5-6. Both R copies are identical input tensors with no separate normalization, activation, dropout, projection or bias. Their independent first-layer COLUMN BLOCKS have different weights, but the weighted contributions are summed into ONE preactivation and ONE shared bias before the first ReLU.
7. There is no branch-specific nonlinear/stateful divergence. Different linear weighted contributions merge before the first nonlinearity. The single shared ReLU sees only their sum.
8-9. Added parameters are solely32*64=2,048 first-layer decoder weights (second R slot), no additional biases. Encoder1,616 + relation2,096 + shared decoder26,817 =30,529. RAW has28,481.
10. Algebraic collapse is exact over real arithmetic: [W_Z,W_1,W_2][Z,R,R]+b = W_Z Z+(W_1+W_2)R+b. Thus duplicated slots do not enlarge the decoder's effective function family. Floating GEMM summation order can differ when evaluating the collapsed expression; test numerical equivalence separately from bit-identical training trajectories.

Historical files, features and definitions remain unchanged. Test is sealed.

# Exact source-specific equivalence

Let tail(t)=Linear32to1(ReLU(Linear64to32(ReLU(t)))) and B0 be the frozen baseline logit. Historical shared duplicate is:

score = B0 + tail(W_Z Z + W_1 R + W_2 R + b).

SUM-PARAM is:

score = B0 + tail(W_Z Z + (W_a+W_b)R + b), with W_a=W_1 and W_b=W_2.

COLLAPSED replaces the two blocks with W=W_1+W_2, giving the same initial function and effective function family with2,048 fewer parameters. No nonlinearity/stateful operation intervenes before merging; first non-collapsible operation is the single ReLU after the combined preactivation, applied identically in all mapped models.

With the same Adam hyperparameters, zero weight decay and mapped per-element moment states, SUM-PARAM and SHARED-DUP have the same real-arithmetic gradients and optimizer dynamics. Each redundant block receives the SAME gradient. COLLAPSED's ONE parameter receives that gradient once; its Adam step is not the sum of two independent Adam steps. It therefore need not follow the same optimization dynamics even though its function family and initial function match.

Implementation must form W_eff=W_a+W_b and consume R once, rather than disguising [R,R] concatenation. Separate matmul/summed-weight GEMM versus concatenated-input GEMM can change floating summation order in float32. The mapped ten-step test will report logit/loss/gradient/effective-weight/moment discrepancies with explicit tolerances. Full-run hash equality is a distinct, stronger observation and will NEVER be inferred merely from algebraic equivalence or close metrics.


## Equivalence, historical reproduction and determinism

{
  "state": "PASS",
  "tests": [
    {
      "dtype": "torch.float64",
      "tolerance_abs_relative": 1e-09,
      "pass": true,
      "steps": [
        {
          "step": 0,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true
          },
          "logit_max_error": 2.0816681711721685e-17,
          "loss_error": 0.0,
          "gradient_max_error": 2.168404344971009e-19,
          "effective_sum_max_error": 0.0,
          "Adam_moment_max_error": 0.0,
          "logits_bit_identical": false,
          "all_gradient_max_error": 4.7704895589362195e-18,
          "all_mapped_parameter_max_error": 0.0
        },
        {
          "step": 1,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 5.204170427930421e-17,
          "loss_error": 0.0,
          "gradient_max_error": 2.168404344971009e-19,
          "effective_sum_max_error": 1.3877787807814457e-17,
          "Adam_moment_max_error": 4.87890977618477e-19,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.0408340855860843e-17,
          "all_mapped_parameter_max_error": 7.832276494035284e-16
        },
        {
          "step": 2,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 5.551115123125783e-17,
          "loss_error": 0.0,
          "gradient_max_error": 5.692061405548898e-19,
          "effective_sum_max_error": 1.3877787807814457e-17,
          "Adam_moment_max_error": 1.4094628242311558e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.3877787807814457e-17,
          "all_mapped_parameter_max_error": 7.832276494035284e-16
        },
        {
          "step": 3,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 5.551115123125783e-17,
          "loss_error": 0.0,
          "gradient_max_error": 8.673617379884035e-19,
          "effective_sum_max_error": 2.7755575615628914e-17,
          "Adam_moment_max_error": 1.734723475976807e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.3877787807814457e-17,
          "all_mapped_parameter_max_error": 7.832276494035284e-16
        },
        {
          "step": 4,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 9.71445146547012e-17,
          "loss_error": 0.0,
          "gradient_max_error": 8.673617379884035e-19,
          "effective_sum_max_error": 2.7755575615628914e-17,
          "Adam_moment_max_error": 2.6020852139652106e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.0408340855860843e-17,
          "all_mapped_parameter_max_error": 7.834444898380255e-16
        },
        {
          "step": 5,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 1.1102230246251565e-16,
          "loss_error": 0.0,
          "gradient_max_error": 8.673617379884035e-19,
          "effective_sum_max_error": 2.7755575615628914e-17,
          "Adam_moment_max_error": 2.168404344971009e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.3877787807814457e-17,
          "all_mapped_parameter_max_error": 7.843118515760139e-16
        },
        {
          "step": 6,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 1.1102230246251565e-16,
          "loss_error": 0.0,
          "gradient_max_error": 1.0842021724855044e-18,
          "effective_sum_max_error": 2.7755575615628914e-17,
          "Adam_moment_max_error": 3.469446951953614e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 2.7755575615628914e-17,
          "all_mapped_parameter_max_error": 7.853960537484994e-16
        },
        {
          "step": 7,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 1.1102230246251565e-16,
          "loss_error": 0.0,
          "gradient_max_error": 1.3010426069826053e-18,
          "effective_sum_max_error": 2.992397996059992e-17,
          "Adam_moment_max_error": 3.469446951953614e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.5612511283791264e-17,
          "all_mapped_parameter_max_error": 7.86697096355482e-16
        },
        {
          "step": 8,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 2.220446049250313e-16,
          "loss_error": 1.1102230246251565e-16,
          "gradient_max_error": 1.0842021724855044e-18,
          "effective_sum_max_error": 4.0766001685454967e-17,
          "Adam_moment_max_error": 3.469446951953614e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 2.0816681711721685e-17,
          "all_mapped_parameter_max_error": 7.884318198314588e-16
        },
        {
          "step": 9,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 2.220446049250313e-16,
          "loss_error": 0.0,
          "gradient_max_error": 1.0842021724855044e-18,
          "effective_sum_max_error": 4.2500725161431774e-17,
          "Adam_moment_max_error": 3.469446951953614e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.3877787807814457e-17,
          "all_mapped_parameter_max_error": 7.899497028729385e-16
        },
        {
          "step": 10,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 2.220446049250313e-16,
          "loss_error": 0.0,
          "gradient_max_error": 1.5178830414797062e-18,
          "effective_sum_max_error": 5.2909066017292616e-17,
          "Adam_moment_max_error": 6.938893903907228e-18,
          "logits_bit_identical": false,
          "all_gradient_max_error": 2.7755575615628914e-17,
          "all_mapped_parameter_max_error": 7.921181072179095e-16
        }
      ]
    },
    {
      "dtype": "torch.float32",
      "tolerance_abs_relative": 0.0001,
      "pass": true,
      "steps": [
        {
          "step": 0,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true
          },
          "logit_max_error": 1.4901161193847656e-08,
          "loss_error": 0.0,
          "gradient_max_error": 0.0,
          "effective_sum_max_error": 3.725290298461914e-09,
          "Adam_moment_max_error": 0.0,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.862645149230957e-09,
          "all_mapped_parameter_max_error": 0.0
        },
        {
          "step": 1,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 1.4901161193847656e-08,
          "loss_error": 0.0,
          "gradient_max_error": 1.1641532182693481e-10,
          "effective_sum_max_error": 3.725290298461914e-09,
          "Adam_moment_max_error": 1.7462298274040222e-10,
          "logits_bit_identical": false,
          "all_gradient_max_error": 2.0954757928848267e-09,
          "all_mapped_parameter_max_error": 7.450580596923828e-09
        },
        {
          "step": 2,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 2.2351741790771484e-08,
          "loss_error": 0.0,
          "gradient_max_error": 2.3283064365386963e-10,
          "effective_sum_max_error": 1.4901161193847656e-08,
          "Adam_moment_max_error": 2.9103830456733704e-10,
          "logits_bit_identical": false,
          "all_gradient_max_error": 3.725290298461914e-09,
          "all_mapped_parameter_max_error": 1.4901161193847656e-08
        },
        {
          "step": 3,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 2.9802322387695312e-08,
          "loss_error": 0.0,
          "gradient_max_error": 3.4924596548080444e-10,
          "effective_sum_max_error": 1.4901161193847656e-08,
          "Adam_moment_max_error": 9.313225746154785e-10,
          "logits_bit_identical": false,
          "all_gradient_max_error": 3.725290298461914e-09,
          "all_mapped_parameter_max_error": 1.862645149230957e-08
        },
        {
          "step": 4,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 3.725290298461914e-08,
          "loss_error": 0.0,
          "gradient_max_error": 3.4924596548080444e-10,
          "effective_sum_max_error": 1.4901161193847656e-08,
          "Adam_moment_max_error": 4.656612873077393e-10,
          "logits_bit_identical": false,
          "all_gradient_max_error": 3.725290298461914e-09,
          "all_mapped_parameter_max_error": 2.2351741790771484e-08
        },
        {
          "step": 5,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 4.470348358154297e-08,
          "loss_error": 0.0,
          "gradient_max_error": 5.820766091346741e-10,
          "effective_sum_max_error": 1.4901161193847656e-08,
          "Adam_moment_max_error": 9.313225746154785e-10,
          "logits_bit_identical": false,
          "all_gradient_max_error": 7.450580596923828e-09,
          "all_mapped_parameter_max_error": 2.2351741790771484e-08
        },
        {
          "step": 6,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 5.960464477539063e-08,
          "loss_error": 0.0,
          "gradient_max_error": 4.0745362639427185e-10,
          "effective_sum_max_error": 1.4901161193847656e-08,
          "Adam_moment_max_error": 9.313225746154785e-10,
          "logits_bit_identical": false,
          "all_gradient_max_error": 7.450580596923828e-09,
          "all_mapped_parameter_max_error": 2.60770320892334e-08
        },
        {
          "step": 7,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 5.960464477539063e-08,
          "loss_error": 0.0,
          "gradient_max_error": 4.656612873077393e-10,
          "effective_sum_max_error": 1.862645149230957e-08,
          "Adam_moment_max_error": 1.862645149230957e-09,
          "logits_bit_identical": false,
          "all_gradient_max_error": 7.450580596923828e-09,
          "all_mapped_parameter_max_error": 2.9802322387695312e-08
        },
        {
          "step": 8,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 8.940696716308594e-08,
          "loss_error": 5.960464477539063e-08,
          "gradient_max_error": 4.656612873077393e-10,
          "effective_sum_max_error": 1.4901161193847656e-08,
          "Adam_moment_max_error": 1.862645149230957e-09,
          "logits_bit_identical": false,
          "all_gradient_max_error": 7.450580596923828e-09,
          "all_mapped_parameter_max_error": 3.3527612686157227e-08
        },
        {
          "step": 9,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 5.960464477539063e-08,
          "loss_error": 0.0,
          "gradient_max_error": 6.402842700481415e-10,
          "effective_sum_max_error": 2.2351741790771484e-08,
          "Adam_moment_max_error": 1.862645149230957e-09,
          "logits_bit_identical": false,
          "all_gradient_max_error": 7.450580596923828e-09,
          "all_mapped_parameter_max_error": 3.725290298461914e-08
        },
        {
          "step": 10,
          "pass": true,
          "checks": {
            "preactivation": true,
            "logits": true,
            "loss": true,
            "mapped_gradient": true,
            "effective_sum": true,
            "all_gradients": true,
            "all_mapped_parameters": true,
            "exp_avg": true,
            "exp_avg_sq": true
          },
          "logit_max_error": 1.1920928955078125e-07,
          "loss_error": 0.0,
          "gradient_max_error": 6.984919309616089e-10,
          "effective_sum_max_error": 2.2351741790771484e-08,
          "Adam_moment_max_error": 3.725290298461914e-09,
          "logits_bit_identical": false,
          "all_gradient_max_error": 1.4901161193847656e-08,
          "all_mapped_parameter_max_error": 4.0978193283081055e-08
        }
      ]
    }
  ],
  "mapped_batch": "canonical frozen initialization Z/R,128 epoch1 training candidates",
  "nondegenerate_head": "test-only identical linear ramp; training retains canonical zero head",
  "optimizer": "Adam canonical LR, weight_decay0, each tensor element has own moments; mapped state slices compared",
  "real_arithmetic_equivalence": true,
  "float32_bit_identity_required_between_formulations": false,
  "duplicate_within_same_method_bit_identity_required": true
}
{
  "state": "PASS",
  "datasets": [
    {
      "dataset": "cora",
      "seed": 0,
      "pass": true,
      "checks": {
        "state_tensor_hash": true,
        "validation_score_hash": true,
        "trajectory_hash": true,
        "validation_metrics": true,
        "history": true,
        "initialization": true,
        "cached_training_trace": true,
        "parameters": true
      },
      "state_sha256": "07b189956a2e03d80265b79241ff9ceb50d21018c206798c884e2089d716c528",
      "historical_state_sha256": "07b189956a2e03d80265b79241ff9ceb50d21018c206798c884e2089d716c528",
      "checkpoint_file_hashes": [
        "c687a1a5876d7b032d7da5605859d6491a5055554b8438fd89a9c6836316e6d5",
        "c687a1a5876d7b032d7da5605859d6491a5055554b8438fd89a9c6836316e6d5"
      ],
      "phase_metadata_same": true,
      "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
    },
    {
      "dataset": "cora",
      "seed": 1,
      "pass": true,
      "checks": {
        "state_tensor_hash": true,
        "validation_score_hash": true,
        "trajectory_hash": true,
        "validation_metrics": true,
        "history": true,
        "initialization": true,
        "cached_training_trace": true,
        "parameters": true
      },
      "state_sha256": "bcee6d8ebbe805c040c55739abcccafb072052b049246954fcfb436e48b3ca8d",
      "historical_state_sha256": "bcee6d8ebbe805c040c55739abcccafb072052b049246954fcfb436e48b3ca8d",
      "checkpoint_file_hashes": [
        "c115ce7ba9a58549e1fd0316e44e755e84adfdcc5f86f3745578ab7f97d8e7e6",
        "c115ce7ba9a58549e1fd0316e44e755e84adfdcc5f86f3745578ab7f97d8e7e6"
      ],
      "phase_metadata_same": true,
      "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
    },
    {
      "dataset": "cora",
      "seed": 2,
      "pass": true,
      "checks": {
        "state_tensor_hash": true,
        "validation_score_hash": true,
        "trajectory_hash": true,
        "validation_metrics": true,
        "history": true,
        "initialization": true,
        "cached_training_trace": true,
        "parameters": true
      },
      "state_sha256": "5353a246a0fa508f96e672752f65b33a8b1837bd4e65feaeff990e9309c66ae0",
      "historical_state_sha256": "5353a246a0fa508f96e672752f65b33a8b1837bd4e65feaeff990e9309c66ae0",
      "checkpoint_file_hashes": [
        "2e35a7f5c0097f0dc74509c53bec0be75aea37079deae27f6ebb5a8ddb8b79d3",
        "2e35a7f5c0097f0dc74509c53bec0be75aea37079deae27f6ebb5a8ddb8b79d3"
      ],
      "phase_metadata_same": true,
      "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
    },
    {
      "dataset": "pubmed",
      "seed": 0,
      "pass": true,
      "checks": {
        "state_tensor_hash": true,
        "validation_score_hash": true,
        "trajectory_hash": true,
        "validation_metrics": true,
        "history": true,
        "initialization": true,
        "cached_training_trace": true,
        "parameters": true
      },
      "state_sha256": "656fcdf986162817d6ff82058a0754d531cb51277b00a465df796d1569a81c66",
      "historical_state_sha256": "656fcdf986162817d6ff82058a0754d531cb51277b00a465df796d1569a81c66",
      "checkpoint_file_hashes": [
        "e16d0f0f274a666fa0a170608ebfbe8088335b4fb91bba7301e6a1ffb2c14a5e",
        "9d4488ec89f77bbebe45728f6030027a469f172313481737f28ed3e8815bcd8c"
      ],
      "phase_metadata_same": false,
      "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
    },
    {
      "dataset": "pubmed",
      "seed": 1,
      "pass": true,
      "checks": {
        "state_tensor_hash": true,
        "validation_score_hash": true,
        "trajectory_hash": true,
        "validation_metrics": true,
        "history": true,
        "initialization": true,
        "cached_training_trace": true,
        "parameters": true
      },
      "state_sha256": "37a52bb6a6aa7710e27f53c351055407a7e36da7497c88d544636df2c8815708",
      "historical_state_sha256": "37a52bb6a6aa7710e27f53c351055407a7e36da7497c88d544636df2c8815708",
      "checkpoint_file_hashes": [
        "760ba5b2618f826daa08ef63b04caf73800955b91dd013294d3a14f7769a97c6",
        "760ba5b2618f826daa08ef63b04caf73800955b91dd013294d3a14f7769a97c6"
      ],
      "phase_metadata_same": true,
      "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
    },
    {
      "dataset": "pubmed",
      "seed": 2,
      "pass": true,
      "checks": {
        "state_tensor_hash": true,
        "validation_score_hash": true,
        "trajectory_hash": true,
        "validation_metrics": true,
        "history": true,
        "initialization": true,
        "cached_training_trace": true,
        "parameters": true
      },
      "state_sha256": "fe0469bcaaa26b15e90b9fb49b0915d22e197052aedd021f2e44eea6ad0b02d9",
      "historical_state_sha256": "fe0469bcaaa26b15e90b9fb49b0915d22e197052aedd021f2e44eea6ad0b02d9",
      "checkpoint_file_hashes": [
        "5bb3f06a5098cce30d43c7c813c8e4cb330e7d5a4d4a5fc0242379802428f8fd",
        "5bb3f06a5098cce30d43c7c813c8e4cb330e7d5a4d4a5fc0242379802428f8fd"
      ],
      "phase_metadata_same": true,
      "metadata_note": "Different phase labels change archive bytes; state/score/trajectory hashes are exact required historical identity."
    }
  ]
}
{
  "state": "PASS",
  "pairs": [
    {
      "arm": "SHARED",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      },
      "hashes": {
        "checkpoint_sha256": [
          "e16d0f0f274a666fa0a170608ebfbe8088335b4fb91bba7301e6a1ffb2c14a5e",
          "e16d0f0f274a666fa0a170608ebfbe8088335b4fb91bba7301e6a1ffb2c14a5e"
        ],
        "score_vector_sha256": [
          "72e808cf44a325f5635eb7e22fc08cad0093cab8301ffca0766fadd412eba8a4",
          "72e808cf44a325f5635eb7e22fc08cad0093cab8301ffca0766fadd412eba8a4"
        ],
        "training_trajectory_sha256": [
          "7efd94d300efdce321ef41f48b5144c551dec25823137ce286d808da843e2d02",
          "7efd94d300efdce321ef41f48b5144c551dec25823137ce286d808da843e2d02"
        ]
      }
    },
    {
      "arm": "SUM",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      },
      "hashes": {
        "checkpoint_sha256": [
          "e70373f99a90d647b6b0cbae9f3982088b68ee41abb34a8c9650d18d1cbd6567",
          "e70373f99a90d647b6b0cbae9f3982088b68ee41abb34a8c9650d18d1cbd6567"
        ],
        "score_vector_sha256": [
          "92292e22224b992621bb2bddb87a1cd7b0bedebef78f8adac08156efd102a1a0",
          "92292e22224b992621bb2bddb87a1cd7b0bedebef78f8adac08156efd102a1a0"
        ],
        "training_trajectory_sha256": [
          "22c611834f0b976eb7ab80f71a1d5b58fdd8f9fdc3a5a0962f0e6249d1b610ba",
          "22c611834f0b976eb7ab80f71a1d5b58fdd8f9fdc3a5a0962f0e6249d1b610ba"
        ]
      }
    },
    {
      "arm": "TWO",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      },
      "hashes": {
        "checkpoint_sha256": [
          "add768ff77386607556ccc4f0ebca64f6c262be0911cdb68f23d89c39134657e",
          "add768ff77386607556ccc4f0ebca64f6c262be0911cdb68f23d89c39134657e"
        ],
        "score_vector_sha256": [
          "5b0e0429f730b63b71f09434ee0c4bffa4b2681c59b707f17c1db5ea08eb1e0f",
          "5b0e0429f730b63b71f09434ee0c4bffa4b2681c59b707f17c1db5ea08eb1e0f"
        ],
        "training_trajectory_sha256": [
          "334bdfe4ba9cdbfb788f4fa7fa95ec532fd88d4a4685746d261d3159f35416d5",
          "334bdfe4ba9cdbfb788f4fa7fa95ec532fd88d4a4685746d261d3159f35416d5"
        ]
      }
    },
    {
      "arm": "DEPTH",
      "pass": true,
      "checks": {
        "checkpoint_sha256": true,
        "score_vector_sha256": true,
        "training_trajectory_sha256": true,
        "history": true,
        "training_trace": true
      },
      "hashes": {
        "checkpoint_sha256": [
          "ce8843326fb4352cff2ab1a31d755efc3a451e3b9f20ef773342b91357d0cd1b",
          "ce8843326fb4352cff2ab1a31d755efc3a451e3b9f20ef773342b91357d0cd1b"
        ],
        "score_vector_sha256": [
          "b5eb3650f3b503d7a0a8b0dca7fec0d664d5a602e157a09eff596e9f67e3ea59",
          "b5eb3650f3b503d7a0a8b0dca7fec0d664d5a602e157a09eff596e9f67e3ea59"
        ],
        "training_trajectory_sha256": [
          "fd88cdd47c9755a8b061e9f717c49226801ca626fb082fef1458835aee740789",
          "fd88cdd47c9755a8b061e9f717c49226801ca626fb082fef1458835aee740789"
        ]
      }
    }
  ],
  "canonical_caches_negatives_candidates_unchanged": true,
  "test_opened": false
}

## Complete validation metrics

{
  "cora": {
    "Z": {
      "ce": {
        "mean": 0.3464058238446466,
        "median": 0.3719628856389891,
        "std": 0.06973737196407541,
        "wins": 3,
        "per_seed": [
          0.3997591951791965,
          0.2674953907157541,
          0.3719628856389891
        ]
      },
      "mrr": {
        "mean": 0.7321044535923463,
        "median": 0.7227126993812005,
        "std": 0.032515163659426284,
        "wins": 3,
        "per_seed": [
          0.7053188745304014,
          0.768281786865437,
          0.7227126993812005
        ]
      },
      "hits10": {
        "mean": 0.9569074778200252,
        "median": 0.9695817490494296,
        "std": 0.021952481718236716,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.9695817490494296,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9275899126294535,
        "median": 0.9299086295883995,
        "std": 0.017608620823631776,
        "wins": 3,
        "per_seed": [
          0.9089368069510908,
          0.9439243013488702,
          0.9299086295883995
        ]
      }
    },
    "RAW": {
      "ce": {
        "mean": 0.3440884921671626,
        "median": 0.3688954941692698,
        "std": 0.06985928801977193,
        "wins": 3,
        "per_seed": [
          0.3981588928973903,
          0.2652110894348278,
          0.3688954941692698
        ]
      },
      "mrr": {
        "mean": 0.7322457553971463,
        "median": 0.7178533371549181,
        "std": 0.029534654559893805,
        "wins": 3,
        "per_seed": [
          0.7126662377713009,
          0.7662176912652198,
          0.7178533371549181
        ]
      },
      "hits10": {
        "mean": 0.9581749049429659,
        "median": 0.9695817490494296,
        "std": 0.023128374639917192,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9290127561961764,
        "median": 0.9321032543480461,
        "std": 0.01710910692691054,
        "wins": 3,
        "per_seed": [
          0.9105690410443984,
          0.944365973196085,
          0.9321032543480461
        ]
      }
    },
    "SHARED": {
      "ce": {
        "mean": 0.3398703706329573,
        "median": 0.3530494067932779,
        "std": 0.0703117963496296,
        "wins": 3,
        "per_seed": [
          0.40266012510826193,
          0.2639015799973318,
          0.3530494067932779
        ]
      },
      "mrr": {
        "mean": 0.7376868077963735,
        "median": 0.7268226473124412,
        "std": 0.03182297907891417,
        "wins": 3,
        "per_seed": [
          0.7127185671487253,
          0.7735192089279542,
          0.7268226473124412
        ]
      },
      "hits10": {
        "mean": 0.9569074778200254,
        "median": 0.9695817490494296,
        "std": 0.02531683695239309,
        "wins": 3,
        "per_seed": [
          0.9277566539923955,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9295650267219902,
        "median": 0.9333942951322125,
        "std": 0.017391063584367837,
        "wins": 3,
        "per_seed": [
          0.9105784383177434,
          0.9447223467160144,
          0.9333942951322125
        ]
      }
    },
    "SUM": {
      "ce": {
        "mean": 0.3399623644291904,
        "median": 0.3533707146152619,
        "std": 0.07017064565174291,
        "wins": 3,
        "per_seed": [
          0.4024613801596146,
          0.26405499851269454,
          0.3533707146152619
        ]
      },
      "mrr": {
        "mean": 0.7376868077963735,
        "median": 0.7268226473124412,
        "std": 0.03182297907891417,
        "wins": 3,
        "per_seed": [
          0.7127185671487253,
          0.7735192089279542,
          0.7268226473124412
        ]
      },
      "hits10": {
        "mean": 0.9569074778200254,
        "median": 0.9695817490494296,
        "std": 0.02531683695239309,
        "wins": 3,
        "per_seed": [
          0.9277566539923955,
          0.973384030418251,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9295703277479795,
        "median": 0.9333661033121775,
        "std": 0.017356808755698987,
        "wins": 3,
        "per_seed": [
          0.9106297618875507,
          0.9447151180442106,
          0.9333661033121775
        ]
      }
    },
    "COLLAPSED": {
      "ce": {
        "mean": 0.3437588480953629,
        "median": 0.3664974166443717,
        "std": 0.07046490122937543,
        "wins": 3,
        "per_seed": [
          0.4000469391063524,
          0.2647321885353647,
          0.3664974166443717
        ]
      },
      "mrr": {
        "mean": 0.7343024439557361,
        "median": 0.720100139781949,
        "std": 0.0316989893066051,
        "wins": 3,
        "per_seed": [
          0.7121880720840097,
          0.7706191200012493,
          0.720100139781949
        ]
      },
      "hits10": {
        "mean": 0.9556400506970849,
        "median": 0.9695817490494296,
        "std": 0.02414772989006034,
        "wins": 3,
        "per_seed": [
          0.9277566539923955,
          0.9695817490494296,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9288785438563517,
        "median": 0.9319637409822319,
        "std": 0.01724549049936576,
        "wins": 3,
        "per_seed": [
          0.9102986887189347,
          0.9443732018678888,
          0.9319637409822319
        ]
      }
    },
    "DECWIDE": {
      "ce": {
        "mean": 0.3409461566441882,
        "median": 0.35929354310644124,
        "std": 0.07351958635511763,
        "wins": 3,
        "per_seed": [
          0.403554492050675,
          0.25999043477544825,
          0.35929354310644124
        ]
      },
      "mrr": {
        "mean": 0.7380341602293892,
        "median": 0.7361759999167444,
        "std": 0.024958239976917658,
        "wins": 3,
        "per_seed": [
          0.7140569324912284,
          0.7638695482801947,
          0.7361759999167444
        ]
      },
      "hits10": {
        "mean": 0.9556400506970849,
        "median": 0.9657794676806084,
        "std": 0.02094133287941485,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.9657794676806084,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9302676536213236,
        "median": 0.9335641689196027,
        "std": 0.016107847611136216,
        "wins": 3,
        "per_seed": [
          0.9127665572727667,
          0.9444722346716015,
          0.9335641689196027
        ]
      }
    },
    "TWO": {
      "ce": {
        "mean": 0.35492262762815213,
        "median": 0.3898350285328973,
        "std": 0.06293175182392492,
        "wins": 3,
        "per_seed": [
          0.3926592580954547,
          0.28227359625610454,
          0.3898350285328973
        ]
      },
      "mrr": {
        "mean": 0.7238158677735659,
        "median": 0.7076099472537335,
        "std": 0.03823736263597476,
        "wins": 3,
        "per_seed": [
          0.6963502744160844,
          0.7674873816508798,
          0.7076099472537335
        ]
      },
      "hits10": {
        "mean": 0.9543726235741445,
        "median": 0.9657794676806084,
        "std": 0.01975723354641309,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.9657794676806084,
          0.9657794676806084
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9261244198990877,
        "median": 0.9266694617530974,
        "std": 0.017368239215227895,
        "wins": 3,
        "per_seed": [
          0.9084900750336133,
          0.9432137229105524,
          0.9266694617530974
        ]
      }
    },
    "TIED": {
      "ce": {
        "mean": 0.3530585081414778,
        "median": 0.38623357669189773,
        "std": 0.06201910465081427,
        "wins": 3,
        "per_seed": [
          0.39143396561248606,
          0.28150798212004957,
          0.38623357669189773
        ]
      },
      "mrr": {
        "mean": 0.7237243313702425,
        "median": 0.7072930904729985,
        "std": 0.03828980315605579,
        "wins": 3,
        "per_seed": [
          0.6963925219868492,
          0.7674873816508798,
          0.7072930904729985
        ]
      },
      "hits10": {
        "mean": 0.9543726235741445,
        "median": 0.9657794676806084,
        "std": 0.01975723354641309,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.9657794676806084,
          0.9657794676806084
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9261786349376165,
        "median": 0.9265675374806633,
        "std": 0.017237889877534347,
        "wins": 3,
        "per_seed": [
          0.9087495843513713,
          0.943218782980815,
          0.9265675374806633
        ]
      }
    },
    "DEPTH": {
      "ce": {
        "mean": 0.35597182877777267,
        "median": 0.37921209674795353,
        "std": 0.06784568333082887,
        "wins": 3,
        "per_seed": [
          0.4091433162041946,
          0.27956007338116984,
          0.37921209674795353
        ]
      },
      "mrr": {
        "mean": 0.7348756754700322,
        "median": 0.7142650791940366,
        "std": 0.035799017331957554,
        "wins": 3,
        "per_seed": [
          0.714149181316982,
          0.7762127658990777,
          0.7142650791940366
        ]
      },
      "hits10": {
        "mean": 0.9556400506970849,
        "median": 0.9695817490494296,
        "std": 0.02414772989006034,
        "wins": 3,
        "per_seed": [
          0.9277566539923955,
          0.9695817490494296,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9292467242068941,
        "median": 0.9312126819818126,
        "std": 0.01657806634465124,
        "wins": 3,
        "per_seed": [
          0.9117733377669187,
          0.9447541528719513,
          0.9312126819818126
        ]
      }
    },
    "NOREUSE": {
      "ce": {
        "mean": 0.35317050698935404,
        "median": 0.3752053452281881,
        "std": 0.05710389908465289,
        "wins": 3,
        "per_seed": [
          0.3959741313242546,
          0.28833204441561955,
          0.3752053452281881
        ]
      },
      "mrr": {
        "mean": 0.7384465722331677,
        "median": 0.7224765656374622,
        "std": 0.03215453017549905,
        "wins": 3,
        "per_seed": [
          0.7174034343951,
          0.775459716666941,
          0.7224765656374622
        ]
      },
      "hits10": {
        "mean": 0.9556400506970849,
        "median": 0.9657794676806084,
        "std": 0.02094133287941485,
        "wins": 3,
        "per_seed": [
          0.9315589353612167,
          0.9657794676806084,
          0.9695817490494296
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9302760870717615,
        "median": 0.9341041507033498,
        "std": 0.016847987375543428,
        "wins": 3,
        "per_seed": [
          0.911843455883416,
          0.9448806546285187,
          0.9341041507033498
        ]
      }
    }
  },
  "pubmed": {
    "Z": {
      "ce": {
        "mean": 0.1340188476631221,
        "median": 0.1354396383464225,
        "std": 0.009247704771066456,
        "wins": 3,
        "per_seed": [
          0.1241429703969635,
          0.1354396383464225,
          0.14247393424598032
        ]
      },
      "mrr": {
        "mean": 0.9175331475083279,
        "median": 0.9205738292493707,
        "std": 0.005856895929356741,
        "wins": 3,
        "per_seed": [
          0.9205738292493707,
          0.9212443380426233,
          0.91078127523299
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9986462093862816,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9884620489944046,
        "median": 0.988830850705079,
        "std": 0.0006907929442324631,
        "wins": 3,
        "per_seed": [
          0.988830850705079,
          0.9888901706818803,
          0.9876651255962544
        ]
      }
    },
    "RAW": {
      "ce": {
        "mean": 0.12894384267341333,
        "median": 0.12355135887695168,
        "std": 0.010073750581323142,
        "wins": 3,
        "per_seed": [
          0.12355135887695168,
          0.12271420704316653,
          0.14056596210012182
        ]
      },
      "mrr": {
        "mean": 0.9205148929990988,
        "median": 0.9237472227431615,
        "std": 0.0056482581330103395,
        "wins": 3,
        "per_seed": [
          0.9238045260495623,
          0.9237472227431615,
          0.9139929302045728
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9886917026292753,
        "median": 0.9890612323485904,
        "std": 0.0007451313890729774,
        "wins": 3,
        "per_seed": [
          0.9890612323485904,
          0.9891798468473458,
          0.9878340286918895
        ]
      }
    },
    "SHARED": {
      "ce": {
        "mean": 0.12712971726507777,
        "median": 0.12083102745006635,
        "std": 0.011734510116958394,
        "wins": 3,
        "per_seed": [
          0.11988947085984637,
          0.12083102745006635,
          0.1406686534853206
        ]
      },
      "mrr": {
        "mean": 0.921859532531915,
        "median": 0.9251679865962356,
        "std": 0.0057755980566050105,
        "wins": 3,
        "per_seed": [
          0.9251679865962356,
          0.9252200967904938,
          0.915190514209016
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9887033321006399,
        "median": 0.98898086121284,
        "std": 0.0007001944196934266,
        "wins": 3,
        "per_seed": [
          0.98898086121284,
          0.9892222189866282,
          0.9879069161024515
        ]
      }
    },
    "SUM": {
      "ce": {
        "mean": 0.1292217171487867,
        "median": 0.12555167583365254,
        "std": 0.01089526873723359,
        "wins": 3,
        "per_seed": [
          0.12555167583365254,
          0.12063536657146123,
          0.14147810904124633
        ]
      },
      "mrr": {
        "mean": 0.9214958393658753,
        "median": 0.9238127471205088,
        "std": 0.005461455100899989,
        "wins": 3,
        "per_seed": [
          0.9238127471205088,
          0.925416897833414,
          0.9152578731437035
        ]
      },
      "hits10": {
        "mean": 0.9989470517448856,
        "median": 0.9990974729241877,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9887281132432544,
        "median": 0.9890512591393085,
        "std": 0.0007098475681967078,
        "wins": 3,
        "per_seed": [
          0.9890512591393085,
          0.9892188945835342,
          0.9879141860069205
        ]
      }
    },
    "COLLAPSED": {
      "ce": {
        "mean": 0.1288840686213363,
        "median": 0.12332982071856148,
        "std": 0.010624583111456592,
        "wins": 3,
        "per_seed": [
          0.12218783445808773,
          0.12332982071856148,
          0.14113455068735972
        ]
      },
      "mrr": {
        "mean": 0.9210529233769306,
        "median": 0.9242392986075297,
        "std": 0.006805005932277107,
        "wins": 3,
        "per_seed": [
          0.9242392986075297,
          0.9256801348971926,
          0.9132393366260695
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.988682625430628,
        "median": 0.9890133314164136,
        "std": 0.0007484549424790553,
        "wins": 3,
        "per_seed": [
          0.9890133314164136,
          0.9892087635541971,
          0.9878257813212735
        ]
      }
    },
    "DECWIDE": {
      "ce": {
        "mean": 0.13777430887539666,
        "median": 0.13322018202614946,
        "std": 0.007918673735769894,
        "wins": 3,
        "per_seed": [
          0.13322018202614946,
          0.13318476176684624,
          0.14691798283319427
        ]
      },
      "mrr": {
        "mean": 0.9199251226778302,
        "median": 0.922476880069389,
        "std": 0.005006119885099168,
        "wins": 3,
        "per_seed": [
          0.922476880069389,
          0.9231411964489581,
          0.9141572915151436
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9887688477873425,
        "median": 0.9891186432118234,
        "std": 0.0007564116456342497,
        "wins": 3,
        "per_seed": [
          0.9891186432118234,
          0.9892870524834158,
          0.9879008476667883
        ]
      }
    },
    "TWO": {
      "ce": {
        "mean": 0.13628421137143884,
        "median": 0.13987510390231805,
        "std": 0.009944928135282497,
        "wins": 3,
        "per_seed": [
          0.12504256408444087,
          0.13987510390231805,
          0.1439349661275576
        ]
      },
      "mrr": {
        "mean": 0.9184288193087831,
        "median": 0.9213841776454592,
        "std": 0.005819214920103397,
        "wins": 3,
        "per_seed": [
          0.9213841776454592,
          0.9221772912206124,
          0.9117249890602779
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9886318005849591,
        "median": 0.9890506176771494,
        "std": 0.0007508974537269381,
        "wins": 3,
        "per_seed": [
          0.9890506176771494,
          0.9890798805699279,
          0.9877649035078001
        ]
      }
    },
    "TIED": {
      "ce": {
        "mean": 0.13828023496527125,
        "median": 0.1405742931378876,
        "std": 0.010471346972028815,
        "wins": 3,
        "per_seed": [
          0.12685205418111783,
          0.1405742931378876,
          0.14741435757680832
        ]
      },
      "mrr": {
        "mean": 0.918529637313482,
        "median": 0.9212667058673376,
        "std": 0.0062192787669024165,
        "wins": 3,
        "per_seed": [
          0.9229109526153749,
          0.9212667058673376,
          0.9114112534577336
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9986462093862816,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9886471311911619,
        "median": 0.9890237271761654,
        "std": 0.0006782568426320942,
        "wins": 3,
        "per_seed": [
          0.9890535297117127,
          0.9890237271761654,
          0.9878641366856078
        ]
      }
    },
    "DEPTH": {
      "ce": {
        "mean": 0.13369830498570903,
        "median": 0.12866776610489014,
        "std": 0.013030250316545871,
        "wins": 3,
        "per_seed": [
          0.1239331964906366,
          0.12866776610489014,
          0.1484939523616004
        ]
      },
      "mrr": {
        "mean": 0.922266210691301,
        "median": 0.9252240201134606,
        "std": 0.005866401984339525,
        "wins": 3,
        "per_seed": [
          0.9252240201134606,
          0.9260649185852254,
          0.9155096933752168
        ]
      },
      "hits10": {
        "mean": 0.9989470517448856,
        "median": 0.9990974729241877,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9990974729241877,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9887589407606642,
        "median": 0.989180824313493,
        "std": 0.0007725112175429721,
        "wins": 3,
        "per_seed": [
          0.989180824313493,
          0.989228648881127,
          0.9878673490873724
        ]
      }
    },
    "NOREUSE": {
      "ce": {
        "mean": 0.138554814218429,
        "median": 0.14109386783114822,
        "std": 0.005292811657874279,
        "wins": 3,
        "per_seed": [
          0.13247085491077362,
          0.14109386783114822,
          0.14209971991336515
        ]
      },
      "mrr": {
        "mean": 0.9194066671729128,
        "median": 0.9212932249258964,
        "std": 0.004926357497386102,
        "wins": 3,
        "per_seed": [
          0.9231109331402653,
          0.9212932249258964,
          0.9138158434525764
        ]
      },
      "hits10": {
        "mean": 0.9987966305655837,
        "median": 0.9986462093862816,
        "std": 0.0002605371250855749,
        "wins": 3,
        "per_seed": [
          0.9990974729241877,
          0.9986462093862816,
          0.9986462093862816
        ]
      },
      "hits20": {
        "mean": 1.0,
        "median": 1.0,
        "std": 0.0,
        "wins": 3,
        "per_seed": [
          1.0,
          1.0,
          1.0
        ]
      },
      "auc": {
        "mean": 0.9887619563116075,
        "median": 0.989133239021426,
        "std": 0.0007278495678691562,
        "wins": 3,
        "per_seed": [
          0.989133239021426,
          0.9892292903432861,
          0.9879233395701102
        ]
      }
    }
  }
}

## Mechanism decision

{
  "decoder_class": "CLASS_A_LINEAR_COLLAPSIBLE",
  "SUM_applicable": true,
  "mapped_preflight_numerical_equivalence": "PASS",
  "full_run_bit_identity": false,
  "SUM_agreement": {
    "cora": [
      {
        "seed": 0,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": 0.0001987449486473558,
        "delta_MRR": 0.0,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.002475902670994401,
            "max_abs": 0.008736252784729004,
            "pearson": 0.9999993294030507,
            "left_std": 1.7029794454574585,
            "right_std": 1.701525330543518
          },
          "negative": {
            "mean_abs": 0.002113680588081479,
            "max_abs": 0.019617080688476562,
            "pearson": 0.9999989181058527,
            "left_std": 1.1321247816085815,
            "right_std": 1.1310293674468994
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 1,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.00015341851536271323,
        "delta_MRR": 0.0,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.0012007461627945304,
            "max_abs": 0.007046937942504883,
            "pearson": 0.9999998203968963,
            "left_std": 1.8118104934692383,
            "right_std": 1.8128962516784668
          },
          "negative": {
            "mean_abs": 0.002779540605843067,
            "max_abs": 0.010973453521728516,
            "pearson": 0.99999931204521,
            "left_std": 2.2550268173217773,
            "right_std": 2.254838466644287
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 2,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.0003213078219840293,
        "delta_MRR": 0.0,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.0031590901780873537,
            "max_abs": 0.010151147842407227,
            "pearson": 0.9999985603492241,
            "left_std": 2.1259658336639404,
            "right_std": 2.1276049613952637
          },
          "negative": {
            "mean_abs": 0.001899738679639995,
            "max_abs": 0.022592544555664062,
            "pearson": 0.9999990551572193,
            "left_std": 1.7925338745117188,
            "right_std": 1.7915468215942383
          }
        },
        "mapped_trajectory_bit_identical": false
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.005662204973806165,
        "delta_MRR": -0.0013552394757267994,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.08848363906145096,
            "max_abs": 0.3794584274291992,
            "pearson": 0.9990425361085941,
            "left_std": 1.8579813241958618,
            "right_std": 1.8921599388122559
          },
          "negative": {
            "mean_abs": 0.15919917821884155,
            "max_abs": 0.5657587051391602,
            "pearson": 0.998674020316181,
            "left_std": 3.0715813636779785,
            "right_std": 2.981973886489868
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 1,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": 0.0001956608786051195,
        "delta_MRR": 0.00019680104292019163,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.024367185309529305,
            "max_abs": 0.1069183349609375,
            "pearson": 0.9999109041176146,
            "left_std": 1.8633403778076172,
            "right_std": 1.8695919513702393
          },
          "negative": {
            "mean_abs": 0.049390941858291626,
            "max_abs": 0.2433032989501953,
            "pearson": 0.9998685632583093,
            "left_std": 2.8673269748687744,
            "right_std": 2.8917291164398193
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 2,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.0008094555559257366,
        "delta_MRR": 6.735893468756693e-05,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.027995016425848007,
            "max_abs": 0.1683821678161621,
            "pearson": 0.999834241311363,
            "left_std": 1.879392147064209,
            "right_std": 1.8831640481948853
          },
          "negative": {
            "mean_abs": 0.04743170365691185,
            "max_abs": 0.32578277587890625,
            "pearson": 0.9998564551941674,
            "left_std": 2.7805299758911133,
            "right_std": 2.794909954071045
          }
        },
        "mapped_trajectory_bit_identical": false
      }
    ]
  },
  "structural_gates": {
    "cora": {
      "TWO": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": false,
        "RAW": false
      },
      "DEPTH": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": false,
        "RAW": false,
        "NOREUSE": false
      }
    },
    "pubmed": {
      "TWO": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": true,
        "RAW": false
      },
      "DEPTH": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": true,
        "RAW": false,
        "NOREUSE": true
      }
    }
  },
  "generic_capacity_both_datasets": false,
  "surviving_structure": "NONE",
  "independent_paths_both_datasets": false,
  "optimizer_dynamics_explanation": "SUPPORTED only if mapped full runs agree and SHARED beats COLLAPSED both; otherwise UNRESOLVED; algebraic redundancy alone is not dynamics identity",
  "test_opened": false,
  "structural_selection": {
    "TWO": {
      "worst_dataset_mean_delta_CE": -0.015052256995194968,
      "both_dataset_mean_delta_CE": -0.012103375550778016,
      "both_dataset_mean_delta_MRR": -0.008650826622969787,
      "parameter_count": 30525
    },
    "DEPTH": {
      "worst_dataset_mean_delta_CE": -0.016101458144815433,
      "both_dataset_mean_delta_CE": -0.011335022932723354,
      "both_dataset_mean_delta_MRR": -0.0012022270834777988,
      "parameter_count": 30562
    }
  },
  "preferred_structure": "NONE",
  "classification_pending_user": true,
  "overparameterization_effect": "UNRESOLVED",
  "ranking_nonnegative_vs_SHARED": {
    "TWO": false,
    "DEPTH": false
  }
}

## Initial scale and matched capacity

{
  "state": "PASS",
  "counts": {
    "Z": 26385,
    "RAW": 28481,
    "SHARED": 30529,
    "SUM": 30529,
    "COLLAPSED": 28481,
    "DECWIDE": 30553,
    "TWO": 30525,
    "TIED": 30393,
    "DEPTH": 30562,
    "NOREUSE": 30562
  },
  "relative_difference_vs_SHARED": {
    "Z": -0.13573978839791673,
    "RAW": -0.06708375642831406,
    "SHARED": 0.0,
    "SUM": 0.0,
    "COLLAPSED": -0.06708375642831406,
    "DECWIDE": 0.0007861377706443054,
    "TWO": -0.0001310229617740509,
    "TIED": -0.004454780700317731,
    "DEPTH": 0.0010809394346359199,
    "NOREUSE": 0.0010809394346359199
  },
  "TIED_exception": "Weight sharing removes132 path parameters; same downstream graph retained, no dummy weights; within0.5%.",
  "COLLAPSED": "Intentional2048 parameter reduction, not matched."
}
{
  "state": "COMPLETE",
  "datasets": {
    "cora": {
      "RAW": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": 0.016548896208405495,
        "preactivation_std": 0.6973015666007996,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.16339778900146484,
          "quantiles": [
            0.0,
            0.17097090184688568,
            0.1794108897447586,
            0.18812325596809387,
            0.2007459297776222,
            0.2193814218044281
          ]
        }
      },
      "SHARED": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": 0.017542202025651932,
        "preactivation_std": 0.6987065672874451,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.20950281620025635,
          "quantiles": [
            0.0,
            0.22013244777917862,
            0.23036418855190277,
            0.239009078592062,
            0.255305215716362,
            0.2791922390460968
          ]
        }
      },
      "SUM": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": 0.01754220388829708,
        "preactivation_std": 0.6987065672874451,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.20950281620025635,
          "quantiles": [
            0.0,
            0.22013244777917862,
            0.23036418855190277,
            0.239009078592062,
            0.255305215716362,
            0.2791922390460968
          ]
        }
      },
      "COLLAPSED": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": 0.01754220388829708,
        "preactivation_std": 0.6987065672874451,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.20950281620025635,
          "quantiles": [
            0.0,
            0.22013244777917862,
            0.23036418855190277,
            0.239009078592062,
            0.255305215716362,
            0.2791922390460968
          ]
        }
      },
      "DECWIDE": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": -0.001125058624893427,
        "preactivation_std": 0.7021564245223999,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.15632709860801697,
          "quantiles": [
            0.0,
            0.16510070860385895,
            0.17109175026416779,
            0.17814119532704353,
            0.1917198657989502,
            0.2192806899547577
          ]
        }
      },
      "TWO": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": -0.015429078601300716,
        "preactivation_std": 0.7296605110168457,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.06941841542720795,
          "quantiles": [
            0.06252516806125641,
            0.0677988026291132,
            0.06932905316352844,
            0.07087493687868118,
            0.07294779606163501,
            0.08048152923583984
          ]
        }
      },
      "TIED": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": -0.015295500867068768,
        "preactivation_std": 0.7299900054931641,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.08285172283649445,
          "quantiles": [
            0.07050232589244843,
            0.07986842095851898,
            0.08367893472313881,
            0.08657120168209076,
            0.09118139743804932,
            0.09852137416601181
          ]
        }
      },
      "DEPTH": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": 0.016852425411343575,
        "preactivation_std": 0.7023116946220398,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.15131551027297974,
          "quantiles": [
            0.0,
            0.15961571037769318,
            0.1653628572821617,
            0.1722903624176979,
            0.1854718469083309,
            0.21185262501239777
          ]
        }
      },
      "NOREUSE": {
        "logit_mean": 1.6952052116394043,
        "logit_std": 1.3452121019363403,
        "preactivation_mean": 0.016852425411343575,
        "preactivation_std": 0.7023116946220398,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.15131551027297974,
          "quantiles": [
            0.0,
            0.15961571037769318,
            0.1653628572821617,
            0.1722903624176979,
            0.1854718469083309,
            0.21185262501239777
          ]
        }
      }
    },
    "pubmed": {
      "RAW": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.02425801381468773,
        "preactivation_std": 0.45077061653137207,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.15544940531253815,
          "quantiles": [
            0.0,
            0.11934847757220268,
            0.19923625886440277,
            0.2176816686987877,
            0.23783697336912155,
            0.2603762447834015
          ]
        }
      },
      "SHARED": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.022790001705288887,
        "preactivation_std": 0.4488486349582672,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.19812443852424622,
          "quantiles": [
            0.0,
            0.15495450049638748,
            0.2538658231496811,
            0.27460164576768875,
            0.3014219731092453,
            0.3261043131351471
          ]
        }
      },
      "SUM": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.022790001705288887,
        "preactivation_std": 0.4488486349582672,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.19812443852424622,
          "quantiles": [
            0.0,
            0.15495450049638748,
            0.2538658231496811,
            0.27460164576768875,
            0.3014219731092453,
            0.3261043131351471
          ]
        }
      },
      "COLLAPSED": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.022790001705288887,
        "preactivation_std": 0.4488486349582672,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.19812443852424622,
          "quantiles": [
            0.0,
            0.15495450049638748,
            0.2538658231496811,
            0.27460164576768875,
            0.3014219731092453,
            0.3261043131351471
          ]
        }
      },
      "DECWIDE": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.0354752354323864,
        "preactivation_std": 0.4575949013233185,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.15007779002189636,
          "quantiles": [
            0.0,
            0.11487948149442673,
            0.19047091156244278,
            0.20945576205849648,
            0.2358223997056484,
            0.25349003076553345
          ]
        }
      },
      "TWO": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.01031963899731636,
        "preactivation_std": 0.4557015299797058,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.06747721880674362,
          "quantiles": [
            0.05899997800588608,
            0.06498830392956734,
            0.06763913482427597,
            0.07087493687868118,
            0.07178056500852108,
            0.07390407472848892
          ]
        }
      },
      "TIED": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.010205180384218693,
        "preactivation_std": 0.4556069076061249,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.07786083221435547,
          "quantiles": [
            0.06874094158411026,
            0.07050232589244843,
            0.077386524528265,
            0.08321327716112137,
            0.08768329843878746,
            0.09086236357688904
          ]
        }
      },
      "DEPTH": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.022014493122696877,
        "preactivation_std": 0.45515552163124084,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.1448819637298584,
          "quantiles": [
            0.0,
            0.11146913096308708,
            0.1838071644306183,
            0.20138494670391083,
            0.22736329361796379,
            0.24304401874542236
          ]
        }
      },
      "NOREUSE": {
        "logit_mean": 3.6398942470550537,
        "logit_std": 1.1385176181793213,
        "preactivation_mean": -0.022014493122696877,
        "preactivation_std": 0.45515552163124084,
        "relation_contribution_norm": {
          "count": 128,
          "mean": 0.1448819637298584,
          "quantiles": [
            0.0,
            0.11146913096308708,
            0.1838071644306183,
            0.20138494670391083,
            0.22736329361796379,
            0.24304401874542236
          ]
        }
      }
    }
  },
  "no_initialization_retuning": true
}

## Path/depth diagnostics

{
  "cora": [
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 0,
      "test_opened": false,
      "TWO": {
        "train": {
          "cosine": {
            "count": 6912,
            "mean": 0.9479354619979858,
            "quantiles": [
              0.9262312054634094,
              0.9389019757509232,
              0.9455381035804749,
              0.9524935036897659,
              0.9792419672012329,
              0.9792419672012329
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 6912,
            "mean": 0.6889855861663818,
            "quantiles": [
              0.5875840187072754,
              0.6576903164386749,
              0.6683102548122406,
              0.6816133558750153,
              0.9080931544303894,
              0.9080931544303894
            ]
          },
          "zero_fraction_p1": 0.2306495949074074,
          "zero_fraction_p2": 0.026005497685185185,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.029717324571276627,
                0.06895278511867291,
                0.004913690689411234,
                0.017001738976720426
              ],
              [
                0.03547918312947265,
                0.0825177905206912,
                0.00612046968349346,
                0.020606556181833224
              ],
              [
                -0.00046127099145082417,
                -0.0012099935294076934,
                -0.00015543302330105896,
                -0.0004132658922200127
              ],
              [
                -0.003767153655772914,
                -0.00851777546089271,
                -0.00031339080936748013,
                -0.0018289933071453227
              ]
            ],
            "cross_correlation": [
              [
                0.991797916656067,
                0.9962957509327799,
                0.7039008781869711,
                0.9702726901739352
              ],
              [
                0.9891217726226522,
                0.9959710657225695,
                0.7324046769502235,
                0.9823551955092689
              ],
              [
                -0.2523824109841722,
                -0.28662163600335394,
                -0.3650366280856878,
                -0.3866513084167592
              ],
              [
                -0.813110622766005,
                -0.7959494167657021,
                -0.29034393899733846,
                -0.6750491515876211
              ]
            ],
            "mean_abs_correlation": 0.7017040662725692,
            "max_abs_correlation": 0.9962957509327799
          },
          "paths_identical": false
        },
        "validation": {
          "cosine": {
            "count": 5523,
            "mean": 0.9477028846740723,
            "quantiles": [
              0.9276825189590454,
              0.9401267468929291,
              0.9460617303848267,
              0.9521065950393677,
              0.9792419672012329,
              0.9792419672012329
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 5523,
            "mean": 0.6792812347412109,
            "quantiles": [
              0.5834283232688904,
              0.6546143889427185,
              0.6653568148612976,
              0.6768881380558014,
              0.9080931544303894,
              0.9080931544303894
            ]
          },
          "zero_fraction_p1": 0.2370088719898606,
          "zero_fraction_p2": 0.018649284808980628,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.023363828945156664,
                0.05390023101119284,
                0.004167748085092065,
                0.013379579035784569
              ],
              [
                0.02784576960856232,
                0.06440372207256416,
                0.005150906602126568,
                0.01618930028162906
              ],
              [
                -0.00044627130218489195,
                -0.0011263794614510534,
                -0.00010832161618996603,
                -0.00034451795464915993
              ],
              [
                -0.00303785619596995,
                -0.006791877902281389,
                -0.00029239090801073877,
                -0.001449075204673928
              ]
            ],
            "cross_correlation": [
              [
                0.9890782694717956,
                0.995201966548851,
                0.7250446095002483,
                0.9676209234270715
              ],
              [
                0.986168515511201,
                0.9948024161240657,
                0.7496390606636234,
                0.9794812913709833
              ],
              [
                -0.3675317121427545,
                -0.40458943432302014,
                -0.3665959087520862,
                -0.4847121174870509
              ],
              [
                -0.8037236702404355,
                -0.7837244103214466,
                -0.31789232020866703,
                -0.6549477152382692
              ]
            ],
            "mean_abs_correlation": 0.7231721463332231,
            "max_abs_correlation": 0.995201966548851
          },
          "paths_identical": false
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9889000187341098,
          "MSE": 0.00016828522610507068,
          "cosine": {
            "count": 5523,
            "mean": 0.9997069895723066,
            "quantiles": [
              0.997564570480829,
              0.9997915011027966,
              0.9999007248848247,
              0.9999543333809574,
              0.999988567191201,
              0.9999997530361224
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "TIED": {
        "train": {
          "cosine": {
            "count": 6912,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              0.9999999403953552,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 6912,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.2720992476851852,
          "zero_fraction_p2": 0.2720992476851852,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.09369069481239838,
                0.10425148476736992,
                -0.0014388796240185444,
                -0.011367015549712301
              ],
              [
                0.10425148476736992,
                0.11641606538938322,
                -0.0018177371218015116,
                -0.01256552596843142
              ],
              [
                -0.0014388796240185444,
                -0.0018177371218015116,
                0.0003157438834431709,
                0.0001713840474079849
              ],
              [
                -0.011367015549712301,
                -0.01256552596843142,
                0.0001713840474079849,
                0.0017346582529850587
              ]
            ],
            "cross_correlation": [
              [
                0.9999999999999973,
                0.9982229734366042,
                -0.2645506053535492,
                -0.8916435265756333
              ],
              [
                0.9982229734366042,
                0.9999999999999923,
                -0.2998176148413469,
                -0.8842340816103766
              ],
              [
                -0.2645506053535492,
                -0.2998176148413469,
                0.9999999999999545,
                0.23157728526162144
              ],
              [
                -0.8916435265756333,
                -0.8842340816103766,
                0.23157728526162144,
                0.9999999999999576
              ]
            ],
            "mean_abs_correlation": 0.6962557608848854,
            "max_abs_correlation": 0.9999999999999973
          },
          "paths_identical": true
        },
        "validation": {
          "cosine": {
            "count": 5523,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              0.9999999403953552,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 5523,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.27951294586275577,
          "zero_fraction_p2": 0.27951294586275577,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.07309286461449206,
                0.08127908161065285,
                -0.0014186037901549563,
                -0.00912323038945134
              ],
              [
                0.08127908161065285,
                0.09073522629980546,
                -0.001709413563561815,
                -0.0100484853557272
              ],
              [
                -0.0014186037901549563,
                -0.001709413563561815,
                0.00017238507959931268,
                0.00016060181257948643
              ],
              [
                -0.00912323038945134,
                -0.0100484853557272,
                0.00016060181257948643,
                0.0014714332221573204
              ]
            ],
            "cross_correlation": [
              [
                1.0000000000000027,
                0.9980523762718594,
                -0.39964445128720183,
                -0.8797127211525464
              ],
              [
                0.9980523762718594,
                0.9999999999999911,
                -0.4322244649598066,
                -0.8696457159588107
              ],
              [
                -0.39964445128720183,
                -0.4322244649598066,
                1.0000000000000888,
                0.3188822362249628
              ],
              [
                -0.8797127211525464,
                -0.8696457159588107,
                0.3188822362249628,
                0.9999999999999819
              ]
            ],
            "mean_abs_correlation": 0.7372702457319025,
            "max_abs_correlation": 1.0000000000000888
          },
          "paths_identical": true
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 1.0,
          "MSE": 4.552601275924327e-32,
          "cosine": {
            "count": 5523,
            "mean": 0.9999999970330012,
            "quantiles": [
              0.9999999028572998,
              0.9999999725531686,
              0.9999999967019519,
              1.000000020898518,
              1.0000000503983115,
              1.0000000980499926
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "DEPTH": {
        "train": {
          "first_R_norm": {
            "count": 6912,
            "mean": 1.7770330905914307,
            "quantiles": [
              0.0,
              1.6476853489875793,
              1.885547935962677,
              2.137323260307312,
              2.5584990501403806,
              3.1248061656951904
            ]
          },
          "second_R_norm": {
            "count": 6912,
            "mean": 2.0819451808929443,
            "quantiles": [
              0.0,
              1.924404799938202,
              2.207548499107361,
              2.505657732486725,
              3.0070928692817684,
              3.6807518005371094
            ]
          },
          "hidden_change": {
            "count": 6912,
            "mean": 1.766662836074829,
            "quantiles": [
              0.0,
              1.4892183244228363,
              1.9103014469146729,
              2.2443368434906006,
              2.739594030380249,
              3.623150110244751
            ]
          },
          "before_after_cosine": {
            "count": 6912,
            "mean": 0.9726387858390808,
            "quantiles": [
              0.7581020593643188,
              0.9687812179327011,
              0.9858553111553192,
              0.992966428399086,
              1.0,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "first_R_norm": {
            "count": 5523,
            "mean": 1.8015152215957642,
            "quantiles": [
              0.0,
              1.6477932333946228,
              1.8703662157058716,
              2.1117019653320312,
              2.531459021568298,
              3.0454230308532715
            ]
          },
          "second_R_norm": {
            "count": 5523,
            "mean": 2.109919309616089,
            "quantiles": [
              0.0,
              1.9265064001083374,
              2.1895406246185303,
              2.4761457443237305,
              2.9721354722976683,
              3.5890111923217773
            ]
          },
          "hidden_change": {
            "count": 5523,
            "mean": 1.9303820133209229,
            "quantiles": [
              0.0,
              1.743395447731018,
              2.008805751800537,
              2.291357159614563,
              2.77004075050354,
              3.4723799228668213
            ]
          },
          "before_after_cosine": {
            "count": 5523,
            "mean": 0.9813418984413147,
            "quantiles": [
              0.7550038695335388,
              0.9804866015911102,
              0.9897478818893433,
              0.994363933801651,
              1.0,
              1.0000001192092896
            ]
          },
          "descriptive_populations": {
            "positive": {
              "first_R_norm": {
                "count": 263,
                "mean": 1.7400273084640503,
                "quantiles": [
                  0.0,
                  1.6529276371002197,
                  1.8686695098876953,
                  2.1245115995407104,
                  2.4867260217666622,
                  2.8297784328460693
                ]
              },
              "second_R_norm": {
                "count": 263,
                "mean": 2.039716958999634,
                "quantiles": [
                  0.0,
                  1.9372563362121582,
                  2.199960470199585,
                  2.494531273841858,
                  2.9254050731658934,
                  3.324693441390991
                ]
              },
              "hidden_change": {
                "count": 263,
                "mean": 1.624743103981018,
                "quantiles": [
                  0.0,
                  1.2948411107063293,
                  1.7538954019546509,
                  2.1288567781448364,
                  2.5634847879409786,
                  2.9507944583892822
                ]
              }
            },
            "negative": {
              "first_R_norm": {
                "count": 5260,
                "mean": 1.8045896291732788,
                "quantiles": [
                  0.0,
                  1.6475243866443634,
                  1.8705033659934998,
                  2.110399067401886,
                  2.5318660140037537,
                  3.0454230308532715
                ]
              },
              "second_R_norm": {
                "count": 5260,
                "mean": 2.113429546356201,
                "quantiles": [
                  0.0,
                  1.9259811043739319,
                  2.1894359588623047,
                  2.4750791788101196,
                  2.9723097801208502,
                  3.5890111923217773
                ]
              },
              "hidden_change": {
                "count": 5260,
                "mean": 1.9456641674041748,
                "quantiles": [
                  0.0,
                  1.7584642469882965,
                  2.016435980796814,
                  2.2980436086654663,
                  2.7785537481307987,
                  3.4723799228668213
                ]
              }
            }
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 1,
      "test_opened": false,
      "TWO": {
        "train": {
          "cosine": {
            "count": 6912,
            "mean": 0.08219807595014572,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.0,
              0.8582372665405273,
              0.8582372665405273
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 6912,
            "mean": 0.07644309848546982,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.0,
              0.7981491088867188,
              0.7981491088867188
            ]
          },
          "zero_fraction_p1": 0.47605613425925924,
          "zero_fraction_p2": 0.9042245370370371,
          "candidate_correlation": {
            "cross_covariance": [
              [
                -0.00018936688041536046,
                -0.0003357081801316278,
                -0.00010753179727950343,
                -0.00014863362408092288
              ],
              [
                0.0005743369116036979,
                0.0010181801535410237,
                0.00032613665184345046,
                0.00045079570634452615
              ],
              [
                -0.0006304223420917067,
                -0.0011176079825242686,
                -0.0003579847085276077,
                -0.0004948170303125133
              ],
              [
                0.0008189932166286536,
                0.0014519050094266106,
                0.0004650644946499153,
                0.0006428258712305168
              ]
            ],
            "cross_correlation": [
              [
                -0.5887029287151063,
                -0.5887029287150625,
                -0.5887029287151196,
                -0.588702928715032
              ],
              [
                1.000000000000066,
                0.9999999999999882,
                1.0000000000000857,
                0.9999999999999348
              ],
              [
                -0.8071516121096447,
                -0.8071516121095849,
                -0.807151612109663,
                -0.8071516121095412
              ],
              [
                1.0000000000001474,
                1.0000000000000675,
                1.0000000000001674,
                1.000000000000022
              ]
            ],
            "mean_abs_correlation": 0.8489636352062021,
            "max_abs_correlation": 1.0000000000001674
          },
          "paths_identical": false
        },
        "validation": {
          "cosine": {
            "count": 5523,
            "mean": 0.05842788517475128,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.0,
              0.8582372665405273,
              0.8582372665405273
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 5523,
            "mean": 0.05433714762330055,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.0,
              0.7981491088867188,
              0.7981491088867188
            ]
          },
          "zero_fraction_p1": 0.48298026434908564,
          "zero_fraction_p2": 0.9319210573963426,
          "candidate_correlation": {
            "cross_covariance": [
              [
                -0.00014450535392584776,
                -0.00025617800366841824,
                -8.205722347051299e-05,
                -0.00011342191626109155
              ],
              [
                0.0004207691704930106,
                0.000745936418088896,
                0.00023893336070001075,
                0.00033026074345589177
              ],
              [
                -0.0004553071567275401,
                -0.0008071651000990453,
                -0.0002585457223023544,
                -0.00035736952853612964
              ],
              [
                0.0006000086176561562,
                0.0010636907607857635,
                0.00034071430494201347,
                0.00047094536872766153
              ]
            ],
            "cross_correlation": [
              [
                -0.5481632962360575,
                -0.5481632962360607,
                -0.5481632962360501,
                -0.548163296236012
              ],
              [
                0.9999999999999702,
                0.9999999999999695,
                0.999999999999955,
                0.9999999999998882
              ],
              [
                -0.7623424548825741,
                -0.7623424548825788,
                -0.7623424548825645,
                -0.7623424548825113
              ],
              [
                1.0000000000000404,
                1.0000000000000442,
                1.0000000000000286,
                0.999999999999954
              ]
            ],
            "mean_abs_correlation": 0.8276264377796413,
            "max_abs_correlation": 1.0000000000000442
          },
          "paths_identical": false
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 1.0,
          "MSE": 1.5375997591894543e-33,
          "cosine": {
            "count": 5523,
            "mean": 0.06807894158957101,
            "quantiles": [
              0.0,
              0.0,
              0.0,
              0.0,
              0.9999999851042571,
              0.9999999851042571
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "TIED": {
        "train": {
          "cosine": {
            "count": 6912,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              0.9999999403953552,
              1.0,
              1.0000001192092896,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 6912,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.47605613425925924,
          "zero_fraction_p2": 0.47605613425925924,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.00019044437388728187,
                -0.00016188338611261002,
                1.3520743788084062e-05,
                -0.0002333700229909738
              ],
              [
                -0.00016188338611261002,
                0.0007724652345516919,
                -0.000748436339912918,
                0.0011135807934092414
              ],
              [
                1.3520743788084062e-05,
                -0.000748436339912918,
                0.0011659739351504478,
                -0.0010789408971916257
              ],
              [
                -0.0002333700229909738,
                0.0011135807934092414,
                -0.0010789408971916257,
                0.0016053307359128579
              ]
            ],
            "cross_correlation": [
              [
                0.9999999999999929,
                -0.42206441246298176,
                0.02869274433092527,
                -0.42206441246300824
              ],
              [
                -0.42206441246298176,
                0.9999999999999815,
                -0.788625787089475,
                1.0000000000000357
              ],
              [
                0.02869274433092527,
                -0.788625787089475,
                1.0000000000000084,
                -0.7886257870895237
              ],
              [
                -0.42206441246300824,
                1.0000000000000357,
                -0.7886257870895237,
                1.0000000000000986
              ]
            ],
            "mean_abs_correlation": 0.6812591429294987,
            "max_abs_correlation": 1.0000000000000986
          },
          "paths_identical": true
        },
        "validation": {
          "cosine": {
            "count": 5523,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              0.9999999403953552,
              1.0,
              1.0000001192092896,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 5523,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.48298026434908564,
          "zero_fraction_p2": 0.48298026434908564,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.00017033280316400292,
                -0.00012763165001226798,
                1.3725582762658632e-06,
                -0.00018399294586672054
              ],
              [
                -0.00012763165001226798,
                0.0005659214119974243,
                -0.000539821382821012,
                0.0008158285794507139
              ],
              [
                1.3725582762658632e-06,
                -0.000539821382821012,
                0.0009394870567921951,
                -0.0007782029493275195
              ],
              [
                -0.00018399294586672054,
                0.0008158285794507139,
                -0.0007782029493275195,
                0.0011760931057537155
              ]
            ],
            "cross_correlation": [
              [
                0.9999999999999982,
                -0.41108456814416605,
                0.003431122670801297,
                -0.41108456814414246
              ],
              [
                -0.41108456814416605,
                1.0000000000001166,
                -0.740332167133062,
                1.000000000000051
              ],
              [
                0.003431122670801297,
                -0.740332167133062,
                1.0000000000000036,
                -0.7403321671330196
              ],
              [
                -0.41108456814414246,
                1.000000000000051,
                -0.7403321671330196,
                0.9999999999999989
              ]
            ],
            "mean_abs_correlation": 0.6632830741531626,
            "max_abs_correlation": 1.0000000000001166
          },
          "paths_identical": true
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 1.0,
          "MSE": 3.899678393757387e-33,
          "cosine": {
            "count": 5523,
            "mean": 1.000000001313696,
            "quantiles": [
              0.9999999116566708,
              0.9999999787735149,
              1.0000000028666365,
              1.0000000224105732,
              1.0000000483408573,
              1.0000000802374804
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "DEPTH": {
        "train": {
          "first_R_norm": {
            "count": 6912,
            "mean": 1.1949182748794556,
            "quantiles": [
              0.0,
              1.1706227660179138,
              1.287187933921814,
              1.4089664220809937,
              1.6097675681114196,
              1.8361904621124268
            ]
          },
          "second_R_norm": {
            "count": 6912,
            "mean": 1.2034093141555786,
            "quantiles": [
              0.0,
              1.157197266817093,
              1.284911036491394,
              1.4330075085163116,
              1.66663082242012,
              1.9269824028015137
            ]
          },
          "hidden_change": {
            "count": 6912,
            "mean": 0.9139361381530762,
            "quantiles": [
              0.0,
              0.42807140946388245,
              1.1029992699623108,
              1.2735494673252106,
              1.5212557077407836,
              1.8066731691360474
            ]
          },
          "before_after_cosine": {
            "count": 6912,
            "mean": 0.9939895272254944,
            "quantiles": [
              0.7725704908370972,
              0.9943345785140991,
              0.9996520578861237,
              0.999842569231987,
              1.0,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "first_R_norm": {
            "count": 5523,
            "mean": 1.2268571853637695,
            "quantiles": [
              0.0,
              1.1786013841629028,
              1.288047432899475,
              1.4071552753448486,
              1.6057414650917052,
              1.8058308362960815
            ]
          },
          "second_R_norm": {
            "count": 5523,
            "mean": 1.2322391271591187,
            "quantiles": [
              0.0,
              1.1649354696273804,
              1.2889612913131714,
              1.4275339245796204,
              1.65331095457077,
              1.8635344505310059
            ]
          },
          "hidden_change": {
            "count": 5523,
            "mean": 1.1341776847839355,
            "quantiles": [
              0.0,
              1.0851616263389587,
              1.218021035194397,
              1.3493195176124573,
              1.566538691520691,
              1.7920823097229004
            ]
          },
          "before_after_cosine": {
            "count": 5523,
            "mean": 0.9963290691375732,
            "quantiles": [
              0.7493529319763184,
              0.9988788664340973,
              0.9996628761291504,
              0.9998183250427246,
              1.0,
              1.0000001192092896
            ]
          },
          "descriptive_populations": {
            "positive": {
              "first_R_norm": {
                "count": 263,
                "mean": 1.1692699193954468,
                "quantiles": [
                  0.0,
                  1.1690822839736938,
                  1.2700318098068237,
                  1.392708420753479,
                  1.612977373600006,
                  1.7032365798950195
                ]
              },
              "second_R_norm": {
                "count": 263,
                "mean": 1.1796977519989014,
                "quantiles": [
                  0.0,
                  1.156326413154602,
                  1.2656499147415161,
                  1.408871829509735,
                  1.6783116102218627,
                  1.7904269695281982
                ]
              },
              "hidden_change": {
                "count": 263,
                "mean": 0.5444087386131287,
                "quantiles": [
                  0.0,
                  0.31247128546237946,
                  0.40101417899131775,
                  0.8586958348751068,
                  1.2626733422279355,
                  1.554523229598999
                ]
              }
            },
            "negative": {
              "first_R_norm": {
                "count": 5260,
                "mean": 1.229736566543579,
                "quantiles": [
                  0.0,
                  1.179278701543808,
                  1.2893076539039612,
                  1.4076224863529205,
                  1.6057148158550263,
                  1.8058308362960815
                ]
              },
              "second_R_norm": {
                "count": 5260,
                "mean": 1.2348661422729492,
                "quantiles": [
                  0.0,
                  1.1655430793762207,
                  1.2898584008216858,
                  1.428765058517456,
                  1.6504440248012544,
                  1.8635344505310059
                ]
              },
              "hidden_change": {
                "count": 5260,
                "mean": 1.1636661291122437,
                "quantiles": [
                  0.0,
                  1.1018601059913635,
                  1.2290736436843872,
                  1.35757115483284,
                  1.573361051082611,
                  1.7920823097229004
                ]
              }
            }
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "cora",
      "seed": 2,
      "test_opened": false,
      "TWO": {
        "train": {
          "cosine": {
            "count": 6912,
            "mean": 0.8507043123245239,
            "quantiles": [
              0.740178108215332,
              0.8310485482215881,
              0.8456659913063049,
              0.8608899265527725,
              0.9342679381370544,
              0.9342679381370544
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 6912,
            "mean": 2.0529725551605225,
            "quantiles": [
              1.6242172718048096,
              2.0560725331306458,
              2.087039351463318,
              2.1187630891799927,
              2.168318033218384,
              2.263648509979248
            ]
          },
          "zero_fraction_p1": 0.41279658564814814,
          "zero_fraction_p2": 0.02220775462962963,
          "candidate_correlation": {
            "cross_covariance": [
              [
                -0.003081103637837801,
                -0.00919536369131955,
                -0.011409088655900583,
                -0.006618703280977449
              ],
              [
                0.04217525254086909,
                0.13424521946774945,
                0.17556910845656964,
                0.0997945878225962
              ],
              [
                0.09164005201161772,
                0.2786410443492366,
                0.35746073253998534,
                0.20512995863054592
              ],
              [
                -0.0025555809103049425,
                -0.007329395456418205,
                -0.009027995374276942,
                -0.005295384955011896
              ]
            ],
            "cross_correlation": [
              [
                -0.7351824669496195,
                -0.7463268767141267,
                -0.7162602926877191,
                -0.7273743672549111
              ],
              [
                0.9018656806749302,
                0.9764597235957951,
                0.9877871205843356,
                0.9828503660151474
              ],
              [
                0.9645799593462359,
                0.9976296153993475,
                0.9899478917036914,
                0.9944392239890546
              ],
              [
                -0.8232071898553347,
                -0.8030803700323,
                -0.7651418098760906,
                -0.7856213959998884
              ]
            ],
            "mean_abs_correlation": 0.8686096469174079,
            "max_abs_correlation": 0.9976296153993475
          },
          "paths_identical": false
        },
        "validation": {
          "cosine": {
            "count": 5523,
            "mean": 0.8460962176322937,
            "quantiles": [
              0.7609156966209412,
              0.8288106322288513,
              0.8419625163078308,
              0.8557126820087433,
              0.9342679381370544,
              0.9342679381370544
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 5523,
            "mean": 2.057811975479126,
            "quantiles": [
              1.6242172718048096,
              2.055796980857849,
              2.084105968475342,
              2.1133655309677124,
              2.155583047866821,
              2.2505605220794678
            ]
          },
          "zero_fraction_p1": 0.42490494296577946,
          "zero_fraction_p2": 0.017019735650914358,
          "candidate_correlation": {
            "cross_covariance": [
              [
                -0.0024181032164494742,
                -0.007203450633228274,
                -0.00882901277146147,
                -0.005161696303708948
              ],
              [
                0.036307538122974714,
                0.11497626555890134,
                0.15005120261684884,
                0.08567007608164746
              ],
              [
                0.07788428029788375,
                0.23614138823898315,
                0.30239510349756055,
                0.17411978136546752
              ],
              [
                -0.0019931252335087775,
                -0.005661415455910768,
                -0.006903219054652622,
                -0.00407576891629581
              ]
            ],
            "cross_correlation": [
              [
                -0.6955913501352566,
                -0.7026889472408026,
                -0.6680779397778077,
                -0.6808544770257028
              ],
              [
                0.9083402739973506,
                0.9754458539393883,
                0.9874767911939595,
                0.9827961167586076
              ],
              [
                0.9699188640981291,
                0.9972427949811528,
                0.9905946950999442,
                0.994297206028898
              ],
              [
                -0.7888510399802444,
                -0.7598513534346583,
                -0.7187001210268882,
                -0.7396946519256232
              ]
            ],
            "mean_abs_correlation": 0.847526404790276,
            "max_abs_correlation": 0.9972427949811528
          },
          "paths_identical": false
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 0.9935526548440563,
          "MSE": 0.001646269595481057,
          "cosine": {
            "count": 5523,
            "mean": 0.9997914057387748,
            "quantiles": [
              0.9970173385561176,
              0.9997344018891785,
              0.9998696886222911,
              0.9999468738190376,
              0.9999999665466643,
              0.9999999665466643
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "TIED": {
        "train": {
          "cosine": {
            "count": 6912,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              1.0,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 6912,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.45558449074074076,
          "zero_fraction_p2": 0.45558449074074076,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.00029852421517760484,
                -0.003009817690046443,
                -0.005905788913361778,
                0.0002590078937603954
              ],
              [
                -0.003009817690046443,
                0.06223581987921825,
                0.10134131187795443,
                -0.0026114013566300187
              ],
              [
                -0.005905788913361778,
                0.10134131187795443,
                0.17790802896999156,
                -0.005124026359246192
              ],
              [
                0.0002590078937603954,
                -0.0026114013566300187,
                -0.005124026359246192,
                0.00022472243663812836
              ]
            ],
            "cross_correlation": [
              [
                1.0000000000000584,
                -0.6982809597858052,
                -0.8103830775448011,
                0.9999999999999967
              ],
              [
                -0.6982809597858052,
                1.0000000000000024,
                0.9630936962955651,
                -0.6982809597857632
              ],
              [
                -0.8103830775448011,
                0.9630936962955651,
                0.9999999999999915,
                -0.8103830775447518
              ],
              [
                0.9999999999999967,
                -0.6982809597857632,
                -0.8103830775447518,
                0.9999999999999355
              ]
            ],
            "mean_abs_correlation": 0.8725527213695846,
            "max_abs_correlation": 1.0000000000000584
          },
          "paths_identical": true
        },
        "validation": {
          "cosine": {
            "count": 5523,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              1.0,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 5523,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.4659605286981713,
          "zero_fraction_p2": 0.4659605286981713,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.0002340042406978693,
                -0.00228830604740658,
                -0.004562049147164739,
                0.00020302857333733318
              ],
              [
                -0.00228830604740658,
                0.05250077323803229,
                0.08614223725823328,
                -0.001985397832016201
              ],
              [
                -0.004562049147164739,
                0.08614223725823328,
                0.15167748097309286,
                -0.003958160446500328
              ],
              [
                0.00020302857333733318,
                -0.001985397832016201,
                -0.003958160446500328,
                0.00017615322469567365
              ]
            ],
            "cross_correlation": [
              [
                0.9999999999999657,
                -0.6528589985132406,
                -0.7657509459923081,
                0.999999999999957
              ],
              [
                -0.6528589985132406,
                1.0000000000000064,
                0.9653231987737108,
                -0.6528589985132309
              ],
              [
                -0.7657509459923081,
                0.9653231987737108,
                1.0000000000000018,
                -0.7657509459922965
              ],
              [
                0.999999999999957,
                -0.6528589985132309,
                -0.7657509459922965,
                0.9999999999999337
              ]
            ],
            "mean_abs_correlation": 0.8503178859730872,
            "max_abs_correlation": 1.0000000000000064
          },
          "paths_identical": true
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 6912,
          "validation_candidates": 5523,
          "R2": 1.0,
          "MSE": 2.191528543950578e-31,
          "cosine": {
            "count": 5523,
            "mean": 0.9999999998450615,
            "quantiles": [
              0.9999998988904751,
              0.9999999800812776,
              0.9999999977254411,
              1.0000000206530473,
              1.000000048385736,
              1.000000092832824
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "DEPTH": {
        "train": {
          "first_R_norm": {
            "count": 6912,
            "mean": 5.294765949249268,
            "quantiles": [
              0.0,
              4.530188083648682,
              5.55750298500061,
              6.578900456428528,
              8.07832145690918,
              10.06013298034668
            ]
          },
          "second_R_norm": {
            "count": 6912,
            "mean": 4.683183670043945,
            "quantiles": [
              0.0,
              4.07092559337616,
              4.933954238891602,
              5.778587341308594,
              7.06102328300476,
              8.829322814941406
            ]
          },
          "hidden_change": {
            "count": 6912,
            "mean": 3.9871065616607666,
            "quantiles": [
              0.0,
              3.068807363510132,
              4.252413272857666,
              5.156204700469971,
              6.523440408706664,
              8.506413459777832
            ]
          },
          "before_after_cosine": {
            "count": 6912,
            "mean": 0.9818698167800903,
            "quantiles": [
              0.902442455291748,
              0.9727832525968552,
              0.9884055852890015,
              0.9942658096551895,
              1.0,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "first_R_norm": {
            "count": 5523,
            "mean": 5.308999538421631,
            "quantiles": [
              0.0,
              4.536649465560913,
              5.471442222595215,
              6.4611852169036865,
              8.028853321075438,
              9.931047439575195
            ]
          },
          "second_R_norm": {
            "count": 5523,
            "mean": 4.70973014831543,
            "quantiles": [
              0.0,
              4.069934606552124,
              4.878207206726074,
              5.696150779724121,
              7.000339317321776,
              8.690569877624512
            ]
          },
          "hidden_change": {
            "count": 5523,
            "mean": 4.442668914794922,
            "quantiles": [
              0.0,
              3.7883750200271606,
              4.607639312744141,
              5.440850019454956,
              6.743368768692016,
              8.445697784423828
            ]
          },
          "before_after_cosine": {
            "count": 5523,
            "mean": 0.9862397909164429,
            "quantiles": [
              0.9201102256774902,
              0.983070582151413,
              0.9907495379447937,
              0.9942954778671265,
              1.0,
              1.0000001192092896
            ]
          },
          "descriptive_populations": {
            "positive": {
              "first_R_norm": {
                "count": 263,
                "mean": 5.165011882781982,
                "quantiles": [
                  0.0,
                  4.4801928997039795,
                  5.582741737365723,
                  6.502197027206421,
                  7.81462345123291,
                  9.12368392944336
                ]
              },
              "second_R_norm": {
                "count": 263,
                "mean": 4.5566487312316895,
                "quantiles": [
                  0.0,
                  4.006782293319702,
                  4.970743179321289,
                  5.729299306869507,
                  6.7734130859374995,
                  7.92169713973999
                ]
              },
              "hidden_change": {
                "count": 263,
                "mean": 3.2382547855377197,
                "quantiles": [
                  0.0,
                  2.391945719718933,
                  3.236121892929077,
                  4.440342903137207,
                  5.936017370223998,
                  7.348071098327637
                ]
              }
            },
            "negative": {
              "first_R_norm": {
                "count": 5260,
                "mean": 5.316198825836182,
                "quantiles": [
                  0.0,
                  4.5384474992752075,
                  5.466057300567627,
                  6.452242970466614,
                  8.042283058166504,
                  9.931047439575195
                ]
              },
              "second_R_norm": {
                "count": 5260,
                "mean": 4.717384338378906,
                "quantiles": [
                  0.0,
                  4.0702890157699585,
                  4.872891902923584,
                  5.694222688674927,
                  7.012645483016969,
                  8.690569877624512
                ]
              },
              "hidden_change": {
                "count": 5260,
                "mean": 4.502889633178711,
                "quantiles": [
                  0.0,
                  3.8660532236099243,
                  4.652528762817383,
                  5.478383541107178,
                  6.778290557861328,
                  8.445697784423828
                ]
              }
            }
          }
        }
      }
    }
  ],
  "pubmed": [
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 0,
      "test_opened": false,
      "TWO": {
        "train": {
          "cosine": {
            "count": 73728,
            "mean": 0.9350053071975708,
            "quantiles": [
              0.40836745500564575,
              0.8683045506477356,
              0.9582580029964447,
              0.9871769696474075,
              0.9977603435516358,
              0.999997079372406
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 73728,
            "mean": 0.6922333240509033,
            "quantiles": [
              0.6151836514472961,
              0.6498338729143143,
              0.6632267236709595,
              0.6902546137571335,
              0.8300430774688721,
              0.8384233117103577
            ]
          },
          "zero_fraction_p1": 0.4074842664930556,
          "zero_fraction_p2": 0.2560696072048611,
          "candidate_correlation": {
            "cross_covariance": [
              [
                1.9812783632838502,
                2.4110872954411424,
                0.5301285651407536,
                -0.1442968394311696
              ],
              [
                2.605489863879556,
                3.219052230660047,
                0.8710877107655416,
                -0.1979235345923304
              ],
              [
                -0.0645166575492729,
                -0.08073549932924061,
                -0.026771029170376603,
                0.005716266827546455
              ],
              [
                -0.1026840985068496,
                -0.12849785281873838,
                -0.04260851539559766,
                0.009097955912594085
              ]
            ],
            "cross_correlation": [
              [
                0.9865325252275917,
                0.9965228754448896,
                0.4202365957330812,
                -0.9245579310662382
              ],
              [
                0.963800318072527,
                0.9884031644551932,
                0.5129869489868624,
                -0.9421206299108351
              ],
              [
                -0.8770976923510718,
                -0.9110643875629568,
                -0.5794125907299684,
                0.999999999999485
              ],
              [
                -0.8770976923509445,
                -0.9110643875628225,
                -0.5794125907298845,
                0.9999999999993369
              ]
            ],
            "mean_abs_correlation": 0.8418943956364806,
            "max_abs_correlation": 0.999999999999485
          },
          "paths_identical": false
        },
        "validation": {
          "cosine": {
            "count": 46536,
            "mean": 0.9553055167198181,
            "quantiles": [
              0.5203508734703064,
              0.9347858279943466,
              0.978246808052063,
              0.9924848526716232,
              0.9982514083385468,
              0.9999997615814209
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 46536,
            "mean": 0.6867703199386597,
            "quantiles": [
              0.6138279438018799,
              0.6496542543172836,
              0.6646480560302734,
              0.6871752291917801,
              0.8300430774688721,
              0.8300430774688721
            ]
          },
          "zero_fraction_p1": 0.42744326972666324,
          "zero_fraction_p2": 0.259557117070655,
          "candidate_correlation": {
            "cross_covariance": [
              [
                1.8642180057736861,
                2.215207790560706,
                0.3435819494530429,
                -0.12325757293211737
              ],
              [
                2.421328369427277,
                2.906939457856889,
                0.5588394856127252,
                -0.16559061562857566
              ],
              [
                -0.05668743573987356,
                -0.06876496926875796,
                -0.01704791634524967,
                0.004702682735985408
              ],
              [
                -0.09022318354245698,
                -0.10944567103187144,
                -0.027133301504269857,
                0.007484745113145264
              ]
            ],
            "cross_correlation": [
              [
                0.9900627134934312,
                0.9968332645362308,
                0.3563613192848403,
                -0.907113148750461
              ],
              [
                0.9734182535798954,
                0.9902020650194728,
                0.4387600644552694,
                -0.9224935960179238
              ],
              [
                -0.8698798843178424,
                -0.8940911055743858,
                -0.5109024596330731,
                0.9999999999993817
              ],
              [
                -0.8698798843185007,
                -0.8940911055750612,
                -0.5109024596334594,
                1.0000000000001377
              ]
            ],
            "mean_abs_correlation": 0.8203119577618354,
            "max_abs_correlation": 1.0000000000001377
          },
          "paths_identical": false
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9877806232097589,
          "MSE": 0.010878159223298482,
          "cosine": {
            "count": 46536,
            "mean": 0.9991163650614447,
            "quantiles": [
              0.9261332410300788,
              0.9991315221341608,
              0.999695437994504,
              0.9999325694657349,
              1.0000000231561799,
              1.0000000409378444
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "TIED": {
        "train": {
          "cosine": {
            "count": 73728,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              1.0,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 73728,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.4074842664930556,
          "zero_fraction_p2": 0.4074842664930556,
          "candidate_correlation": {
            "cross_covariance": [
              [
                2.9864800622825918,
                2.996300341384611,
                -0.10220827469412062,
                -0.15994564830315705
              ],
              [
                2.996300341384611,
                3.0155221513408668,
                -0.10220702379562159,
                -0.1599436907730849
              ],
              [
                -0.10220827469412062,
                -0.10220702379562159,
                0.004103633724107835,
                0.0064217731721371105
              ],
              [
                -0.15994564830315705,
                -0.1599436907730849,
                0.0064217731721371105,
                0.010049427762548694
              ]
            ],
            "cross_correlation": [
              [
                1.0000000000001616,
                0.9984452894408804,
                -0.9232556038207939,
                -0.9232556038200713
              ],
              [
                0.9984452894408804,
                1.0000000000002516,
                -0.9187877272363555,
                -0.9187877272356393
              ],
              [
                -0.9232556038207939,
                -0.9187877272363555,
                1.0000000000001088,
                0.9999999999993228
              ],
              [
                -0.9232556038200713,
                -0.9187877272356393,
                0.9999999999993228,
                0.9999999999985473
              ]
            ],
            "mean_abs_correlation": 0.9603164939440747,
            "max_abs_correlation": 1.0000000000002516
          },
          "paths_identical": true
        },
        "validation": {
          "cosine": {
            "count": 46536,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              1.0,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 46536,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.42744326972666324,
          "zero_fraction_p2": 0.42744326972666324,
          "candidate_correlation": {
            "cross_covariance": [
              [
                2.71889530154123,
                2.744584009797728,
                -0.08656210909976991,
                -0.13546097612826424
              ],
              [
                2.744584009797728,
                2.7774629709791374,
                -0.08711347509958725,
                -0.136323808345685
              ],
              [
                -0.08656210909976991,
                -0.08711347509958725,
                0.003375994867169717,
                0.005283091699899819
              ],
              [
                -0.13546097612826424,
                -0.136323808345685,
                0.005283091699899819,
                0.008267506026438328
              ]
            ],
            "cross_correlation": [
              [
                1.0000000000000173,
                0.9987485178680061,
                -0.9035052877554587,
                -0.9035052877561552
              ],
              [
                0.9987485178680061,
                1.0000000000001161,
                -0.8996225048290928,
                -0.8996225048297849
              ],
              [
                -0.9035052877554587,
                -0.8996225048290928,
                0.9999999999994093,
                1.0000000000001745
              ],
              [
                -0.9035052877561552,
                -0.8996225048297849,
                1.0000000000001745,
                1.0000000000009448
              ]
            ],
            "mean_abs_correlation": 0.9506255128798644,
            "max_abs_correlation": 1.0000000000009448
          },
          "paths_identical": true
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 1.0,
          "MSE": 2.5235492788994347e-30,
          "cosine": {
            "count": 46536,
            "mean": 1.0000000007639367,
            "quantiles": [
              0.9999998955961472,
              0.9999999820800717,
              1.0000000065095442,
              1.0000000174915464,
              1.0000000467248984,
              1.0000000948330159
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "DEPTH": {
        "train": {
          "first_R_norm": {
            "count": 73728,
            "mean": 5.639826774597168,
            "quantiles": [
              0.0,
              5.127140641212463,
              6.414926290512085,
              7.438908696174622,
              9.227841520309447,
              19.543380737304688
            ]
          },
          "second_R_norm": {
            "count": 73728,
            "mean": 5.047731876373291,
            "quantiles": [
              0.0,
              4.619279861450195,
              5.7434844970703125,
              6.648388743400574,
              8.231974458694458,
              17.36345863342285
            ]
          },
          "hidden_change": {
            "count": 73728,
            "mean": 4.324159622192383,
            "quantiles": [
              0.0,
              2.7395161390304565,
              4.953080654144287,
              6.080145001411438,
              7.712730836868285,
              16.408599853515625
            ]
          },
          "before_after_cosine": {
            "count": 73728,
            "mean": 0.9133077263832092,
            "quantiles": [
              0.5441511273384094,
              0.8476033508777618,
              0.9489584863185883,
              0.9893774837255478,
              1.0,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "first_R_norm": {
            "count": 46536,
            "mean": 6.115152835845947,
            "quantiles": [
              0.0,
              5.583191394805908,
              6.708292484283447,
              7.749366879463196,
              9.608692407608032,
              19.350406646728516
            ]
          },
          "second_R_norm": {
            "count": 46536,
            "mean": 5.461802959442139,
            "quantiles": [
              0.0,
              4.999145269393921,
              5.989879846572876,
              6.91156268119812,
              8.570374250411987,
              17.14727783203125
            ]
          },
          "hidden_change": {
            "count": 46536,
            "mean": 4.932341575622559,
            "quantiles": [
              0.0,
              4.329375982284546,
              5.4251790046691895,
              6.363192200660706,
              7.969940900802612,
              15.671765327453613
            ]
          },
          "before_after_cosine": {
            "count": 46536,
            "mean": 0.9440918564796448,
            "quantiles": [
              0.560957133769989,
              0.9254036098718643,
              0.9733313918113708,
              0.9895210266113281,
              1.0,
              1.0000001192092896
            ]
          },
          "descriptive_populations": {
            "positive": {
              "first_R_norm": {
                "count": 2216,
                "mean": 5.134121417999268,
                "quantiles": [
                  0.0,
                  4.2487804889678955,
                  6.122718095779419,
                  7.1348501443862915,
                  8.727864265441895,
                  15.577569961547852
                ]
              },
              "second_R_norm": {
                "count": 2216,
                "mean": 4.606919288635254,
                "quantiles": [
                  0.0,
                  3.8697983026504517,
                  5.494831562042236,
                  6.392959952354431,
                  7.805063724517822,
                  13.965716361999512
                ]
              },
              "hidden_change": {
                "count": 2216,
                "mean": 3.662618637084961,
                "quantiles": [
                  0.0,
                  1.9466591775417328,
                  3.803395986557007,
                  5.671993255615234,
                  7.479047894477844,
                  13.633419036865234
                ]
              }
            },
            "negative": {
              "first_R_norm": {
                "count": 44320,
                "mean": 6.164204120635986,
                "quantiles": [
                  0.0,
                  5.6295775175094604,
                  6.73721170425415,
                  7.777275919914246,
                  9.6406774520874,
                  19.350406646728516
                ]
              },
              "second_R_norm": {
                "count": 44320,
                "mean": 5.504546642303467,
                "quantiles": [
                  0.0,
                  5.039348006248474,
                  6.013830900192261,
                  6.935037851333618,
                  8.59953474998474,
                  17.14727783203125
                ]
              },
              "hidden_change": {
                "count": 44320,
                "mean": 4.9958271980285645,
                "quantiles": [
                  0.0,
                  4.428804159164429,
                  5.461563587188721,
                  6.384437799453735,
                  7.989367270469663,
                  15.671765327453613
                ]
              }
            }
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 1,
      "test_opened": false,
      "TWO": {
        "train": {
          "cosine": {
            "count": 73728,
            "mean": 0.5215375423431396,
            "quantiles": [
              0.0,
              0.0,
              0.7115584313869476,
              0.8984106779098511,
              0.9715872824192044,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 73728,
            "mean": 0.23269051313400269,
            "quantiles": [
              0.0,
              0.0,
              0.06537520885467529,
              0.16970586404204369,
              1.0005199909210205,
              1.0005199909210205
            ]
          },
          "zero_fraction_p1": 0.4572007921006944,
          "zero_fraction_p2": 0.6498989529079862,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.010395626284085694,
                0.012851253796129418,
                0.007775673311577407,
                0.009243239318669126
              ],
              [
                0.011249159363502086,
                0.013906401843226947,
                0.008413989322179134,
                0.010002121486431625
              ],
              [
                -0.007393415785732709,
                -0.009140293652523314,
                -0.004910830393983167,
                -0.006389367076485879
              ],
              [
                0.005807042287584777,
                0.007178780968149328,
                0.004805200962516703,
                0.005314281950570527
              ]
            ],
            "cross_correlation": [
              [
                0.9999890795113389,
                0.9999896411504359,
                0.9729881241389755,
                0.9950159095011416
              ],
              [
                0.999982138418155,
                0.9999823856347554,
                0.9729691379350217,
                0.9950056047558912
              ],
              [
                -0.6258862160269616,
                -0.6259156454158284,
                -0.5407918360675219,
                -0.6052981195848822
              ],
              [
                0.857979763802459,
                0.8579819687945544,
                0.9235460315022426,
                0.8786742045199394
              ]
            ],
            "mean_abs_correlation": 0.8657497379225065,
            "max_abs_correlation": 0.9999896411504359
          },
          "paths_identical": false
        },
        "validation": {
          "cosine": {
            "count": 46536,
            "mean": 0.43009498715400696,
            "quantiles": [
              0.0,
              0.0,
              0.5140915215015411,
              0.873330608010292,
              0.9583739340305328,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 46536,
            "mean": 0.18469645082950592,
            "quantiles": [
              0.0,
              0.0,
              0.02744185645133257,
              0.13622459024190903,
              1.0005199909210205,
              1.0005199909210205
            ]
          },
          "zero_fraction_p1": 0.4699909747292419,
          "zero_fraction_p2": 0.7084031717380093,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.008516663224890808,
                0.01052846080156,
                0.006514690047754514,
                0.007599356646673814
              ],
              [
                0.009215899200855204,
                0.011392871620204009,
                0.007049489164972343,
                0.008223244757914886
              ],
              [
                -0.0050149755006560735,
                -0.006199921553700707,
                -0.0034053216139435954,
                -0.0043411975763120525
              ],
              [
                0.004997963232362665,
                0.006178614113127897,
                0.004216952795493611,
                0.004592294291467487
              ]
            ],
            "cross_correlation": [
              [
                0.9999865284405934,
                0.9999865955884694,
                0.9758910776371295,
                0.9951372980957146
              ],
              [
                0.9999777370938907,
                0.9999779821873236,
                0.9758727182982407,
                0.9951243061633627
              ],
              [
                -0.5610934553144491,
                -0.5611218761981557,
                -0.48607964676511745,
                -0.5416982607916158
              ],
              [
                0.8385339609457344,
                0.838539046756692,
                0.90262893931517,
                0.859288130832224
              ]
            ],
            "mean_abs_correlation": 0.8456835975264927,
            "max_abs_correlation": 0.9999865955884694
          },
          "paths_identical": false
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.994441408871847,
          "MSE": 4.4775629826133966e-05,
          "cosine": {
            "count": 46536,
            "mean": 0.5452843435132664,
            "quantiles": [
              0.0,
              0.0,
              0.960192831208695,
              0.9766790740904183,
              1.0000000868250194,
              1.0000000868250194
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "TIED": {
        "train": {
          "cosine": {
            "count": 73728,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 73728,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.656982421875,
          "zero_fraction_p2": 0.656982421875,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.006372184220585217,
                -0.00668721694996027,
                0.0,
                -0.007315224468017896
              ],
              [
                -0.00668721694996027,
                0.01330060694761897,
                0.0,
                0.01454968877348731
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.007315224468017896,
                0.01454968877348731,
                0.0,
                0.015916073923471545
              ]
            ],
            "cross_correlation": [
              [
                1.000000000000097,
                -0.7263827495258698,
                0.0,
                -0.7263827495257948
              ],
              [
                -0.7263827495258698,
                1.0000000000009257,
                0.0,
                1.0000000000008213
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.7263827495257948,
                1.0000000000008213,
                0.0,
                1.0000000000007174
              ]
            ],
            "mean_abs_correlation": 0.49409568738166953,
            "max_abs_correlation": 1.0000000000009257
          },
          "paths_identical": true
        },
        "validation": {
          "cosine": {
            "count": 46536,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 46536,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.6774432697266632,
          "zero_fraction_p2": 0.6774432697266632,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.005978283651663495,
                -0.005668804325422961,
                0.0,
                -0.006201171042609289
              ],
              [
                -0.005668804325422961,
                0.010896584941637255,
                0.0,
                0.011919901115720926
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.006201171042609289,
                0.011919901115720926,
                0.0,
                0.013039318591061144
              ]
            ],
            "cross_correlation": [
              [
                0.9999999999999736,
                -0.7023571428243114,
                0.0,
                -0.7023571428241333
              ],
              [
                -0.7023571428243114,
                1.0000000000002545,
                0.0,
                0.9999999999999919
              ],
              [
                0.0,
                0.0,
                0.0,
                0.0
              ],
              [
                -0.7023571428241333,
                0.9999999999999919,
                0.0,
                0.9999999999997475
              ]
            ],
            "mean_abs_correlation": 0.48808928570605303,
            "max_abs_correlation": 1.0000000000002545
          },
          "paths_identical": true
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 1.0,
          "MSE": 5.933752304097333e-32,
          "cosine": {
            "count": 46536,
            "mean": 1.0000000004735268,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0000000032631489,
              1.0000000032631489
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "DEPTH": {
        "train": {
          "first_R_norm": {
            "count": 73728,
            "mean": 4.6478729248046875,
            "quantiles": [
              0.0,
              4.351461172103882,
              5.267900466918945,
              6.110028386116028,
              7.560883712768552,
              16.677074432373047
            ]
          },
          "second_R_norm": {
            "count": 73728,
            "mean": 3.6009128093719482,
            "quantiles": [
              0.0,
              3.384478211402893,
              4.085725784301758,
              4.728857159614563,
              5.83765320777893,
              12.81709098815918
            ]
          },
          "hidden_change": {
            "count": 73728,
            "mean": 2.6181254386901855,
            "quantiles": [
              0.0,
              0.948094978928566,
              3.105769157409668,
              3.937010169029236,
              4.968486785888672,
              11.005810737609863
            ]
          },
          "before_after_cosine": {
            "count": 73728,
            "mean": 0.9434335231781006,
            "quantiles": [
              0.4140164256095886,
              0.9193158000707626,
              0.9799290597438812,
              0.9945549815893173,
              1.0,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "first_R_norm": {
            "count": 46536,
            "mean": 4.98937463760376,
            "quantiles": [
              0.0,
              4.626522660255432,
              5.458280563354492,
              6.299074649810791,
              7.788899660110474,
              14.166635513305664
            ]
          },
          "second_R_norm": {
            "count": 46536,
            "mean": 3.855999708175659,
            "quantiles": [
              0.0,
              3.585675060749054,
              4.22151517868042,
              4.864281177520752,
              5.998299479484558,
              10.854820251464844
            ]
          },
          "hidden_change": {
            "count": 46536,
            "mean": 3.1713459491729736,
            "quantiles": [
              0.0,
              2.7589516639709473,
              3.540259838104248,
              4.160285830497742,
              5.163782477378845,
              9.321221351623535
            ]
          },
          "before_after_cosine": {
            "count": 46536,
            "mean": 0.9623338580131531,
            "quantiles": [
              0.43153882026672363,
              0.9601699858903885,
              0.9828831851482391,
              0.9922161102294922,
              1.0,
              1.0000001192092896
            ]
          },
          "descriptive_populations": {
            "positive": {
              "first_R_norm": {
                "count": 2216,
                "mean": 4.281588077545166,
                "quantiles": [
                  0.0,
                  3.887229025363922,
                  5.074661016464233,
                  5.885378956794739,
                  7.269606232643127,
                  10.798274993896484
                ]
              },
              "second_R_norm": {
                "count": 2216,
                "mean": 3.3278372287750244,
                "quantiles": [
                  0.0,
                  3.0430063009262085,
                  3.9561662673950195,
                  4.576658606529236,
                  5.616090893745422,
                  8.37872314453125
                ]
              },
              "hidden_change": {
                "count": 2216,
                "mean": 2.0179522037506104,
                "quantiles": [
                  0.0,
                  0.6476752460002899,
                  1.7021237015724182,
                  3.519083023071289,
                  4.693602442741394,
                  7.207401275634766
                ]
              }
            },
            "negative": {
              "first_R_norm": {
                "count": 44320,
                "mean": 5.024764060974121,
                "quantiles": [
                  0.0,
                  4.654045104980469,
                  5.476504802703857,
                  6.313444137573242,
                  7.8047902345657345,
                  14.166635513305664
                ]
              },
              "second_R_norm": {
                "count": 44320,
                "mean": 3.8824074268341064,
                "quantiles": [
                  0.0,
                  3.6050301790237427,
                  4.233877658843994,
                  4.874264121055603,
                  6.014417076110838,
                  10.854820251464844
                ]
              },
              "hidden_change": {
                "count": 44320,
                "mean": 3.229015588760376,
                "quantiles": [
                  0.0,
                  2.850335717201233,
                  3.569572925567627,
                  4.178776264190674,
                  5.175927734375,
                  9.321221351623535
                ]
              }
            }
          }
        }
      }
    },
    {
      "state": "COMPLETE",
      "dataset": "pubmed",
      "seed": 2,
      "test_opened": false,
      "TWO": {
        "train": {
          "cosine": {
            "count": 73728,
            "mean": 0.8219333291053772,
            "quantiles": [
              0.7448531985282898,
              0.8307964652776718,
              0.8389742076396942,
              0.8427567034959793,
              0.8460954993963241,
              0.851329505443573
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 73728,
            "mean": 1.2889323234558105,
            "quantiles": [
              0.7418285608291626,
              1.4010573327541351,
              1.4102683067321777,
              1.417190134525299,
              1.4272986948490143,
              1.463099479675293
            ]
          },
          "zero_fraction_p1": 0.4537590874565972,
          "zero_fraction_p2": 0.046240912543402776,
          "candidate_correlation": {
            "cross_covariance": [
              [
                -0.04781775765667126,
                -0.08055583056435582,
                -0.12606617843085705,
                -0.07573350457976623
              ],
              [
                1.0660173348544684,
                1.798922602418304,
                2.8062392624563213,
                1.6822288083975658
              ],
              [
                1.168784309029562,
                1.9607346530279928,
                3.0202088972937764,
                1.8170595085134447
              ],
              [
                -0.04614305665013981,
                -0.07773455794223239,
                -0.12165101623476283,
                -0.0730811222313816
              ]
            ],
            "cross_correlation": [
              [
                -0.9055044410086623,
                -0.9148582812294752,
                -0.9254171226258964,
                -0.9261859255335618
              ],
              [
                0.9795551108661713,
                0.9913626492669229,
                0.9996014319024246,
                0.9982939032335271
              ],
              [
                0.9934070784610504,
                0.9994640280884476,
                0.9951016017501189,
                0.9974032363939591
              ],
              [
                -0.905504441008382,
                -0.914858281229193,
                -0.9254171226256098,
                -0.9261859255332753
              ]
            ],
            "mean_abs_correlation": 0.9561325362972923,
            "max_abs_correlation": 0.9996014319024246
          },
          "paths_identical": false
        },
        "validation": {
          "cosine": {
            "count": 46536,
            "mean": 0.8268587589263916,
            "quantiles": [
              0.7448531985282898,
              0.8357203453779221,
              0.8406736254692078,
              0.843511551618576,
              0.8463394939899445,
              0.8510631322860718
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 46536,
            "mean": 1.3162610530853271,
            "quantiles": [
              0.7418285608291626,
              1.4042910635471344,
              1.4115259051322937,
              1.417909175157547,
              1.4278095066547394,
              1.4576423168182373
            ]
          },
          "zero_fraction_p1": 0.4637216348633316,
          "zero_fraction_p2": 0.036278365136668385,
          "candidate_correlation": {
            "cross_covariance": [
              [
                -0.04141222096914788,
                -0.06858872022220915,
                -0.10458648615709938,
                -0.06337975916719878
              ],
              [
                0.9813503337786469,
                1.6302350055960904,
                2.4792137965792267,
                1.4978761664605988
              ],
              [
                1.0933237558791749,
                1.8104426734348336,
                2.728629837363877,
                1.652447426213212
              ],
              [
                -0.03996185835202806,
                -0.06618656662024468,
                -0.10092359809583865,
                -0.061160036794746166
              ]
            ],
            "cross_correlation": [
              [
                -0.8881057266990441,
                -0.8919054351679536,
                -0.8995271102571312,
                -0.9013340209696585
              ],
              [
                0.9865642738888108,
                0.993759943977663,
                0.9995806189214521,
                0.9985647978312585
              ],
              [
                0.9954941773880588,
                0.9995503610705477,
                0.9964077580781417,
                0.99773825014139
              ],
              [
                -0.8881057266995978,
                -0.891905435168508,
                -0.8995271102576904,
                -0.9013340209702181
              ]
            ],
            "mean_abs_correlation": 0.9455877979679452,
            "max_abs_correlation": 0.9995806189214521
          },
          "paths_identical": false
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 0.9987331815784016,
          "MSE": 0.0022984643979384067,
          "cosine": {
            "count": 46536,
            "mean": 0.9999209252592481,
            "quantiles": [
              0.9979343562549765,
              0.9999001598077352,
              0.9999629379316617,
              0.999991068657899,
              0.9999999608121327,
              1.0000000583088293
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "TIED": {
        "train": {
          "cosine": {
            "count": 73728,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              1.0,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 73728,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.4537590874565972,
          "zero_fraction_p2": 0.4537590874565972,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.004962990484519634,
                -0.08773870928189768,
                -0.11448709982408008,
                0.004748929695541469
              ],
              [
                -0.08773870928189768,
                1.826328280675048,
                2.4377126300137775,
                -0.08395441483454914
              ],
              [
                -0.11448709982408008,
                2.4377126300137775,
                3.371044953744398,
                -0.10954910951509005
              ],
              [
                0.004748929695541469,
                -0.08395441483454914,
                -0.10954910951509005,
                0.004544101650716386
              ]
            ],
            "cross_correlation": [
              [
                0.9999999999994021,
                -0.9215737542578895,
                -0.8851208287841889,
                1.0000000000002476
              ],
              [
                -0.9215737542578895,
                0.9999999999997827,
                0.9824508061688,
                -0.9215737542586633
              ],
              [
                -0.8851208287841889,
                0.9824508061688,
                0.999999999999967,
                -0.885120828784932
              ],
              [
                1.0000000000002476,
                -0.9215737542586633,
                -0.885120828784932,
                1.0000000000010845
              ]
            ],
            "mean_abs_correlation": 0.9494799965318549,
            "max_abs_correlation": 1.0000000000010845
          },
          "paths_identical": true
        },
        "validation": {
          "cosine": {
            "count": 46536,
            "mean": 1.0,
            "quantiles": [
              0.9999998807907104,
              1.0,
              1.0,
              1.0,
              1.0000001192092896,
              1.0000001192092896
            ]
          },
          "norm_ratio_p2_p1": {
            "count": 46536,
            "mean": 1.0,
            "quantiles": [
              1.0,
              1.0,
              1.0,
              1.0,
              1.0,
              1.0
            ]
          },
          "zero_fraction_p1": 0.4637216348633316,
          "zero_fraction_p2": 0.4637216348633316,
          "candidate_correlation": {
            "cross_covariance": [
              [
                0.004084131309844653,
                -0.0731236058466812,
                -0.09903136370717233,
                0.003907976958309457
              ],
              [
                -0.0731236058466812,
                1.635628255350567,
                2.262714601794674,
                -0.06996968145184412
              ],
              [
                -0.09903136370717233,
                2.262714601794674,
                3.211707592085524,
                -0.09476000112550588
              ],
              [
                0.003907976958309457,
                -0.06996968145184412,
                -0.09476000112550588,
                0.003739420392744052
              ]
            ],
            "cross_correlation": [
              [
                1.0000000000007143,
                -0.8946753018336113,
                -0.8646790007211406,
                1.0000000000000442
              ],
              [
                -0.8946753018336113,
                1.0000000000000748,
                0.9872325774768532,
                -0.8946753018330131
              ],
              [
                -0.8646790007211406,
                0.9872325774768532,
                1.0000000000000249,
                -0.8646790007205617
              ],
              [
                1.0000000000000442,
                -0.8946753018330131,
                -0.8646790007205617,
                0.9999999999993701
              ]
            ],
            "mean_abs_correlation": 0.9382426478231645,
            "max_abs_correlation": 1.0000000000007143
          },
          "paths_identical": true
        },
        "p2_from_p1_probe": {
          "state": "COMPLETE",
          "train_candidates": 73728,
          "validation_candidates": 46536,
          "R2": 1.0,
          "MSE": 6.370521241779652e-29,
          "cosine": {
            "count": 46536,
            "mean": 1.0000000000986276,
            "quantiles": [
              0.9999999011604386,
              0.9999999815635923,
              1.0000000009939436,
              1.0000000183584226,
              1.000000048053574,
              1.0000001005968457
            ]
          },
          "fit": "ordinary least squares float64 with intercept; training only"
        }
      },
      "DEPTH": {
        "train": {
          "first_R_norm": {
            "count": 73728,
            "mean": 6.463127136230469,
            "quantiles": [
              0.0,
              5.942465424537659,
              7.407611846923828,
              8.54722285270691,
              10.404342699050902,
              21.37598419189453
            ]
          },
          "second_R_norm": {
            "count": 73728,
            "mean": 4.87000846862793,
            "quantiles": [
              0.0,
              4.555294990539551,
              5.593863487243652,
              6.415892958641052,
              7.744815349578857,
              15.704020500183105
            ]
          },
          "hidden_change": {
            "count": 73728,
            "mean": 3.0969691276550293,
            "quantiles": [
              0.0,
              2.1447455286979675,
              3.3626081943511963,
              4.444593071937561,
              5.7640815496444695,
              11.686004638671875
            ]
          },
          "before_after_cosine": {
            "count": 73728,
            "mean": 0.929330587387085,
            "quantiles": [
              0.19892065227031708,
              0.8994639068841934,
              0.9654882848262787,
              0.9839857816696167,
              1.0,
              1.0000001192092896
            ]
          }
        },
        "validation": {
          "first_R_norm": {
            "count": 46536,
            "mean": 6.887897491455078,
            "quantiles": [
              0.0,
              6.30415153503418,
              7.595975399017334,
              8.769640922546387,
              10.720525979995728,
              20.600502014160156
            ]
          },
          "second_R_norm": {
            "count": 46536,
            "mean": 5.147436141967773,
            "quantiles": [
              0.0,
              4.766412138938904,
              5.684855699539185,
              6.530835509300232,
              7.929413676261902,
              15.1093111038208
            ]
          },
          "hidden_change": {
            "count": 46536,
            "mean": 3.586667537689209,
            "quantiles": [
              0.0,
              3.038886547088623,
              3.916747570037842,
              4.692150115966797,
              5.920572400093079,
              10.89977741241455
            ]
          },
          "before_after_cosine": {
            "count": 46536,
            "mean": 0.9326930642127991,
            "quantiles": [
              0.2084120213985443,
              0.911045104265213,
              0.9638673365116119,
              0.9831614047288895,
              1.0,
              1.0000001192092896
            ]
          },
          "descriptive_populations": {
            "positive": {
              "first_R_norm": {
                "count": 2216,
                "mean": 6.007395267486572,
                "quantiles": [
                  0.0,
                  5.129838585853577,
                  7.2407002449035645,
                  8.325217723846436,
                  10.006355047225952,
                  15.514532089233398
                ]
              },
              "second_R_norm": {
                "count": 2216,
                "mean": 4.575151443481445,
                "quantiles": [
                  0.0,
                  4.041017770767212,
                  5.525660514831543,
                  6.313359498977661,
                  7.559905052185059,
                  11.63375186920166
                ]
              },
              "hidden_change": {
                "count": 2216,
                "mean": 2.5661888122558594,
                "quantiles": [
                  0.0,
                  1.788258045911789,
                  2.4329516887664795,
                  3.817391514778137,
                  5.5989261865615845,
                  8.611393928527832
                ]
              }
            },
            "negative": {
              "first_R_norm": {
                "count": 44320,
                "mean": 6.931922435760498,
                "quantiles": [
                  0.0,
                  6.340241551399231,
                  7.613786220550537,
                  8.7899169921875,
                  10.751237726211547,
                  20.600502014160156
                ]
              },
              "second_R_norm": {
                "count": 44320,
                "mean": 5.176050186157227,
                "quantiles": [
                  0.0,
                  4.784758687019348,
                  5.692622423171997,
                  6.540271282196045,
                  7.946839904785156,
                  15.1093111038208
                ]
              },
              "hidden_change": {
                "count": 44320,
                "mean": 3.6376917362213135,
                "quantiles": [
                  0.0,
                  3.143672466278076,
                  3.9506641626358032,
                  4.710569858551025,
                  5.932716274261474,
                  10.89977741241455
                ]
              }
            }
          }
        }
      }
    }
  ]
}

Per-epoch dynamics are in10_OPTIMIZATION_DYNAMICS.json. Logs, scores and checkpoints remain archived under executions. No information or new function family is introduced by linear duplicated slots. Numerical equivalence and optimizer-trajectory identity are explicitly separate. No Innovation2 promotion absent strict structural gates.
TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
