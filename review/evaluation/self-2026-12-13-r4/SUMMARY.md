# 本组项目评价 · 2026-12-13 r4（评价器 self 模式）

> 口径：`python cli.py evaluate`，纯 harness（不调模型）。审查对象为规则包 0.1.8 的 6 个运行正本；
> 评分对象为本组项目证据（S1—S4）。产物目录 `review/evaluation/self-2026-12-13-r4/`。
> 工作树 commit `6af1380`（合并余俊辉 378f680 与对抗组 ce7e3ff 后的干净树）。
> 评测分是分项参照，**不是课程最终成绩**；四状态只覆盖引用/版本/结构/字段层。

## 1. 这次和 r3 的差别

r3（12-10）之后进来了三份外部证据：对抗组复现（12-11）、余俊辉独立验证（12-11）、对抗组用自己的评价器评本项目（12-12）。本次据它们重打分，两处变动、总分不变：

| 子项 | r3 | r4 | 依据 |
|---|---|---|---|
| S1.变化修复 | 8/8 | 7/8 → **8/8（当日补测后恢复）** | CHG-006 的正向路径（待复核→已确认）无自动化回归：`lab/truth` 六个样本 `R-PERM-01` 只有 `SILENT`/`HIT:REVIEW`、**无 `CONFIRMED`**；单测探针显示 `_resolve_cross_method` 被调 3 次全返回 `(None, [])`；v2 样本在 `review/redteam/samples/`，`truth_check` 跑不到。余俊辉与对抗组（ISSUE-009）**独立**提出——当日已用单测闭合（T-M5-19 / S191），见 §5 |
| S3.实际复核 | 3/4 | **4/4** | 第三方判断已成立：对抗组 12-12 用**自己的评价器**（自建 skill v0.6.4）做 10 项检查 + 独立复算，9 条 ISSUE；本组余俊辉以自己的 git 身份提交独立验证。边界仍注明：对方契约 `approved_by=pending`，属第三方单快照评价、不是受控互评 |
| 其余 13 项 | — | 不变 | 无新证据 |

**当日合计 91 / 100**（加分与减分相抵）；同日补测后为 **93 / 100**，见 §5。

## 2. 六个正本

| RUN | 样本 | 状态 | 审查项 | 判定指纹 |
|---|---|---|---|---|
| RUN-20261126-205219-3356097a | bad01 | PASS | 10/10 | 894ed007363fed51 |
| RUN-20261126-205330-232666b8 | bad02 | PASS | 10/10 | 414254e89423e1b7 |
| RUN-20261126-205405-21cf5a06 | bad03 | PASS | 10/10 | 4ecb60fc9787ab66 |
| RUN-20261126-205537-e1152264 | bad04 | PASS | 10/10 | c90c02ed47c27996 |
| RUN-20261126-205607-4cbacbdd | good01 | PASS | 10/10 | 9f4e1f2826fa5650 |
| RUN-20261126-205617-710b457d | good02 | PASS | 10/10 | 5b784b3199afa442 |

指纹与 r2/r3 逐字节一致；`recompute_84.json`：84 一致 · 硬错 0 · 噪声 0。

## 3. 外部意见的处置（逐条，不含评价分）

对抗组 `peer-2026-12-12` 9 条 ISSUE，加上余俊辉的三条补注，当前状态：

| # | 问题 | 当前状态 |
|---|---|---|
| ISSUE-001 | 单测正本锚点 `3d84593` 不在任何 ref、跑在脏树 | **已闭合**：`review/test_runs/unittest-2026-12-13.md` 在干净树上重跑（现锚点 `70334d9`，145 例）；旧件保留不改写 |
| ISSUE-002 | 降级演练未覆盖无 key / 无 apktool | **已过时**：12-11 三条演练已补（无 key / 无 java / 解码失败），并修了 F-1 |
| ISSUE-009 | CHG-006 正向路径无自动化回归 | **成立，未修**：T-M5-19 |
| ISSUE-008 | `R-PERM-01` 链锚点指向 `.locals`；余俊辉另测出 rebuilt 版比 apktool 版多一行 `uses-sdk` | **成立，未修**：T-M5-20 |
| ISSUE-003 | 201 条「无法判定」共用一句 notes | 成立，属表述粒度；未列入任务 |
| ISSUE-004 | 24 个正本中 12 个 `human_signoff` 仍 pending，与台账不联动 | 已在 `docs/signoff.md` 声明为既有口径（工具只产出 pending，签署以台账为准），不改写 |
| ISSUE-005 | 12-09 历史 EVAL 仍以 PASS+86/100 落在 pending 契约上 | 成立；该批属历史件，处置见 `handoff/README.md` §6 |
| ISSUE-006 | 旧 checkout 下 18 份 B2 raw 有 13 份 CRLF，按工作树验哈希假失败 | 环境性；新 clone 18/18 一致（对方自测） |
| ISSUE-007 | `review/truth_result.json` 无命令/时间/退出码，`commit` 为事后写入 | 成立，可复核性缺口；未修 |

## 4. 复跑

```bash
for r in RUN-20261126-205219-3356097a RUN-20261126-205330-232666b8 RUN-20261126-205405-21cf5a06 \
         RUN-20261126-205537-e1152264 RUN-20261126-205607-4cbacbdd RUN-20261126-205617-710b457d; do
  python cli.py evaluate --run $r --out-dir review/evaluation/self-2026-12-13-r4
done
python scripts/truth_check.py --no-run --out review/evaluation/self-2026-12-13-r4/recompute_84.json
python cli.py evaluate --apply-scores review/evaluation/self-2026-12-13-r4/EVAL-20261213-055454Z-self-521506-1a55.json \
                       --scores-file review/evaluation/self-2026-12-13-r4/scores.json
```

> 评价输出是测试产物，不进签署台账。91 分是 harness 依证据满足度给的分项参照；教师复评为最终。

## 5. 补记（2026-12-13 晚，S191）

ISSUE-009 / 余俊辉补注指出的「CHG-006 正向路径无自动化回归」已在当日闭合，走的是单测路线而非改判点集：

- 新增 `tests/test_perm01_crossmethod.py` 7 例 + 正/反两组静态 smali 夹具：正向让
  `postDelayed` → 匿名 Runnable → `run()` → `startRecordingService()` → `const-class RecordingService`
  真正走通；反向只调日志方法，断言不得产出跨方法链证据（控制组）；
- 单测 138 → **145**（干净 commit `70334d9` 上跑，见 `review/test_runs/unittest-2026-12-13.md`）；
- 84 判点未变（84 一致 / 硬错 0 / 噪声 0），因为没动规则与真值表；
- `lab/truth` 未加 `CONFIRMED` 用例——那会把判点集从 84 改到 98、牵动全部历史成绩单，
  属契约层变更，留作另立变更（`docs/changes.md` S191 写明理由）。

据此 S1.变化修复 7 → **8**，合计 **92 / 100**；同批再按余俊辉的独立提交把 S4.独立小任务 6 → **7**（其记录环境与本机不同、发现的缺口经核实为真），合计 **93 / 100**。仍未闭合的外部意见：ISSUE-003（表述粒度）、
ISSUE-005（12-09 历史 EVAL 缺首屏提示）、ISSUE-007（`truth_result.json` 缺命令/时间/退出码）、
ISSUE-008（锚点未标 rebuilt 行号，T-M5-20）。
