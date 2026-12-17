# VeriNCN-backup

VeriNCN 项目工程备份仓库：保留项目代码、notebook、配置与文档，排除数据集、模型权重、大图片集、压缩包与密钥文件。

## 来源与筛选

- 来源：Google Drive `Z-VeriNCN备份/Z` 解压目录（`extracted/`，共 21289 个文件，3450.6 MB）
- 筛选规则：保留代码/notebook/配置/文档及 <=100KB 的小型 csv/tsv；排除数据集（parquet/npz/npy/jsonl/mat 等）、模型权重（pt/pth/ckpt/safetensors/bin/pkl 等）、压缩包（zip/gz/tgz/whl 等）、大图片集目录中的图片、>1MB 的大型 JSON 结果转储、日志/缓存等杂项、单文件 >100MB、以及密钥/凭据文件。
- 本仓库仅包含筛选后的项目文件，数据与权重请从原始备份或发布渠道获取。

## 统计

- 入库文件数：**15802**（含本 README）
- 入库总大小：**427.05 MB**
- 排除文件数：**5488**（3023.55 MB，含密钥文件 6 个）
- 一级目录数：**237**

### 入库类别

| 类别 | 文件数 | 大小 (MB) |
|---|---:|---:|
| code | 1375 | 15.44 |
| config | 9662 | 139.73 |
| docs | 2849 | 222.52 |
| small_table | 1792 | 16.92 |
| images | 121 | 32.43 |
| other | 2 | 0.00 |

### 排除原因

| 原因 | 文件数 | 大小 (MB) |
|---|---:|---:|
| weights | 311 | 971.12 |
| dataset | 3139 | 683.88 |
| archive | 99 | 679.14 |
| large_csv | 195 | 159.55 |
| oversize | 1 | 136.15 |
| noext_binary | 54 | 133.74 |
| large_json | 43 | 127.88 |
| image_set | 762 | 127.03 |
| junk | 878 | 4.68 |

### 已剔除的密钥/凭据文件（不打印内容）

| 文件路径 | 大小 (字节) | 命中类型 |
|---|---:|---|
| `060_drive-download/.env` | 44 | assign |
| `108_innovation2/innovation2/MERI_V22/RUN_MANIFEST.json` | 1341 | json_token |
| `151_drive-download/.env` | 43 | assign |
| `177_drive-download/OFFICIAL_LP_FOLDER_LISTING.html` | 385036 | google_key |
| `_loose/035_env` | 78 | assign |
| `_loose/049_env` | 79 | assign |

## 说明

- 本仓库由 `filter_repo.py` 从本地解压备份自动筛选生成；未推送远程。
- 原始目录 `_loose/` 中的零散下载文件按原名保留在 `_loose/` 下。
