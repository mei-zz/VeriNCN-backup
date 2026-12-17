# 2026-10-22 服务器空间释放备份

范围仅为 `/home/ubuntu/DCDLP-main` 中的历史实验产物及本批无效的广播评分文件。数据集、源码、mei_env、当前PAPER_OGBL_COLLAB输入与特征依赖、RESP_SET共享内存事件库和当前有效权重保留。

`VERIFIED_BACKUP_MANIFEST.json` 逐文件列出远端相对路径、本地副本路径、字节数和SHA256。已有完全相同的本地副本会直接复用，因此备份可能位于E:/Z的其他既有归档；本次新迁移文件位于 `files/`。请一起保留清单指向的既有本地归档。

权重、评分和实验输出只有在本地字节数与SHA256匹配、服务器再次复核一致后才删除。旧的可重建特征/负采样缓存按 removal_basis 字段直接清理，源代码及原始数据保留；这类条目 local_backup=null、verified=false，不代表实验结果未备份。不做目录递归删除。完成数量与释放字节数见 `CLEANUP_COMPLETE.json`。当前RESP_SET错误评分保留为故障证据，不能用作科学指标；正确分数位于本批analysis_20261022/corrected_validation_v1。
