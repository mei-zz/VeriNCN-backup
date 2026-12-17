import json
from pathlib import Path
from statistics import mean,stdev
from datetime import datetime
base=Path('/home/collaborator/jsc_ncn_v2/runs/formal_40_v1')
root=Path('research/runs')
def load(p):return json.loads(p.read_text())
def h(d):return 100*d['val']['hits100']
print('# JSC-NCN 验证比较快照')
print()
print('服务器时间 '+datetime.now().astimezone().isoformat(timespec='seconds')+'。所有数值为验证。B0/B6 是原 40 个链接轮，B6 另有 5 个恢复轮。v3 从各自 B0 验证选定检查点短续训。')
print()
print('| 批次 | 数据集/seed | 方案 | Hits@100 | Δ B0 (pp) | 末轮 Hits@100 | 训练秒 | 推理边/s | 峰值 MiB |')
print('|---|---|---|---:|---:|---:|---:|---:|---:|')
groups={}
for batch,folder in [('v2',base),('pilot2',root/'pilot2'),('lr40',root/'lr40'),('screen2_r1',root/'screen2_r1')]:
 for p in sorted(folder.glob('*/summary.json')):
  s=load(p)
  ds,arm,seed=p.parent.name.split('_',1)[0],p.parent.name.split('_',1)[1].rsplit('_s',1)[0],p.parent.name.rsplit('_s',1)[-1]
  bp=base/f'{ds}_B0_s{seed}'/'summary.json'
  if not bp.exists():continue
  delta=h(s)-h(load(bp))
  val_file=p.parent/'val.jsonl'
  last=json.loads(val_file.read_text().splitlines()[-1])['hits100']*100
  rate=s.get('val_edges_per_second')
  peak=s.get('peak_allocated_mib')
  print(f'| {batch} | {ds}/{seed} | {arm} | {h(s):.2f} | {delta:+.2f} | {last:.2f} | {s["train_seconds"]:.2f} | {rate:.0f} | {peak:.1f} |')
  groups.setdefault((batch,ds,arm),[]).append((seed,delta,h(s)))
print('\n| 批次 | 数据集 | 方案 | n | Hits@100 均值 ± SD | 逐 seed 配对差 (pp) |')
print('|---|---|---|---:|---:|---|')
for key, rows in groups.items():
 if len(rows)>1:
  vals=[q[2] for q in rows]
  print(f"| {' | '.join(key)} | {len(rows)} | {mean(vals):.2f} ± {stdev(vals):.2f} | "+", ".join(f"{seed}: {delta:+.2f}" for seed,delta,_ in rows)+" |")
print('\n屏蔽诊断与分组、逐候选采样见运行工件。旧 B0 至 B9 队列继续验证，测试锁与测试完成文件当前为 '
      +str(sum(1 for p in base.glob('**/test_once.json'))+int((base/'test_lock.json').exists()))+'。')

