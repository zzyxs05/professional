# handoff · 交接包

> 给对抗组和教师：在一台干净机器上复现本组的结论、跑评价器、提出挑战。
> 规则包 0.1.8 ｜ 历史正本是 0.1.3/0.1.6，各 RUN 的 `meta.json` 里能看到生成时的版本。
> 判定字段不改写；签署字段按 `docs/signoff.md` 同步，签署状态以该台账为唯一来源（见 `GLOBAL.md` §7.1）。

## 1. 环境

| 项 | 要求 | 没有会怎样 |
|---|---|---|
| Python | 3.8 以上，只用标准库，不用装任何包 | 跑不了 |
| Java | 8 以上（JRE 8/11/17 都行） | 少了它，语义类规则（P/C/N）不运行，写进覆盖声明 |
| apktool | `.tools/apktool_3.0.3.jar`，随仓库带着 | 同上 |
| 模型（可选） | 项目根 `key.txt`，一行 `模型名,base_url,api_key`，不入库 | 通道 B 跳过并声明，A 通道结论不受影响 |

工具链查找顺序：项目内 `.tools/` → `JAVA_HOME` → PATH。

## 2. 启动

```bash
python cli.py analyze lab/apks/bad03.apk # 完整审计，产物在 evidence/RUN-<时间>/
python cli.py analyze <apk> --out <dir> # 报告另存一份
python cli.py analyze <apk> --no-evidence # 演练：跑完整链路但不写 evidence/
python cli.py register <apk> # 登记新样本，打印真值模板，不写 registry
python cli.py evaluate --run <RUN> # 评价器：产出证据包与 next_action，不调 API、不需要 key
python cli.py evaluate --run <RUN> --llm # 可选：调用 API 由模型判读（默认不用）
python cli.py summary [--no-llm] # 六样本汇总，无模型时用模板
python cli.py reset # 清解码缓存，不动 evidence
```

`--no-evidence` 是给调规则用的：产物写临时区，不进 `evidence/`。运行正本只收正式运行。

## 3. 复现与验证

| 想确认什么 | 命令 | 期望结果 |
|---|---|---|
| 结论和真值是否一致 | `python scripts/truth_check.py` | 84 个判点全一致，硬错 0，噪声 0 |
| 端到端能不能跑通 | `python scripts/e2e.py` | A-01 全样本受理；A-09 两次运行一致 |
| 评价器是否正常 | `python cli.py evaluate --run <RUN>` | 四状态之一 + 引用校验 |
| 单元测试 | `python -m unittest discover -s tests` | 145 个全过；本组最近一次运行正本见 `review/test_runs/unittest-2026-12-13.md`（含 commit 锚点、Python 版本、退出码、`Ran 145 tests … OK` 原文） |

## 4. 重置

1. `python cli.py reset`：清 `%TEMP%/apkaudit_decode`，可以重建；
2. 删 `.tools/framework/`：apktool 的缓存，可以重建；
3. `evidence/`、`lab/`、`docs/`、`handoff/` **不要删**，这些是正本和交付物；
4. 重跑同一个 APK：同输入 + 同版本 → 同一份报告（A-09 验证过）。

## 5. 注册补测接口

- 评价器的受限工具：`request_registered_test(target_id, test_id)`，只认 `rerun_analyze` 和 `truth_check`，最多 5 次；
- 只接受注册过的目标和测试，**不接受任意脚本和网址**；
- 所有交互记进 `review/`。

## 6. 已知问题（复现前先看）

| ID | 问题 | 影响 | 怎么办 |
|---|---|---|---|
| I-1 | 通道 B 依赖 `key.txt` | 没配置就降级：B 跳过并在覆盖声明里写；A 的结论不受影响 | 放好 `key.txt` 再跑；降级演练见 `review/degradation_runs/degradation-run-2026-12-10.json`（关 B / 强制重解码，2/2）与 `degradation-run-2026-12-11.json`（无 key / 无 java / 解码失败三条）。后者曾暴露 `decode_failed` 与 `decode_note` 矛盾（F-1），已于同日修复并复测，见 `docs/changes.md` S190 |
| I-2 | 没有 apktool 时 P/C/N 类规则不运行 | 覆盖声明会列出来，M/S 类照常 | 确认 `.tools/` 完整 |
| I-3 | 不含加固样本，不脱壳 | 壳里的代码看不到 | 样本纪律：不用加固样本 |
| I-4 | R-PERM-01 0.1.8 起支持**跨方法 Runnable 链**（≤2 跳）：调度点 → 匿名 `Runnable.run()` → 目标方法 → `const-class` 组件 → 敏感 API；仍不解析 `invoke-interface`/动态注册/反射（OBS-3） | 静态可解析的跨方法链升「已确认」；动态分派与反射链退回"样本级共存"待复核，不是漏判 | 报告只写"存在定时或后台触发敏感组件的结构"，不写实际行为；动态分派链列为 OBS-3 |
| I-5 | 凭据按形式宽匹配，示例值也照报 | 会有"形式命中"的噪声 | 报告里注明模式名，人来判读 |
| I-6 | B2 的疑点数量每次运行会波动（同一输入可能 0—N 条） | `R-B-*` 待复核条数每次都不同；14 条规则的结论不受影响 | 这是 LLM 生成的特点，已在报告里声明；要比对稳定性就看 A 通道 |
| I-7 | 真实第三方应用只在本地分析，需教师批准 | — | 合规边界 |
| I-8 | 做过 R-1 横向评测（4 模型 × 13 样本，见 `review/model_eval/`），但差异不足以选赢家 | 不能说"选了最好的模型" | 原选型 `mimo-v2.6-flash` 不推翻，只到"能用" |
| I-9 | `R-PERM-01` / `R-NET-01` 的 `location` 指向**产物内** `decode/AndroidManifest.rebuilt.xml`（或方法体内指令行），与 apktool 原始 manifest **差 1 行**（rebuilt 版多一行 `uses-sdk`）；`R-PERM-01` 的链锚点还可能落在 `.locals` 而非指令行 | 按同名文件打开会差一行、需上翻几行才能确认归属 | 复现时以 `decode/AndroidManifest.rebuilt.xml` 为准；这类差异属可复核性小坑，不是判错（对家 ISSUE-008 / 复核底稿 N-1 / 余俊辉抽查三处独立命中，登记 T-M5-20） |
| I-10 | 201 条「无法判定」共用同一句 notes，分不清「样本本就没有该结构」与「判据太窄没覆盖到」 | 复核者只能看 `missing_evidence` 与规则 id 自行推断 | 属表述粒度问题，未改（改动会动 24 份正本的 notes 文本，须升版本并重出正本）；见对家 ISSUE-003 |
| I-11 | 旧 checkout 下按工作树验 B2 原始片段哈希可能假失败（CRLF 差异，实测 18 份中 13 份） | 会把「验不过」误读成「证据被改」 | 验哈希用新 clone 或 `git cat-file`/blob 内容，不要用本地工作树；见对家 ISSUE-006 |

另外几条要提前知道：

- 0.1.3 历史批次有 9 条没钉住的 B 侧疑点，全部停在"待复核"；0.1.7 批次的 B 侧疑点按各 RUN 报告实际记录看。这是 B 通道的正常输出，不是失败，也不是"清零"；
- B 与规则冲突的场景由对抗组固定样本 a16 + v2/v4/v2bis 覆盖（T-M4-04 已完成，4/4 验收）；B 侧召回增量仍未激活——疑点提得出、升不了档；
- bad04 是诱导对抗样本，good02 是边界陷阱样本，复现时核对它们分别"检出 2 条 / 全安静"；
- 保留测试和实现答案不提前交换；对方给的文件不等于独立复现（**反例见下条**：对方自己在克隆里跑出的是独立复现）。
- **互评与复现证据的留存现状**：
  - 被对抗组评的证据在 `review/redteam/`（E1 质询、E2 变更、E3 Finding、验收回执齐全）；
  - **对抗组对本项目的复现**：`review/redteam/repro_2026-12-11.md`（快照 `fd9efb8`，6/6 样本两份摘要哈希与三档分布一致，
    单测 `Ran 134 tests` / `OK`、真值 84/84 一致；关 B 通道、未签署）。初版只留文字，2026-12-11 补交产物
    `review/redteam/repro_runs/fd9efb8/`（6 个 RUN + `truth_redteam.json`）；我方已按同法复算，结果见
    `review/redteam/repro_artifact_check_2026-12-11.md`：结论集指纹 6/6 相同，`status/location/scope/missing_evidence/notes`
    逐项相同。**级别是"产物可核"，不是"我们重跑过"，也不是盲评**（交接单提供了预期值）。
    **这 6 个 RUN 是副本、不是运行正本**：不计入 24 个正本，不作为审计结论来源，也不发生签署。
  - 我方用 `--mode peer` 评对抗组的项目**执行过一次**：2026-12-09 评
    `blitzspaher-professionImprovement@b00b84d`，四状态 PASS、S1—S4 分项 86/100，
    产出 `review/evaluation/peer-blitzspaher-professionImprovement-b00b84d/`。
    但该次契约 `approved_by` 为 `pending`（依据目标自述验收文档提取，未经目标方与教师签署），
    所以只能算**链路跑通**，不算受控互评。E1/E2/E3 是人工对抗，已独立完成。
  - **对抗组对本项目的第三方评价**：2026-12-12，对方用**自己**的评价器（`project-review` skill v0.6.4、
    rubric v1.2）评快照 `0af2822`，产出 `review/redteam/peer-2026-12-12.md` 与 `peer-2026-12-12/`
    （10 个机械检查 + 独立复算脚本 + 报告/机器版）。结果：10 个验收项 符合 7 / 部分符合 3 /
    Blocking 0 / Major 2 / Minor 7，派生参照分 88.0（**非课程成绩**）。契约 `peer-contract.md` 为
    `approved_by: pending（未获教师批准）`，所以**性质是第三方单快照评价，不是受控互评**。
    注意快照时序：`0af2822` 不含 12-11 的 S190 修复与三条降级演练，故其 A-01/A-07
    「降级支只有单测」的判断对**当前**状态已过时；ISSUE-009（CHG-006 正向路径无自动化回归）仍成立。
  - 评价器自身的第三方判断：已由上述 12-12 评价满足（用的是对方内核，不是我方 `cli.py`）；
    仍未满足的是**受控互评**——那需要教师或目标方把契约批下来。
- 评价输出是测试产物：不进签署台账（不签字担责）；相关 EVAL 文件已于 2026-11-26 清理，
  保留在 `review/evaluation/` 的是字段核对表 `field_check.json`、说明 `field_check_notes.md`、
  校准记录与互评/自评材料。

## 7. 合规

被测 APK 只读，不执行；子进程只允许 java；分析过程不联网（B 通道只在显式配置模型时，走你指定的端点）；不把真实用户数据发给公共模型。

## 8. 目录导航

```
总档.md 总纲（指针）
docs/ 需求、规约、决策、调研、实验、变更、事件、签署
core/ 审计流水线
evaluator/ 评价 Agent
evidence/RUN-*/ 运行正本；判定字段不改写，签署字段按台账同步
review/ 复核与互评材料
lab/ 靶场：样本 + 真值表 + sha256
scripts/ tests/ 契约脚本与单元测试
```
