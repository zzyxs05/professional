# 本组项目评价 · 2026-12-13 r5（评价器 self 模式）

> 口径：`python cli.py evaluate`，纯 harness（不调模型）。审查对象为规则包 0.1.8 的 6 个运行正本；
> 评分对象为本组项目证据（S1—S4）。产物目录 `review/evaluation/self-2026-12-13-r5/`。
> 工作树 commit `d4842e4`（r4 全部落账后的干净树；本轮复算锚点 `d4842e4-dirty`，脏标记来自本轮产物本身，正本以 `review/truth_result.json` 为准）。
> 评测分是分项参照，**不是课程最终成绩**；四状态只覆盖引用/版本/结构/字段层。

## 1. 这次和 r4 的差别

r4（同日 13:55—14:03）之后无新证据进入，本轮是**同快照复核轮**：重跑机械层 + 按当前状态重打分。三处结果：

| 项 | r4 | r5 | 依据 |
|---|---|---|---|
| 判定指纹 | 6 枚 | **6 枚逐字节一致** | 同快照可复现再证一次（r2/r3/r4/r5 四轮同一组指纹） |
| ISSUE-005 / ISSUE-007 | 表中记「未修」 | **已闭合**（S192） | r4 摘要写于 S192 落账前、未回头改；实况：`NOTICE.md` 首屏提示已加（S192-1），`truth_result.json` 已记 command/finished_at/exit_code、锚点 `7933479` 干净树（S192-2） |
| 合计 | 93 / 100 | **93 / 100** | 两处闭合原本未扣分，分数不动；扣分依据逐项复核后维持（见 §4） |

## 2. 六个正本

| RUN | 样本 | 状态 | 审查项 | 判定指纹（前 16 位） |
|---|---|---|---|---|
| RUN-20261126-205219-3356097a | bad01 | PASS | 10/10 | 894ed007363fed51 |
| RUN-20261126-205330-232666b8 | bad02 | PASS | 10/10 | 414254e89423e1b7 |
| RUN-20261126-205405-21cf5a06 | bad03 | PASS | 10/10 | 4ecb60fc9787ab66 |
| RUN-20261126-205537-e1152264 | bad04 | PASS | 10/10 | c90c02ed47c27996 |
| RUN-20261126-205607-4cbacbdd | good01 | PASS | 10/10 | 9f4e1f2826fa5650 |
| RUN-20261126-205617-710b457d | good02 | PASS | 10/10 | 5b784b3199afa442 |

每本字段核对 **32/32 全 match**、`version_check.mismatch=false`（规则包 0.1.8）；
`recompute_84.json`：**84 一致 · 硬错 0 · 噪声 0**。

## 3. 外部意见的处置（更新自 r4 §3）

| # | 问题 | 当前状态 |
|---|---|---|
| ISSUE-001 | 单测正本锚点 `3d84593` 不在任何 ref、跑在脏树 | **已闭合**：`review/test_runs/unittest-2026-12-13.md` 干净树重跑（锚点 `70334d9`，145 例） |
| ISSUE-002 | 降级演练未覆盖无 key / 无 apktool | **已过时**：12-11 三条演练已补，并修了 F-1（S190） |
| ISSUE-009 | CHG-006 正向路径无自动化回归 | **已闭合**：S191 单测 7 例正/反夹具（T-M5-19） |
| ISSUE-005 | 12-09 历史 EVAL 落在 pending 契约上缺首屏提示 | **已闭合**：S192-1，`NOTICE.md` 首屏提示（历史件不改写） |
| ISSUE-007 | `truth_result.json` 无命令/时间/退出码 | **已闭合**：S192-2，成绩单记 command/finished_at/exit_code/python/platform，锚点 `7933479` |
| ISSUE-008 | `R-PERM-01` 链锚点指向 `.locals`；rebuilt 版比 apktool 版多一行 `uses-sdk` | **成立，未修**：T-M5-20 待执行（已登记 I-9） |
| ISSUE-003 | 201 条「无法判定」共用一句 notes | **成立，未修**：表述粒度（已登记 I-10）；改动会动 24 份正本的 notes 文本，须升版本并重出正本 |
| ISSUE-004 | 12 个 `human_signoff` pending 与台账不联动 | 既有口径：工具只产出 pending，签署以 `docs/signoff.md` 为准，不改写 |
| ISSUE-006 | 旧 checkout 验 B2 raw 哈希受 CRLF 影响假失败 | 环境性（已登记 I-11）；验哈希用新 clone 或 `git cat-file` |

**仍未闭合**：ISSUE-008（T-M5-20）、ISSUE-003（表述粒度）。

## 4. 评测分（15 子项，合计 93 / 100）

| 子项 | 分 | 扣分点 |
|---|---|---|
| S1.需求 | 6/6 | — |
| S1.架构与约束 | 5/5 | — |
| S1.功能与安全验证 | 14/14 | — |
| S1.变化修复 | 8/8 | — |
| S1.交接发布 | 8/8 | — |
| S1.治理 | 4/4 | — |
| S2.工程实验与取舍 | 13/15 | 实验只覆盖 R-CODE-01 × 6 个自建样本，外推有限（作者自认） |
| S3.适配 | 4/4 | — |
| S3.校准与错误分析 | 5/5 | — |
| S3.实际复核 | 4/4 | — |
| S3.权限隐私 | 2/2 | — |
| S4.路径解释 | 6/8 | 解释质量需答辩核实，当前仅 CLAIM_ONLY |
| S4.独立小任务 | 7/8 | 7 项只覆盖 3 项，执行过程仍由记录自证 |
| S4.取舍说明 | 4/5 | 个人取舍表述属自述，仅结构可核 |
| S4.轮换与责任 | 3/4 | 轮换分工本身靠自述 |

逐项完整理由与证据引用见 `scores.json`（已回填至评分载体 EVAL `…-self-521506-d501.json`，沿用 r3/r4 惯例只回填 bad03 一本）。

## 5. 复跑

```bash
for r in RUN-20261126-205219-3356097a RUN-20261126-205330-232666b8 RUN-20261126-205405-21cf5a06 \
         RUN-20261126-205537-e1152264 RUN-20261126-205607-4cbacbdd RUN-20261126-205617-710b457d; do
  python cli.py evaluate --run $r --out-dir review/evaluation/self-2026-12-13-r5
done
python scripts/truth_check.py --no-run --out review/evaluation/self-2026-12-13-r5/recompute_84.json
python cli.py evaluate --apply-scores review/evaluation/self-2026-12-13-r5/EVAL-20261213-062606Z-self-521506-d501.json \
                       --scores-file review/evaluation/self-2026-12-13-r5/scores.json
```

> 评价输出是测试产物，不进签署台账。93 分是 harness 依证据满足度给的分项参照；教师复评为最终。
