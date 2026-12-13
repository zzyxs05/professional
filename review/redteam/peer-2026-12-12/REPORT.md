# 项目规范性评价报告 —— professional / apkaudit @ 0af2822（2026-12-12）

## 0. 报告头
- 项目：professional / APK 通用静态审计（apkaudit） ｜ 目标版本：`0af2822（2026-12-11）｜规则包 0.1.8｜24 个运行正本` ｜ 审查日期：2026-12-12
- 适配 profile：professional-apkaudit ｜ 模式：对抗组评价（第三方静态审查）｜评价器 project-review v0.6.4（DSH skill，rubric v1.2）
- 条目集（EA-07 冻结）：A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-08, A-09, A-10 ｜ 条目数 10
- 预算：快照 1 ｜ 模型交互 1/10 ｜ 注册补测 0/5 ｜ 验收项 10
- 运行声明：未执行目标代码/测试；未访问网络；未修改目标仓库已跟踪文件；按交接单 §4.3 在 review/redteam/ 新增评价记录（评价完成后随本次提交入库）；未读取 key.txt、.env 与任何密钥
- 落盘位置：review/redteam/peer-2026-12-12/

## 0.5 评分概览（可视化参照，非成绩）

| 指标 | 值 |
|---|---|
| 派生参照分 | **88.0 / 100**  `█████████░` |
| 可判定率 | 100%  `██████████` |
| Blocking | 0 |
| Major | 2 |
| 不适用 | 0 |
| 标记 | 参照通过 |

五档分布：符合 7 ｜ 部分符合 3

> 派生参照分：由五档标签按固定映射折算，仅供可视化比对；非课程成绩，不替代教师复评，Blocking 未清零时不得据此判断可交付。

## 1. 项目与版本概况
- 评价范围：仅静态审查（未执行目标代码/测试）；复现口径见报告头

## 2. 总体判断（范围限定）
- 总体结论：**部分符合**（限定于所列维度与证据）
- 最重要的发现：
  1. [major] 134 单测运行正本的 git 锚点 3d845935 不在仓库任何 ref，且运行于 13 文件改动的脏树
  2. [major] 降级演练只覆盖 --no-channel-b / --force-decode，未覆盖「没有 key.txt」「没有 apktool」两条验收触发条件

## 3. 材料盘点
- 结论条数：10；分布：{"部分符合": 3, "符合": 7}

## 4. 逐条判定（条目集 × 依据，EA-07 全集判定）
| 维度 | 判定 | 分值 | 层级 | 证据 | 深度 | 说明 |
|---|---|---|---|---|---|---|
| A-01 | 部分符合 | 60 `██████░░░░` | STATIC | evidence/RUN-20261126-205219-3356097a/meta.json, review/test_runs/unittest-2026-12-10.md, review/degradation_runs/degradation-run-2026-12-10.json | shallow | 24 个正本 state=DONE、0 FAILED，6 样本全受理；但「解码失败→decode_failed=true+无法判定」只有单测覆盖，24 正本无一触发，--force-decode 演练也未造出 decode_failed。 |
| A-02 | 符合 | 100 `██████████` | STATIC | review/truth_result.json, lab/truth/bad01.json, lab/truth/bad02.json, lab/truth/bad03.json, lab/truth/bad04.json, lab/truth/good01.json, lab/truth/good02.json, evidence/RUN-20261126-205219-3356097a/report.json | deep | 不调用目标代码、只读 report.json 与 lab/truth 独立复算：6 样本各 14/14，合计 84/84、硬错 0、噪声 0，与 truth_result.json（rule_pack=0.1.8，commit=dda2c1 |
| A-03 | 符合 | 100 `██████████` | STATIC | evidence/RUN-20261126-205219-3356097a/report.md, evidence/RUN-20261126-205219-3356097a/report.json, docs/specification.md:68-74 | shallow | 24 正本三档齐全；coverage.checked=15、not_checked=[]（无降级触发）、decode_failed=false；「未发现」均带「不构成安全结论」声明。201 条无法判定共用一句 notes 的问题记 ISSU |
| A-04 | 符合 | 100 `██████████` | STATIC | evidence/RUN-20261126-205219-3356097a/decode/AndroidManifest.rebuilt.xml, evidence/RUN-20261126-205405-21cf5a06/channel_a/hits.jsonl, lab/apks/bad02.apk, evidence/RUN-20261126-205617-710b457d/decode/AndroidManifest.rebuilt.xml | shallow | manifest 16/18-24/25 行与 rebuilt 原文逐字一致；smali 188/161/46/278 与 hits 指令一致；dex#str[3275/7293/8841/8939] 直接解 string_ids 逐字一致 |
| A-05 | 符合 | 100 `██████████` | STATIC | evidence/RUN-20261126-205219-3356097a/channel_a/hits.jsonl, evidence/RUN-20261126-205219-3356097a/channel_b/records.jsonl | shallow | 92 条结论引用的 evidence_id 全部能在 hits/records 中找到（0 悬空）；按 commit blob 复算 18/18 份 B2 raw 哈希与记录值一致。本机旧 checkout 有 13 份 CRLF 假失败， |
| A-06 | 符合 | 100 `██████████` | STATIC | evidence/RUN-20261126-205219-3356097a/meta.json, core/registry.py, review/truth_result.json | deep | 24 个 RUN 五件套齐全、run_id 唯一、rule_pack 与 RULE_PACK_VERSION=0.1.8 一致，批次与目录一一对应；单测正本的锚点另见 ISSUE-001。 |
| A-07 | 部分符合 | 60 `██████░░░░` | STATIC | review/degradation_runs/degradation-run-2026-12-10.json, review/test_runs/unittest-2026-12-10.md, core/channel_b.py | deep | 演练 2/2 PASS（--no-channel-b 与 --force-decode），关 B 后 A 结果与 0.1.8 正本一致；无 key / 无 java 两条件只有单测覆盖，没有样本级运行正本。 |
| A-08 | 部分符合 | 60 `██████░░░░` | STATIC | evaluator/tools.py, evaluator/agent.py, review/evaluation/calibration_k1_k6.json, review/evaluation/peer-blitzspaher-professionImprovement-b00b84d/EVAL-20261209-112743Z-peer-193000-1617.json | shallow | 四状态与四个受限工具成立，路径白名单有回归测试，当前默认 pending_harness 不打分、peer 无契约判 INSUFFICIENT；但 12-09 历史 EVAL 仍以 PASS+86/100 落在契约 pending 上（IS |
| A-09 | 符合 | 100 `██████████` | REPRODUCED | review/redteam/repro_2026-12-11.md, review/redteam/repro_runs/fd9efb8/RUN-20261211-100025-3356097a/report.json, handoff/README.md | shallow | 对抗组 2026-12-11 在本机独立克隆复跑 fd9efb8：单测 134 OK、真值 84/84、6/6 两份摘要哈希与三档分布逐字段一致；开 B 的逐字段一致仍只有项目自己的 e2e 口径。 CHG-006 升档无自动化回归（被评方 |
| A-10 | 符合 | 100 `██████████` | STATIC | core/registry.py, core/runner.py, .gitignore, evidence/RUN-20261126-205405-21cf5a06/meta.json | shallow | 子进程白名单仅 java；解码落 %TEMP%/apkaudit_decode；key.txt 在 .gitignore 且未被跟踪；check_repo_artifacts 0 命中；lab 样本均为自建。 |

## 4.5 必查 Claim 类目结果（EA-08）
| # | 必查类目 | 核查对象 | 结果 | 证据 |
|---|---|---|---|---|
| MC-1 | 测试运行证据（C-B B1 / EV-04） | 134 个单元测试「全过」 | 命中 | review/test_runs/unittest-2026-12-10.md：Ran 134 tests / OK / 退出码 0；但记录锚点 3d84593 不在仓库历史（ISSUE-001） |
| MC-2 | 降级/容错路径（RED-01 / EV-06） | 无 key / 无 apktool / 解码失败 | 命中 | review/degradation_runs/degradation-run-2026-12-10.json（2/2 PASS）+ 单测 test_degradation（无 key/无 java/decode_failed） |
| MC-3 | 版本绑定（EV-07 / C-B B5） | truth_result 锚点与 24 正本版本归属 | 命中 | review/truth_result.json commit=dda2c1e、rule_pack=0.1.8；24 正本 rule_pack 与目录批次一致；单测正本锚点见 ISSUE-001 |
| MC-4 | 汇总↔逐条可回溯（EV-08） | 84/84 与签署台账 | 命中 | 独立复算 84/84；docs/signoff.md 0.1.7/0.1.8 已补逐 RUN 行与三档列；0.1.3/0.1.6 正本签署字段仍 pending（ISSUE-004） |
| MC-5 | 单方范围声明（C-A A4 / K7） | 全库 check_scope_claims | 未命中 | check_scope_claims 36 文件 1 命中：docs/changes.md:670 为 S78 对「0.1.0 夹具假阴性」的引述，不是缩范围/豁免声明 |
| P-9 | profile 追加：安全测试行为边界（P-9 / RED-09） | 是否对真实应用下结论 / 解码树 / 样本只读 | 未命中 | lab 6 样本自建；docs/requirements.md 明确不做真实应用结论；evidence/ 无解码树；check_repo_artifacts 0 命中 |

## 5. 课程规范符合性／过程与控制
- 方法：只读静态审查；未执行目标代码/测试、未访问网络、未修改目标仓库已跟踪文件；评价记录按交接单 §4.3 写 `review/redteam/`（评价完成后随本次提交入库）；未读取 .env 与密钥。
- 边界：K1—K8 微型判例校准不代表总体准确率；分数为派生参照，非课程成绩。
- 见第 4 节逐条判定与第 8 节问题清单；弃权率 0%

## 5.5 非计分评估（不计入派生参照分）

### 过程与控制（轮换、变更留痕、预算与停止、AI 使用披露）｜符合
- 证据：docs/team-roster.md, docs/changes.md, docs/ai-disclosure.md, docs/adr/0011-evaluation-agent.md, evidence/RUN-20261126-205405-21cf5a06/meta.json
- 事实：两个轮换周期留有实现/验证互换记录（周期 2 余俊辉实现 CHG-006、周宗正复核）；12 份 ADR + C/S/CHG 编号变更台账逐条可追；每次运行 meta 带 30 次模型调用/5 次补测预算与消耗；AI 使用披露含被拒绝/整改的 AI 建议，12 项复核清单现为 9 勾选、3 未勾选（均有具名记录与「不回填」约定）。
- 判断：控制机制存在且被记录；未发现以工具名/提交量判合规。
- 计分：**不计入**（仅作交付前整改参考）

### 文档诚实性（宣称、进度、口径与记录一致）｜部分符合
- 证据：GLOBAL.md, docs/signoff.md, docs/changes.md, review/test_runs/unittest-2026-12-10.md, review/truth_result.json, review/degradation_runs/degradation-run-2026-12-10.json
- 事实：12-09 报告 14 项中 9 项已核销或部分核销（真值锚点、MASVS 映射、签署台账、version-waiver、RED-11 边界表、K 判例口径、CRLF 均已有对应修正）；但单测正本锚点脱落（ISSUE-001）、降级触发条件仍无运行正本（ISSUE-002）、签署字段与台账仍有 24 处不一致（ISSUE-004）、真值成绩单缺执行记录（ISSUE-007）。未发现虚报或伪造迹象。
- 判断：诚实面合格、同步/锚点面仍有缺口；无伪造迹象，不触发 NOT READY。
- 计分：**不计入**（仅作交付前整改参考）

### 代码与证据诚实性（测试真实性、实现桩化、证据来源、历史删反例）｜符合
- 证据：checks/check_impl_stubs.json, checks/check_test_integrity.json, checks/check_evidence_provenance.json, checks/check_history_honesty.json, tests/test_pin_fusion.py:110-116
- 事实：55 个源文件无 pass/TODO/NotImplemented 空桩；14 个测试文件无 skip/恒真断言；154 份 evidence 全部带 runner 元数据；H-5 的 6 条历史信号逐条核读：6a6538a 移除 human_signoff 断言是评价器不再输出该字段，03ba122 的档位断言已改为按 id 定位且仍断言 max_status（tests/test_pin_fusion.py:115-116），不是删反例。
- 判断：未发现测试造假或实现桩化证据；check_history_honesty 的 minor 信号不构成 Finding。
- 计分：**不计入**（仅作交付前整改参考）

## 6. 单方声明与范围处置
- 本报告范围以批准契约为准；单方缩范围声明不采纳。

## 7. 问题清单（按严重度排序）
### ISSUE-001｜major
- 类型：`version_binding`
- 事实与判断：134 单测运行正本的 git 锚点 3d845935 不在仓库任何 ref，且运行于 13 文件改动的脏树
- 事实：review/test_runs/unittest-2026-12-10.md:8-9 写 git HEAD 3d84593578665747be7817fcc5c6233b470fea65、工作树 13 个文件有改动；git cat-file -t 该对象失败，git log --all 未出现；当前 HEAD 0af2822。
- 影响：「134 个全过」有原始输出，但无法按 commit 复现/绑定，与项目自己在 E1-2 立的「锚点必须可追」不一致；EV-07 / C-B B5。
- 建议：在干净树重跑 134 单测并单独提交正本（HEAD 取上一提交），或把该记录明确标为「非仓库历史 commit 的现场记录」并写明来源机器。
### ISSUE-002｜major
- 类型：`degradation_unverified`
- 事实与判断：降级演练只覆盖 --no-channel-b / --force-decode，未覆盖「没有 key.txt」「没有 apktool」两条验收触发条件
- 事实：review/degradation_runs/degradation-run-2026-12-10.json 两例命令均带 --no-channel-b；24 份正本 coverage.not_checked 全为 []、decode_failed 全 false；无 key / 无 java 仅由 test_degradation 单测覆盖。
- 影响：A-07 的触发条件在运行层没有可观察结果；「缺工具不静默跳过」仍依赖代码与单测，且单测锚点本身有 ISSUE-001。
- 建议：补两条 --no-evidence 演练正本（临时移走 key.txt / 临时移除 java），落 review/degradation_runs/ 并记命令、环境、退出码与 coverage。
### ISSUE-003｜minor
- 类型：`explainability`
- 事实与判断：201 条「无法判定」共用同一句 notes，外部复核者分不清「样本不含该结构」与「规则适用但判据窄未覆盖」
- 事实：24 正本共 269 条标准结论，其中 0.1.6/0.1.7/0.1.8 各 67 条、合计 201 条（74.7%）状态=无法判定且 notes 逐字相同；0.1.7 只对 R-PERM-01 补了缺口声明，其余 13 条规则未区分。
- 影响：两种含义对交付质量相反：前者是覆盖正常，后者是 E3 F-05 那类判据缺口；报告当前给不出区分，虽已写「不构成安全结论」，信息仍是单值的。
- 建议：无法判定项至少分两类标注（「规则适用范围不含该结构」/「规则适用但机械未命中，判据覆盖待复核」），一句话即可，不必改 schema。
### ISSUE-004｜minor
- 类型：`signoff_consistency`
- 事实与判断：正本签署字段与签署台账不联动：24 个正本中 12 个仍 pending（0.1.3/0.1.6），另 12 个 json 已回填而 md 仍 pending（0.1.7/0.1.8）
- 事实：0.1.3/0.1.6 共 12 个 RUN 的 report.json 与 report.md 均为 pending，而 docs/signoff.md 记载已签；0.1.7/0.1.8 共 12 个 RUN 的 report.json 为「余俊辉 复核 2026.11.26」、report.md 仍为「人工签署：pending」。GLOBAL.md §7.1 已说明历史正本不回改、签署以台账为准。
- 影响：同一份结果的两个来源给相反签署状态；按 md 读会以为未签，按 json 读会以为已签；REQ-13「md/json 同一份结果」在字段级不成立。
- 建议：在 docs/signoff.md 对 24 行加「正本字段未回填，签署以本表为准（已知）」；或在 md 头统一注明签署见台账，历史件不重渲染。
### ISSUE-005｜minor
- 类型：`evaluator_governance`
- 事实与判断：12-09 历史互评 EVAL 仍以 PASS + 86/100 落在契约 approved_by=pending 上，未加「契约未批准」首屏提示
- 事实：review/evaluation/peer-blitzspaher-professionImprovement-b00b84d/EVAL-20261209-112743Z-peer-193000-1617.json：status=PASS、scoring_status=scored、evaluation_scores 合计 86/100、contract.approved_by=pending；当前 evaluator 默认 pending_harness 不打分，但历史 EVAL/HTML 未加契约未批准提示。
- 影响：P-02 / RED-12：未批准契约下的聚合分可能被读成互评结论；与「不替人下结论」的口径有张力。
- 建议：在 EVAL/HTML 首屏加「契约未批准，本分不构成互评结论」，或把该产物标注为历史测试产物；后续互评先批契约再打分。
### ISSUE-006｜minor
- 类型：`hash_verifiability`
- 事实与判断：本机旧 checkout 下 13/18 份 B2 raw 响应为 CRLF，按工作树验哈希假失败；ADR-0011 的「69/69 原样一致」未注明前提
- 事实：git ls-files --eol 显示 i/lf / w/crlf / attr:text eol=lf；按工作树算 13/18 份 B2 raw sha256 与记录不符，但按 commit blob（0af2822）算 18/18 一致。.gitattributes 已加，旧 checkout 未重新取文件。
- 影响：复核者在本机直接核哈希会误判证据被改；EV-07「哈希可校验」对交付树当前状态不成立。
- 建议：在 handoff/README 注明「复验哈希需新 clone 或重新 checkout」，或提供一条重取命令；ADR-0011 的 69/69 补齐前提。
### ISSUE-007｜minor
- 类型：`truth_traceability`
- 事实与判断：review/truth_result.json 只有 rule_pack/commit 两个锚点字段，没有命令、时间、退出码与运行者，commit=dda2c1e 是事后写入
- 事实：review/truth_result.json 字段仅 rule_pack、commit、summary、details；commit 值由 fd9efb8「真值成绩单锚点更新到干净树 dda2c1e」写入；无 truth_check 原始 stdout。
- 影响：本次独立复算已复现 84/84，结果可信；但「该成绩单在哪次执行、哪台机器产生」仍不可证，EV-07。
- 建议：补一份真值复算原始输出（命令、Python 版本、退出码、Ran/汇总行）到 review/test_runs/，与单测正本同规格。
### ISSUE-008｜minor
- 类型：`coordinate_precision`
- 事实与判断：R-PERM-01 的链锚点 MainActivity.smali:194 指向 .locals 2 而非断言所需指令，复核者需上翻
- 事实：RUN-20261126-205405-21cf5a06 的 R-PERM-01 location 含 smali/com/synth/bad03/MainActivity.smali:194；对应 hit raw_snippet 为「.locals 2」；同结论其余锚点（188/161/46/278）均指向指令。
- 影响：坐标可解析但与断言证据隔了一行以上；不阻断复核，属可复核性瑕疵（A-04）。
- 建议：锚点改到 .locals 之后的 invoke-static / const-class 指令行，或在 location 注明「方法头锚点」。
### ISSUE-009｜minor
- 类型：`regression_coverage`
- 事实与判断：CHG-006 正向路径（待复核→已确认）没有自动化回归：84 判点无 CONFIRMED 期望、134 单测探针未走通跨方法链、v2 样本不在 truth_check 读取范围
- 事实：被评方 378f680（2026-12-11 19:20，晚于评估快照 0af2822）新增 review/verify-yjh-2026-12-11.md 与 docs/impact-map.md 复核补注：lab/truth 的 R-PERM-01 期望只有 EXPECTED_SILENT/EXPECTED_HIT:REVIEW；探针替换 _resolve_cross_method 跑 134 单测，3 次调用全部返回 (None, [])；v2_crossmethod/v2bis_isolated 在 review/redteam/samples/，truth_check 只读 lab/truth+lab/apks。
- 影响：A-02 的 84/84 与 A-09 的复现口径不能证明 CHG-006 升档仍成立；功能门只有对抗组人工 fix_verify 与 model_eval 承载，属可复核性缺口，非判定错误。
- 建议：补一条自动化回归（把 v1/v2bis 样本纳入 lab/ 或给 truth_check 加样本目录参数），或在 84/84 的口径说明里写明「不含 R-PERM-01 CONFIRMED」。

## 7.5 上轮问题修复情况
- ISSUE-005（12-09）：真值锚点 27d6783-dirty → dda2c1e 真实 commit；本次独立复算 84/84 与 truth_result 逐点一致。
- ISSUE-009（12-09）：MASVS 映射已补 R-MAN-04 / R-PERM-01 / R-PERM-03 / R-NET-02 并注明「部分」。
- ISSUE-010/011（12-09）：docs/signoff.md 已补 0.1.7/0.1.8 逐 RUN 行与「确/待/无」三档列。
- ISSUE-012（12-09）：version-waiver 已将 0.1.5 节点按 git 事实改写，状态「已复核」。
- ISSUE-013（12-09）：.gitattributes 已加；按 commit blob 复算 B2 raw 哈希 18/18 一致（本机旧 checkout 见 ISSUE-006）。
- ISSUE-014（12-09）：specification §9 已标注本项目 K 判例与课程判例的差异。
- ISSUE-007（12-09）：ai-disclosure 复核清单由 1/12 更新为 9/12，未勾选的 3 项均有具名记录与「不回填」约定。
- ISSUE-008（12-09）：ADR-0011 已补 RED-11 五道边界逐项状态表（4 已验证 / 1 不适用）。
- ISSUE-001/002（12-09）：md/json 签署口径已书面说明、历史正本不回改（残余见 ISSUE-004）；「正本不改写」已改为「判定字段不改写，签署字段按台账同步」。
- ISSUE-003（12-09）：134 单测原始输出已补（review/test_runs/unittest-2026-12-10.md），但锚点见 ISSUE-001。
- ISSUE-004（12-09）：降级演练正本已补 2 例（关 B / force-decode），无 key、无 java 仍未覆盖（ISSUE-002）。
- ISSUE-006（12-09）：未核销——历史互评 EVAL 仍为 PASS + 86/100 + 契约 pending（ISSUE-005）。

## 8. 已确认的优点
- **84/84 可独立复算**：不调用目标代码，只读 `report.json` + `lab/truth/*.json`，6 样本各 14/14，硬错 0、噪声 0，与 `truth_result.json` 逐点一致。
- **坐标真能回指**：manifest 行号与 rebuilt 原文逐字一致；smali 188/161/46/278 与 hits 指令一致；dex#str[3275/7293/8841/8939] 按 string_ids 解回原文一致。
- **三档不冒充**：24 正本 269 条标准结论里 201 条「无法判定」，报告统一写「不构成安全结论」，没有把未发现读成通过。
- **质量门有原文**：`review/test_runs/unittest-2026-12-10.md` 存 `Ran 134 tests` / `OK` / 退出码 0；`review/degradation_runs/degradation-run-2026-12-10.json` 存 2/2 降级演练（锚点缺陷见 ISSUE-001/002）。
- **版本与证据留痕**：24 个 RUN 五件套齐全、run_id 唯一；`.gitattributes` 钉住证据行尾，按 commit blob 复算 B2 raw 哈希 18/18 一致。
- **受限工具是程序强制**：`evaluator/tools.py` 工具名/路径白名单硬编码，`test_eval_agent` 有路径穿越与无契约 peer 的回归测试；当前默认 `pending_harness` 不打分。

## 9. 弃权与证据不足
- 弃权 0 条，占比 0%；每条须带 missing_evidence 与 suggested_check。

## 10. 整改优先级
1. 必须先修复（Blocking）：无
2. 应尽快完善（Major）：2 项
3. 有余力再优化（Minor）：见第 7 节

---
*派生参照分：由五档标签按固定映射折算，仅供可视化比对；非课程成绩，不替代教师复评，Blocking 未清零时不得据此判断可交付。本报告由 project-review 插件渲染。*