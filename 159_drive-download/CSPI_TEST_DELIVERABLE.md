# CSPI same-protocol official test 缁撴灉锛?026-11-15锛?
## 0. 缁撹

- **CSPI exact 灏辨槸浣犵殑瀹屾暣鏋舵瀯**锛歂CNC/GCN host + B0 40 + B2/B3/D/R anchor + 鍥哄畾 K=12 鍊欓€?+ 鍙備笌鍙橀噺 + unary/pair/coverage/triad + 姝ｈ礋涓ょ被 partition + exact logZ 宸?+ B2 route銆俥xact 鏄帹鐞嗗櫒锛沵eanfield 鏄悓涓€鍔垮嚱鏁扮殑杩戜技鐗堟湰銆?- **鏈 test 浣跨敤瀹樻柟 NCNC test split**锛欳ora 1055 姝ｄ緥/1055 璐熶緥锛孋iteseer 910/910锛孭ubMed 8864/8864锛泃rain graph inference锛? seeds锛涘浐瀹?checkpoint锛涗竴娆℃€ц瘎浼帮紝鏃?test 璋冨弬銆?- **CSPI exact 鐩稿 NCNC 璁烘枃锛氭病鏈夌ǔ瀹氭彁鍗?*锛?  - Cora 89.70 vs 89.65锛?0.05锛屽櫔澹扮骇锛?  - Citeseer 92.67 vs 93.47锛堚垝0.80锛?  - PubMed 81.19 vs 81.29锛堚垝0.10锛?- **CSPI exact 鐩稿鏈湴 B2**锛欳ora +0.35銆丆iteseer +0.25銆丳ubMed +1.78 pp H100锛涚浉瀵?Row 鏄?+1.42/鈭?.30/+0.43锛涚浉瀵?Unary 鏄?+0.60/+0.14/+0.84銆備粛鏄眬閮?娣峰悎鏀剁泭锛屼笉鏄叏闈紭鍔裤€?- **NCNC200 host-only 鍦?test 涓婇珮浜?CSPI exact**锛欳ora 90.17 vs 89.70銆丆iteseer 93.15 vs 92.67銆丳ubMed 82.92 vs 81.19銆傝鏄庡綋鍓嶄富瑕佹敹鐩婃潵鑷?host 璁粌棰勭畻锛岃€屼笉鏄?partition/readout銆?- OCN/HL-GNN 涓嶈兘涓庤繖鎵?test 鐩存帴娣疯〃锛歄CN test 灏氭湭閲嶈窇锛汬L-GNN 浣跨敤涓嶅悓 split銆傚彧鑳界敤鍏堕獙璇?鏂囩尞鍊间綔鍙傝€冿紝涓嶈兘鎶?validation 褰?test銆?
## 1. 瀹樻柟 test 缁撴灉锛? seeds mean锛?
| 鏂规硶 | Cora H100 | Citeseer H100 | Pubmed H100 | Cora H20 | Citeseer H20 | Pubmed H20 | Cora MRR | Citeseer MRR | Pubmed MRR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CSPI exact | 89.70 | 92.67 | 81.19 | 62.24 | 76.56 | 51.11 | .271 | .380 | .165 |
| CSPI meanfield | 89.73 | 92.71 | 81.72 | 62.56 | 76.63 | 51.62 | .271 | .402 | .170 |
| B2 | 89.35 | 92.42 | 79.41 | 63.82 | 77.33 | 48.18 | .248 | .413 | .144 |
| Row | 88.28 | 92.97 | 80.76 | 59.81 | 76.85 | 48.91 | .232 | .365 | .148 |
| Unary | 89.10 | 92.53 | 80.35 | 61.45 | 75.16 | 49.32 | .270 | .362 | .167 |
| NCNC200 host-only | **90.17** | **93.15** | **82.92** | **69.04** | **80.40** | **54.69** | .254 | .462 | .188 |

瀹屾暣 AP/AUC/pAUC 瑙?`results/*.json`銆侶100 鏄富鎸囨爣锛汬20/MRR 鏄剧ず鍓嶉儴鎺掑簭浠嶆湁鏄庢樉宸紓銆?
## 2. 涓?NCNC 璁烘枃鍊煎姣?
NCNC 璁烘枃 Table 2锛堝畼鏂?benchmark test HR@100锛夛細

| 鏂规硶 | Cora | Citeseer | Pubmed |
|---|---:|---:|---:|
| NCNC 璁烘枃 | 89.65 | 93.47 | 81.29 |
| CSPI exact锛堟湰娆?test锛?| 89.70 | 92.67 | 81.19 |
| 宸€?| +0.05 | 鈭?.80 | 鈭?.10 |

**瑁佸喅锛氭病鏈夌ǔ瀹氳秴杩?NCNC 璁烘枃銆?* Cora 鐨?+0.05 鍦?3 seeds 涓嬫槸鍣０绾э紱Citeseer/PubMed 鍙嶈€岀暐浣庛€傜敱浜庢垜浠殑 checkpoint 璁粌棰勭畻/teacher 娴佺▼涓庤鏂囦笉鍚岋紝杩欎釜姣旇緝鍙兘璇存槑鈥滃悓 test split 涓嬫病鏈夋槑鏄句紭鍔库€濓紝涓嶈兘璇存槑璁烘枃澶嶇幇瀹屽叏涓€鑷淬€?
## 3. 涓庢湰鍦?澶栭儴 baseline

### 3.1 鏈湴鍚屽崗璁?
- CSPI exact vs B2锛?0.35/+0.25/+1.78 pp H100銆?- CSPI exact vs Row锛?1.42/鈭?.30/+0.43 pp銆?- CSPI exact vs Unary锛?0.60/+0.14/+0.84 pp銆?- CSPI exact vs NCNC200锛氣垝0.47/鈭?.48/鈭?.73 pp銆?
缁撹锛欳SPI 鐨?partition/route 鍦?test 涓婃病鏈夎秴杩囨洿寮?host锛汬20 涔熶笉濡?NCNC200锛孋ora H20 鐢氳嚦浣庝簬 B2銆傚綋鍓嶆敹鐩婁笉鏄叏闈㈢粨鏋勪紭鍔裤€?
### 3.2 澶栭儴寮?baseline

| 鏂规硶 | 鍗忚 | Cora H100 | Citeseer H100 | Pubmed H100 |
|---|---|---:|---:|---:|
| NCNC 璁烘枃 | 瀹樻柟 test | 89.65 | 93.47 | 81.29 |
| BUDDY 璁烘枃 | 瀹樻柟 test | 88.00 | 92.93 | 74.10 |
| SEAL 璁烘枃 | 瀹樻柟 test | 81.71 | 83.89 | 75.54 |
| Neo-GNN 璁烘枃 | 瀹樻柟 test | 80.42 | 84.67 | 73.93 |
| CSPI exact | 鏈瀹樻柟 test | 89.70 | 92.67 | 81.19 |
| NCNC200 | 鏈瀹樻柟 test | 90.17 | 93.15 | 82.92 |
| OCN | 鍚?split validation锛坱est 鏈噸璺戯級 | 89.88 | 93.55 | 84.97 |
| HL-GNN | 涓嶅悓 Planetoid split | 94.94 | 97.29 | 鈥?|

- CSPI exact 楂樹簬 BUDDY/SEAL/Neo-GNN 鐨勮鏂?test 鍊硷紙Citeseer 浣庝簬 BUDDY 0.26锛夛紝浣嗚繖浜?baseline 鐨勮缁冮绠?瀹炵幇鏉ヨ嚜鏂囩尞锛屼笉鏄湰娆″悓鐜閲嶈窇銆?- OCN 鐨?test 灏氭湭璺戯紱涓嶈兘鎶婂叾 validation 84.97 鐩存帴褰?test 涓?CSPI 81.19 姣旇緝銆?- HL-GNN split 涓嶅悓锛屼笉鑳藉悓琛紱鍏跺叕寮€/鏈湴澶嶇幇鍊间粛鏄庢樉鏇撮珮銆?
## 4. 涓€娆℃€?test 鑼冨洿涓庣邯寰?
- 鍥哄畾 checkpoint锛? 绫?脳 3 datasets 脳 3 seeds = 54 涓紙exact銆乵eanfield銆丅2銆丷ow銆乁nary銆丯CNC200锛夈€?- 瀹樻柟 test split锛岃礋渚?1:1锛圕ora 1055/1055锛孋iteseer 910/910锛孭ubMed 8864/8864锛夈€?- 涓嶈缁冦€佷笉璋冨弬銆佷笉鎸?test 閫夋嫨 epoch/seed锛涙墍鏈?adverse/mixed 缁撴灉淇濈暀銆?- 鐢变簬 Cora seed1 鐨?reference teacher 璺緞涓虹浉瀵规棫璺緞锛屽凡鐢ㄥ疄闄呭瓨鍦ㄧ殑 `crsi_rank_20261112...` teacher 鏂囦欢锛涜淇鍙奖鍝?route reference 鍔犺浇锛屼笉鏀瑰彉 checkpoint 鎴?test 鏁版嵁銆?- 缁撴灉浣嶇疆锛歚E:/Z/CSPI_TEST_20261115/results/`锛屾湇鍔″櫒 `/home/zhoulihui/cspi_test_20261115/results/`銆?
## 5. 鏈€缁堝垽鏂?
- **CSPI exact 鏄畬鏁存灦鏋勶紝浣?test 鎸囨爣娌℃湁绋冲畾瓒呰繃 NCNC 璁烘枃锛屼篃娌℃湁瓒呰繃鏇村己鐨?NCNC200 host銆?*
- **瀵规湰鍦?B2 鏈?+0.35/+0.25/+1.78 pp 鐨?test H100 鏀剁泭锛涘 Row/Unary 鏄贩鍚?灏忓箙銆?*
- 鐩墠涓嶈兘鍐欐垚鈥滆秴杩?NCNC/OCN/HL-GNN 鐨?SOTA鈥濓紱鍙兘鍐欌€滃湪鏈湴鍚屽崗璁?test 涓婇儴鍒嗘暟鎹泦鏈夌珵浜夊姏锛孋iteseer/PubMed 鏈秴杩?NCNC 璁烘枃鍊硷紝涓?H20 鍓嶉儴鎺掑簭娌℃湁鍚屾鎻愬崌鈥濄€?
