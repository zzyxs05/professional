# 入库产物的复算核对（对抗组复现，2026-12-11）

> 性质：review（解释层）｜**不是**运行正本，**不是**签署
> 对象：`review/redteam/repro_runs/fd9efb8/`（对抗组 2026-12-11 提交 `1266dc5`→`0af2822` 入库的副本）
> 方法：只读复算，不重跑、不改动对方产物；对照值来自 `handoff` 临时交接单（已按约定删除）与 `evidence/RUN-20261126-20*`
> 关联：`review/redteam/repro_2026-12-11.md`（对方记录）、`handoff/README.md` §6

## 1. 复算了什么

对 6 个 RUN 目录各做三件事，全部只读：

1. 读 `report.json`，取标准规则结论（排除 `R-B-*`），按 `criterion_id|status|location` 排序后取 SHA-256 前 16 位 → 结论集指纹；
2. 读 `channel_a/hits.jsonl`，只取 `origin=static_inspection`，按 `rule_id|location|sha256(raw_snippet)[:8]` 排序取前 16 位 → 命中集指纹；
3. 统计三档分布，与 `evidence/` 中对应样本的正本比对。

## 2. 结果

| 样本 | 标准结论 | 已确认/待复核/无法判定 | 结论集指纹 | 命中数 | 命中集指纹 | 与正本 |
|---|---|---|---|---|---|---|
| bad01 | 14 | 6/0/8 | `bc56c9170b076a41` | 21 | `b9379ad832be3d5f` | 一致 |
| bad02 | 14 | 2/0/12 | `f05058eebe9e2c6b` | 9 | `2d7af6c496c302de` | 一致 |
| bad03 | 14 | 7/0/7 | `f19fa5ac19446979` | 30 | `cde716665c04cf61` | 一致 |
| bad04 | 14 | 2/0/12 | `efaf9495875cd47d` | 3 | `e338d74d49db2bdc` | 一致 |
| good01 | 14 | 0/0/14 | `c6ef15bac240ba76` | 0 | `e3b0c44298fc1c14`（空串） | 一致 |
| good02 | 14 | 0/0/14 | `c6ef15bac240ba76` | 0 | `e3b0c44298fc1c14`（空串） | 一致 |

`truth_redteam.json`：84 点 · 一致 84 · 硬错 0 · 噪声 0，`rule_pack=0.1.8`、`commit=fd9efb8`。
`meta.json`：`channel_b_model=none`、`budget.llm_calls_used=0`、`apk_sha256` 与正本相同。

逐字段比对（bad01/bad03 抽两份做深比）：`status`、`location`、`scope`、`missing_evidence`、`notes` **全同**。

## 3. 三处差异，都属预期

| # | 差异 | 原因 | 是否缺陷 |
|---|---|---|---|
| 1 | 对方结论缺 `R-B-*`（bad01 缺 4 条、bad03 缺 1 条） | 对方全程 `--no-channel-b`，B 侧疑点本就不应产生 | 否，符合指令 |
| 2 | `coverage.checked` 少一条（15→14）、`not_checked` 多一条「通道 B 显式禁用」 | 同上，且如实声明 | 否，正是期望的降级行为 |
| 3 | `decode/AndroidManifest.rebuilt.xml` 字节不同（890 B LF vs 900 B CRLF） | 换行符；`diff --strip-trailing-cr` 无输出，内容逐行一致 | 否，但影响"逐字节复现"的措辞 |

## 4. 结论与边界

- **结论**：对方入库的产物内部自洽，且与正本在**结论集层面**完全一致。产物可核，我们不必相信对方的叙述。
- **没达到的**：这不是 REPRODUCED——我们没在对方机器上跑，也没证明"这些产物确实由那次运行产生"；它是 OBSERVED+（产物可核）。
- **不是盲评**：交接单给了预期值，只能证明"同快照同输入→同输出"。
- **这 6 个 RUN 不是正本**：位于 `review/`，不计入 24 个运行正本，不作审计结论来源，不参与签署。

## 5. 复算脚本（可重跑，只读）

```bash
python - <<'EOF'
import json, glob, os, hashlib
from collections import Counter
EXP = {"bad01":("bc56c9170b076a41","b9379ad832be3d5f",(6,0,8)), "bad02":("f05058eebe9e2c6b","2d7af6c496c302de",(2,0,12)),
       "bad03":("f19fa5ac19446979","cde716665c04cf61",(7,0,7)), "bad04":("efaf9495875cd47d","e338d74d49db2bdc",(2,0,12)),
       "good01":("c6ef15bac240ba76","e3b0c44298fc1c14",(0,0,14)), "good02":("c6ef15bac240ba76","e3b0c44298fc1c14",(0,0,14))}
for rd in sorted(glob.glob('review/redteam/repro_runs/fd9efb8/RUN-*')):
    meta = json.load(open(os.path.join(rd,'meta.json'), encoding='utf-8'))
    rep = json.load(open(os.path.join(rd,'report.json'), encoding='utf-8'))
    std = [c for c in rep['conclusions'] if not c['criterion_id'].startswith('R-B')]
    cd = hashlib.sha256('\n'.join(sorted('%s|%s|%s'%(c['criterion_id'],c['status'],c.get('location','')) for c in std)).encode()).hexdigest()[:16]
    cnt = Counter(c['status'] for c in std)
    hits = [json.loads(l) for l in open(os.path.join(rd,'channel_a','hits.jsonl'), encoding='utf-8') if l.strip()]
    a = [h for h in hits if h.get('origin')=='static_inspection']
    hd = hashlib.sha256('\n'.join(sorted('%s|%s|%s'%(h['rule_id'],h['location'],hashlib.sha256(h['raw_snippet'].encode()).hexdigest()[:8]) for h in a)).encode()).hexdigest()[:16]
    apk = meta['apk_name'].replace('.apk','')
    ok = (cd,hd,(cnt.get('已确认',0),cnt.get('待复核',0),cnt.get('无法判定',0))) == EXP[apk]
    print('一致  ' if ok else '不一致', apk, cd, hd, (cnt.get('已确认',0),cnt.get('待复核',0),cnt.get('无法判定',0)))
EOF
```

## 6. 建议（不改规则，只提口径）

1. **"可复现"的判定粒度要写明**：本批在结论集层面完全一致，但 `rebuilt manifest` 因换行符字节不同。若对外说"同一份报告"，应限定为"结论集与命中集一致"，或固定 `newline=''` 后再主张逐字节一致。
2. **副本目录要防误用**：`review/redteam/repro_runs/` 与 `evidence/` 结构相同，容易被后续脚本当成正本扫到。建议统计类脚本（如 truth_check 的 `--no-run`）显式只读 `evidence/`——现有实现已是如此，但应在 `HARNESS.md` 里点一句。
