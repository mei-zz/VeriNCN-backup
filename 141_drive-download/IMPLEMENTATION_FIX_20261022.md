# Collab RESP_SET 评估广播 bug 与修复（2026-10-22）

## 现象

- `L3_RESP_SET_COLLAB100` 的 `Wrapped.forward` 返回 `base + response(...)`，其中 `base` 形状 `(B,1)`、`response` 形状 `(B,)`，PyTorch 广播成 `(B,B)`。
- `eval_ncnc` 调用 `pred(...)`（即 `forward`）而不是 `multidomainforward`，因此 RESP_SET 的 epoch-20 validation 数组变成 `positive=(61296272,)`、`negative=(102163456,)`，而不是 `(60084,)`/`(100000,)`。
- M0 不受影响（无 response 分支）；训练 loss 走 `multidomainforward`，其中已有 `reshape`，因此训练本身未受影响。
- 该 bug 会让 RESP_SET/RAW_SET/MIX/RG 的 collab 评估全部无效；旧归档中没有已发布的 RESP_SET collab 结果，因此不污染历史数字。

## 修复

```python
def forward(self,x,adj,edge,*args,**kw):
    base=self.old(x,adj,edge,*args,**kw)
    if self.response is None:return base
    out=base+self.response(self.bank.batch(edge)).reshape(base.shape)
    assert out.shape==base.shape,(out.shape,base.shape)
    return out
```

- 同时修复 `runner.py` 与 `runner_mix.py`；`runner_mix.py` 的 head 分支也加 shape assert。
- 自检：8 条边输入，输出 `(8,1)`；RESP_SET/MIX_SET/RG_SET 三种 arm 均通过。
- 已把受影响的 `validation_epoch20.npz`（541MB，广播产物）移到 `invalid_pre_forward_fix/`，不删除证据。
- 重启 collab 调度器；从头重跑受影响的 fits（无 result.json，安全）。

## 教训

- 评估路径与训练路径必须走同一个 shape 约定；对加性头，所有 `forward`/`multidomainforward` 都要显式 reshape 并 assert。
- validation 数组大小应与 official validation 正/负例数完全一致；加载后立即 assert，不要等到指标计算。
- 后续所有新 arm 在 smoke 中增加“forward shape”检查，而不只是训练 loss。
