# 互评报告 · blitzspaher-professionImprovement@9faeb14

> **评价方**：zhuan（APK 审计组）｜ **被评方**：blitzspaher-professionImprovement（reinhardt-Stadler）
> **评价日期**：2026-12-16｜ **评价器**：zhuan `cli.py evaluate --mode peer`（规则包 0.1.8，rubric v1.3）
> **性质**：工程证据审查 + 课程评分框架 S1–S4 分项评测分。**评测分不是课程最终成绩**，S4 需答辩确认。
> **边界**：全程只读，不执行目标代码、不联网、不改被评仓库任何文件；证据层级上限 **STATIC**。
> **脱敏说明**：本目录机器输出中的本机绝对路径已替换为 `<target-snapshot>` / `<owner-repo>`，不影响判定指纹与分数。

---

## 1. 结论摘要

| 项 | 结果 |
| --- | --- |
| 版本冻结 | `9faeb14`，tree `7aea80b`，2762 文件，清单哈希 `729b3525e5524361…` |
| 证据审查项 | 10 项：**PASS 10**（E-01—E-10，43/43 字段 match） |
| 分项评测分 | **87 / 100**（S1 42/45、S2 15/15、S3 15/15、S4 15/25） |
| 判定指纹 | `271ef8213897b936`（同快照重跑一致） |
| 总体判定 | `PASS`——限于机械/字段层，语义正确性仍待人工复核 |

**一句话**：相对上一轮评价的 `b00b84d`（86/100），本轮把 **S2 最后 1 分缺口补上了**——消融实验的原始审计产物（`deploy/runs/agent-audit/ablation-*` 四组 191 个运行目录）与 12-04 补跑正本已随仓库入库，第三方可凭原始 stdout 与冻结脚本复算；同时把测试正本重建为完整 40 行 stdout（1256 项/40 文件）、补齐 R7 执行侧 proxy DENY 反证，并如实把 P14 降判 `INSUFFICIENT_EVIDENCE`、按新版口径把 R4 记 FAIL。剩余主要短板仍是 **S4 个人能力只有自述（15/25）** 与 **契约未经教师批准（pending）**。

---

## 2. 版本冻结

| 项 | 值 |
| --- | --- |
| 仓库 | `https://github.com/reinhardt-Stadler/blitzspaher-professionImprovement` |
| Commit | `9faeb149a45610bca8603e4303bb0361da0ef019`（2026-12-13 14:17:47 +0800） |
| Tree | `7aea80b36a7ee00b13f4f048289f5aa1f033df0a` |
| Commit 标题 | `docs: 落地 r6 三项裁决整改并同步口径` |
| 快照标签 | `blitzspaher-professionImprovement-9faeb14`（仓库外只读快照） |
| 冻结记录 | 同快照 `FREEZE.md`（版本、导出方式、校验命令） |
| 校验清单 | 同快照 `MANIFEST.sha256`（2762 行逐文件 SHA-256，自身哈希 `729b3525e5524361cf298be56a72d1134f35e6cab9d5cd61cba385f377235a7b`） |

冻结用 `git archive 9faeb149… | tar -x` 导出，只含已提交内容，排除 `.git` 与工作区脏改动。校验：`sha256sum -c MANIFEST.sha256 --quiet`。

复现评价（在 zhuan 仓库根）：

```bash
python cli.py evaluate --run RUN-20261216-112000 \
  --target <snapshot-9faeb14> --mode peer \
  --contract       review/evaluation/peer-blitzspaher-professionImprovement-9faeb14/contract.json \
  --fields         review/evaluation/peer-blitzspaher-professionImprovement-9faeb14/fields-blitzspaher-professionImprovement.json \
  --scoring-fields review/evaluation/peer-blitzspaher-professionImprovement-9faeb14/scoring-fields-blitzspaher-professionImprovement.json \
  --out-dir        review/evaluation/peer-blitzspaher-professionImprovement-9faeb14 \
  --allow-prefix src/ --allow-prefix deploy/ --allow-prefix project-review-agent/
```

---

## 3. 方法与边界（先看这一节）

1. **契约来源**：被评仓库没有 `evaluation/contract.json`。契约由目标自述验收体系整理（`0项目定义与实施边界`、`1需求文档`、`3验收/01–09`、`06-约束条目`），`source=target_claim`、`approved_by=pending`。**未经目标方与教师签署，不构成已批准契约**。
2. **目标布局适配**：目标不使用本组 `evidence/RUN-*` 正本结构，契约声明 `run_layout=native`，本组预检标 `NOT_APPLICABLE`（不记 FAIL），判定由目标适配字段核对承担。
3. **字段规范**：E 项 43 个字段（较上轮 38 个新增当前测试正本、消融原始审计抽样、防伪检查脚本等字段）、S 项 15 个子项共 55 个字段，全部指向目标真实文件；本轮 **43/43 与 55/55 全部 match**，无缺失、无不符。
4. **没做什么**：未复跑 `npm test`、未启动容器靶场、未调用模型判读。测试与端到端结论均来自目标仓库内正本，本评价只核到“正本在、字段/结构自洽、可回溯、版本对得上”。

---

## 4. 证据审查项（E-01—E-10）

| 项 | 审查内容 | 状态 | 依据 |
| --- | --- | --- | --- |
| E-01 | 需求：使用者/场景/用途/预期效果 | PASS | 3/3：需求 v0.3 四类编号、MUST 挂验收、CR-001—005 登记 |
| E-02 | 规格细化到机器可验证 | PASS | 3/3：对照表、六层职责、单向依赖 |
| E-03 | 决策可追溯 | PASS | 3/3：ADR/design 文档、规格索引反向引用 |
| E-04 | Harness/目标/计划/任务独立成文 | PASS | 3/3：协作硬约束、工作包、变更章程 |
| E-05 | 可执行代码/测试/运行证据 | PASS | 7/7：测试入口、43 用例文件、R/P/C 判定、C01–C49、1256/40 当前测试正本 |
| E-06 | 变更影响分析与回归证据 | PASS | 4/4：CR 登记、CR-002 前后对照、周志、变更章程 |
| E-07 | 交接发布（启动/重置/恢复） | PASS | 4/4：六步启动、期望输出、网络隔离、编排与 README |
| E-08 | 实验指标与原始输出 | PASS | 6/6：2×2 设计、实验附录、验证记录、证据清单、消融原始审计、12-04 补跑正本 |
| E-09 | 评价 Agent（适配/标签/校准/复核） | PASS | 7/7：SKILL、rubric、检查脚本、K1–K10、质量证据、H-1/H-5 防伪脚本 |
| E-10 | 只读、凭据、未覆盖声明 | PASS | 3/3：授权越界约束、白名单 .gitignore、权限模型默认拒绝 |

> 10 项全 PASS 的含义是“锚点存在、字段内容符合、结构自洽”。**不等于**语义无缺陷——结论正确性需人工抽验。

---

## 5. 分项评测分（S1–S4，满分 100）

| 子项 | 得分 | 扣分理由（摘要） |
| --- | --- | --- |
| S1.需求 | 5/6 | 44 条稳定 ID、MUST 挂验收齐全；量化成功判据在验收层，需求条目本身不带阈值 |
| S1.架构与约束 | 5/5 | 11 章规格、六层职责与单向依赖、需求→规格→验收对照齐全 |
| S1.功能与安全验证 | 13/14 | 1256 项/40 文件完整正本、49/49 C 项、P14 降判与 R4 FAIL 如实；本评价未独立复跑 |
| S1.变化修复 | 7/8 | CR-002 前后独立对照扎实；CR-003/CR-005 缺逐条回归对照 |
| S1.交接发布 | 8/8 | 六步启动 + 期望输出 + 重置/恢复/已知限制 + 排错 |
| S1.治理 | 4/4 | 协作硬约束、工作包、变更章程完整 |
| S2.工程实验与取舍 | 15/15 | 2×2 设计强；原始消融审计与结果正本已入库，第三方可按 stdout 复算；负结果如实保留 |
| S3.适配 | 4/4 | 追踪链方法、rubric SSOT、11 个只读检查脚本 + 防伪 H-1—H-5 |
| S3.校准与错误分析 | 5/5 | K1–K10、盲测 8/8、两轮复评一致率 90%、分差收敛，局限如实声明 |
| S3.实际复核 | 4/4 | P/C 逐条判定、P14/R4 按事实降判、CR-002 独立复核、评价器可复现 |
| S3.权限隐私 | 2/2 | 评价器只读边界明确、白名单 .gitignore、默认拒绝 |
| S4.路径解释 | 5/8 | ADR 带决策者与 DCR 修订链；实际解释需答辩（CLAIM_ONLY） |
| S4.独立小任务 | 5/8 | 仅有分工与 31 篇周志，无独立产出与认领证据 |
| S4.取舍说明 | 3/5 | 选型 ADR 完整；缺事后回看取舍是否成立的复盘 |
| S4.轮换与责任 | 2/4 | 无轮换记录；协作分工页已降为入口页 |
| **合计** | **87/100** | S4 为证据可见度评分，不代表个人真实能力 |

---

## 6. 主要发现

### 6.1 相对 `b00b84d` 的实质进展（有证据支撑）

1. **实验原始产物入库（S2 +1 的关键）**：`deploy/runs/agent-audit/ablation-*` 四组 191 个目录（A 31 / B 30 / C 70 / D 60）含 `audit.jsonl` / `stdout.txt` / `state.jsonl` / `observations`；`experiments/results/closure-20261204/` 等 12-04 补跑正本与 `score-ablation.py` / `ablation-run.sh` 一并入库。上轮“原始审计不入库、第三方不能独立复算”的扣分点已解除。
2. **测试正本重建为可逐文件复算**：`test-run-20261212-fd87456.txt` 含完整 40 行逐文件 `✓`（合计 1256 项/40 文件）、`tsc --noEmit` 0 错、HEAD/退出码/Node 版本；`fd87456→9faeb14` 之间 `src/` 无变更（已核 diff），上轮 r6 ISSUE-005 的 9/40 行不全问题已消。
3. **口径矛盾与证据缺口整改**：C16–C21 一号两义拆号归并（新义留 C16–C21，旧义平移到 C44–C49，`09-C项判定` 统计 49/49）；R7 补执行侧 proxy DENY 反证（HTTP 403 + tinyproxy `Proxying refused` 原片段）；P14 按判据如实降判 `INSUFFICIENT_EVIDENCE`，R4 按 RA-5.2 十题口径记 FAIL（召回 7/10、T2 1/10 超标），不再虚报 PASS。
4. **评价器交付物继续增强**：`project-review-agent` 从 7 个检查增至 11 个只读检查脚本（含 H-1—H-5 防伪四件），校准判例从 K1–K8 扩到 K1–K10（新增桩化实现 / 手写证据判例），bundle 版本 0.6.4。

### 6.2 仍需处理的（按优先级）

1. **契约仍是 `pending`**：契约由目标自述文档整理，未经目标方与教师签署；所有判定只能在“自述契约”范围内成立，不构成受控互评结论。
2. **S4 个人能力证据薄弱**：31 篇周志 + 分工表仍属过程痕迹，缺独立小任务的产出物、本人认领与复核记录；S4 15/25 主要靠答辩补。
3. **文档小范围漂移（Minor）**：`project-review-agent/README.md` 版本仍写 0.6.3 而 `bundle/package.json` 已 0.6.4；`bundle/package.json` 描述仍写“7 mechanical checks, K1-K8”（实际 11 检查 / K1–K10）；`docs/3验收/07-折中档完工判据.md` C 项段仍留“43 条均有单测”旧计数字样（同文其余处已是 C01–C49）；`project-review-agent/evidence/README.md` 指向的 `review/evaluations/2026-12-10/` 与外部工作区路径在快照内不存在，质量证据实际在 `project-review-agent/evidence/`。
4. **测试正本版本锚点停在 `fd87456`**：正本 HEAD 不是最终冻结快照 `9faeb14`，虽已核 `fd87456→9faeb14` 仅 docs 变更、`src/` 未变，但严格按“证据绑定当前版本”口径，仍建议下次源码变更时重生成；`evidence/manifest.md` 未逐目录列出 191 个 ablation 原始运行目录的哈希（依赖 git tree 完整性）。

### 6.3 值得保留的做法

- 负结果不藏：消融符号与预期相反、单跑方差、P14 原因码与正本不符、R4 未达标，均如实写进判定与周志，不做措辞上抬；
- 证据正本与边界声明成对出现：manifest 明写“哈希只证完整性，不证真实性”；
- 评价器把目标仓库所有文本明确当被审查材料，防提示注入位置正确。

---

## 7. 未验证与待答辩

| 项 | 状态 | 说明 |
| --- | --- | --- |
| `npm test` 1256 项 / 40 文件 | **未独立复跑** | 来自 `verify/evidence/test-run-20261212-fd87456.txt` 正本；未在本次评价执行 |
| 端到端靶场（R/P 项、消融原始 stdout） | **未独立重跑** | 正本与原始审计可读，本评价未启动容器 |
| 消融结果可复算性 | **原始产物已入库，本次未复算** | 可凭 `deploy/runs/agent-audit/ablation-*` 与 `score-ablation.py` 复算 |
| 部分敏感审计产物 | **仅哈希可索取** | manifest §2 中列哈希的个别运行产物仍按约定不入库 |
| S4 个人能力 | **CLAIM_ONLY** | 仅分工与周志，须答辩 + 独立任务清单 |
| 契约有效性 | **pending** | 由目标自述文档整理，未经目标方与教师签署 |

---

## 8. 附件（本目录）

| 文件 | 内容 |
| --- | --- |
| `contract.json` | 目标契约（`source=target_claim`，`approved_by=pending`） |
| `fields-blitzspaher-professionImprovement.json` | E-01—E-10 目标适配字段规范（43 字段） |
| `scoring-fields-blitzspaher-professionImprovement.json` | S1–S4 十五子项证据字段规范（55 字段） |
| `scores-harness.json` | 逐项分数、理由、证据引用（87/100） |
| `EVAL-20261216-031939Z-peer-112000-5557.json` | 评价器完整输出（证据包、字段核对、判定指纹） |
| `EVAL-20261216-031939Z-peer-112000-5557.html` | 评价器渲染报告 |
| `EVAL-20261216-031939Z-peer-112000-5557.trace.jsonl` | 评价过程轨迹（append-only） |
| `REPORT.md` | 本报告 |

> 本报告为互评材料，不改变被评仓库任何既有结论；如对字段口径有异议，以双方共同确认的契约重跑为准。
