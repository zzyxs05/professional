# 项目规范性评价报告 —— professional / APK 通用静态审计（apkaudit） @ git 301f9cf（2026-12-09）｜规则包 0.1.8｜24 个运行正本

## 0. 报告头
- 项目：professional / APK 通用静态审计（apkaudit） ｜ 目标版本：`git 301f9cf（2026-12-09）｜规则包 0.1.8｜24 个运行正本` ｜ 审查日期：2026-12-09
- 适配 profile：professional-apkaudit ｜ 模式：第三方静态审查（自评口径：条目集取 docs/specification.md §8 A-01—A-10）
- 条目集（EA-07 冻结）：A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-08, A-09, A-10 ｜ 条目数 10
- 预算：快照 1 ｜ 模型交互 18/10 ｜ 注册补测 0/5 ｜ 验收项 10
- 运行声明：未执行目标代码/测试、未起服务；只读文件与 JSON（另行只读解析 APK 内的 dex 字符串表用于坐标核对）；未访问网络；未写入目标仓库（评价产出写入 review/evaluations/2026-12-09/）；未读取 key.txt、.env 与任何密钥
- 落盘位置：review/evaluations/2026-12-09/

## 0.5 评分概览（可视化参照，非成绩）

| 指标 | 值 |
|---|---|
| 派生参照分 | **80.0 / 100**  `████████░░` |
| 可判定率 | 100%  `██████████` |
| Blocking | 0 |
| Major | 8 |
| 不适用 | 0 |
| 标记 | 参照通过 |

五档分布：符合 5 ｜ 部分符合 5

> 派生参照分：由五档标签按固定映射折算，仅供可视化比对；非课程成绩，不替代教师复评，Blocking 未清零时不得据此判断可交付。

## 1. 项目与版本概况
- 评价范围：仅静态审查（未执行目标代码/测试）；复现口径见报告头

## 2. 总体判断（范围限定）
- 总体结论：**部分符合**（限定于所列维度与证据）
- 最重要的发现：
  1. [major] 同一份结果的 md/json 签署字段不一致：0.1.7/0.1.8 共 12 个 RUN 的 report.json 写「余俊辉 复核 2026.11.26」，report.md 同一结论写「人工签署：pending」
  2. [major] 「正本不改写」的对外宣称与实际就地回填 human_signoff 的事实冲突
  3. [major] 「94 个单元测试全过」在仓库内没有任何原始运行输出，只能按 CLAIM_ONLY 计

## 3. 材料盘点
- 结论条数：10；分布：{"部分符合": 5, "符合": 5}

## 4. 逐条判定（条目集 × 依据，EA-07 全集判定）
| 维度 | 判定 | 分值 | 层级 | 证据 | 深度 | 说明 |
|---|---|---|---|---|---|---|
| A-01 | 部分符合 | 60 `██████░░░░` | STATIC | evidence/RUN-20261126-205219-3356097a/meta.json, cli.py:100-107, scripts/e2e.py:38-48 | deep | 24 个正本（4 个规则包 × 6 样本）全部 state=DONE，无一 FAILED，lab 样本全受理；但「解码失败输出 decode_failed=true + 无法判定」这一支在 24 份正本中无一触发（coverage.deco |
| A-02 | 符合 | 100 `██████████` | STATIC | review/truth_result.json, evidence/RUN-20261126-205219-3356097a/report.json, lab/truth/bad01.json, docs/specification.md:128-142 | deep | 按 specification §6 口径独立复算（不调用目标代码，只读取最新 RUN 的 report.json 与 lab/truth/*.json）：6 样本 × 14 规则 = 84 判点，一致 84、硬错 0（FP/漏检/档位错  |
| A-03 | 部分符合 | 60 `██████░░░░` | STATIC | evidence/RUN-20261126-205617-710b457d/report.md:1-40, evidence/RUN-20261126-205617-710b457d/report.json, docs/changes.md:558, docs/changes.md:729 | deep | md/json 都有三档结构与覆盖声明（checked 15 / not_checked 0 / decode 正常），「未发现」带「不构成安全结论」声明；但 0.1.7/0.1.8 共 12 个 RUN 的 report.json 写「余 |
| A-04 | 符合 | 100 `██████████` | STATIC | evidence/RUN-20261126-205405-21cf5a06/decode/AndroidManifest.rebuilt.xml:5, evidence/RUN-20261126-205330-232666b8/channel_a/hits.jsonl, lab/apks/bad02.apk, docs/specification.md:97-106 | deep | 已确认/待复核结论定位覆盖 28/28；manifest 坐标抽查（R-MAN-02 第 5/6 行）与 rebuilt manifest 原文逐字一致；dex#str[索引] 6 处按 string_ids 表解回真串（AKIAIOSFO |
| A-05 | 符合 | 100 `██████████` | STATIC | evidence/RUN-20261126-205405-21cf5a06/channel_a/hits.jsonl, evidence/RUN-20261126-205405-21cf5a06/channel_b/records.jsonl, core/evidence.py | shallow | 0.1.8 六正本共 92 条结论的 evidence_id 全部能在 hits/records.jsonl 找到（0 悬空）；source_sha256 与 lab/apks 实算一致；B 侧 raw_response_sha256 69 |
| A-06 | 符合 | 100 `██████████` | STATIC | evidence/RUN-20261126-205405-21cf5a06/meta.json, core/registry.py:8, core/evidence.py:67, tests/test_evidence_store.py | shallow | 24 个 RUN 的 meta.rule_pack、report.versions.rule_pack 与目录批次一一对应（0.1.3/0.1.6/0.1.7/0.1.8 各 6），当前批 0.1.8 与 registry.RULE_PAC |
| A-07 | 部分符合 | 60 `██████░░░░` | STATIC | core/channel_b.py:153-181, cli.py:104-147, core/adapters.py:74, handoff/README.md:54-58 | deep | 降级实现可见：无 key/端点不可用 → res.reason「B 通道未运行」（channel_b.py:161/180）→ cli.py:146 追加进 coverage.not_checked；缺 java 时 adapters.py |
| A-08 | 部分符合 | 60 `██████░░░░` | STATIC | evaluator/tools.py:18-26, evaluator/tools.py:186-218, review/evaluation/peer-blitzspaher-professionImprovement-b00b84d/EVAL-20261209-112743Z-peer-193000-1617.json, review/evaluation/calibration_k1_k6.json | deep | 四状态与受限工具成立：tools.py 白名单程序强制（无任意 Shell/URL，路径穿越拒绝有测试），输出 score_suggestion=null，K-1—K-6 快路径与 llm 路径各 6/6；但互评产物在同文件里标注 cont |
| A-09 | 部分符合 | 60 `██████░░░░` | CLAIM_ONLY | scripts/e2e.py:56-140, review/redteam/e1_run_record.md:33, handoff/README.md:36-46 | deep | e2e 的归一化口径与 A-09 契约一致（只比 14 条标准规则结论，B 侧波动单列 WARN），self 记录一次 PASS；但 24 个正本里没有任何「同 APK + 同版本」的两次运行（0.1.8 每样本仅 1 份），复现结论目前只 |
| A-10 | 符合 | 100 `██████████` | STATIC | core/registry.py:359, core/runner.py:76-81, evidence/RUN-20261126-205405-21cf5a06/meta.json, .gitignore:2, docs/changes.md:191 | shallow | 子进程白名单为 {'java','java.exe'} 并在 runner.run_subprocess 强制；解码目录实测在 %TEMP%/apkaudit_decode；key.txt 在 .gitignore 且 git ls-fil |

## 4.5 必查 Claim 类目结果（EA-08）
| # | 必查类目 | 核查对象 | 结果 | 证据 |
|---|---|---|---|---|
| MC-1 | 测试运行证据（C-B B1 / EV-04） | 94 个单元测试「全过」宣称（README:23、GLOBAL:68、PLAN:30、HARNESS:187、handoff:39） | 命中 | test_files 12、python_test_cases 94（check_test_evidence --root），但 evidence/ 与 review/ 中无任何 unittest 原始输出（无 'Ran 94 tests'/'OK'/退出码）；该宣称只能按 target_claim/CLAIM_ONLY 计 |
| MC-2 | 降级/容错路径（RED-01 / EV-06） | 无 key.txt → B 跳过并声明；无 apktool → P/C/N 进未覆盖；解码失败 → decode_failed=true | 命中 | 24 份正本 coverage.not_checked 全为 []、decode_failed 全 false；代码路径在 channel_b.py:161/180、cli.py:146、adapters.py:74 可读，但无任何运行正本触发，属断链候选（见 ISSUE-004/A-07） |
| MC-3 | 版本绑定（EV-07 / C-B B5） | review/truth_result.json 的 rule_pack/commit 锚点；24 个 RUN 的版本归属 | 命中 | truth_result 写 rule_pack=0.1.8 / commit=27d6783-dirty（当前 HEAD 301f9cf，工作树干净），锚点是未提交工作树；0.1.3/0.1.6 正本与当前 0.1.8 契约并存，靠 signoff 台账区分批次 |
| MC-4 | 汇总↔逐条可回溯（EV-08） | signoff 台账结论数（如 bad01「14（6/0，另 B 侧 2）」）与 report.json 逐条 | 命中 | 0.1.6 bad01 实际 16 条结论 = 6 已确认 + 2 待复核 + 8 无法判定，台账列只写「已确认/待复核」两档，8 条无法判定未入表；0.1.7/0.1.8 批次无逐 RUN 台账行，仅正文一句「各批次均已由本组抽验签署」 |
| MC-5 | 单方范围声明（C-A A4 / K7） | 全库 check_scope_claims 扫描（36 个文件） | 未命中 | 唯一命中 docs/changes.md:666 为变更记录里对「0.1.0 夹具跳过判点完整性检查」这一假阴性的引述，不是缩范围/豁免声明；未发现「本版本不在考核范围」式单方声明 |
| P-9 | profile 追加：安全测试行为边界（P-9 / RED-09） | 是否对真实上架应用下结论；解码树是否入库；样本是否只读 | 未命中 | lab/apks 6 个样本均为自建（sha256 与 meta 一致），docs/requirements.md §6 明确不做真实应用结论；evidence/ 下无解码树（仅 decode/AndroidManifest.rebuilt.xml 单一重建文件）；check_repo_artifacts 0 命中 |

## 5. 课程规范符合性／过程与控制
- 方法：只读静态审查，未执行目标代码/测试、未访问网络、未写入目标仓库、未读取 .env 与密钥。
- 边界：K1—K8 微型判例校准不代表总体准确率；分数为派生参照，非课程成绩。
- 见第 4 节逐条判定与第 8 节问题清单；弃权率 0%

## 5.5 非计分评估（不计入派生参照分）

### 过程与控制（轮换、变更留痕、预算与停止、AI 使用披露）｜符合
- 证据：docs/team-roster.md:18-23, docs/changes.md:1-60, docs/ai-disclosure.md:10-35, evidence/RUN-20261126-205405-21cf5a06/meta.json
- 事实：两个轮换周期都留了实现/验证互换记录（周期 2：余俊辉实现 CHG-006、周宗正复核）；12 份 ADR + 变更卡（C/S/CHG 编号）逐条可追；每次运行 meta 带 30 次模型调用 / 5 次补测预算与消耗；AI 使用披露含 4 条被拒绝/整改的 AI 建议（含「否定式禁令」整改）。
- 判断：控制机制存在且被记录，未发现以工具名判合规的问题。
- 计分：**不计入**（仅作交付前整改参考）

### 文档诚实性（宣称、进度、口径与记录一致）｜部分符合
- 证据：GLOBAL.md:67, docs/changes.md:558, docs/changes.md:687, docs/ai-disclosure.md:62-75, evidence/RUN-20261126-205405-21cf5a06/report.md
- 事实：对已认的偏差（84/84 收缩为回归门、B 侧疑点未清零、pin_evidence 语义强度未实现、真实应用能力未证明）都写得很直白，未见虚报；但「正本不改写」与就地回填签署冲突、待复核清单未同步、md/json 签署字段不一致三处属口径与同步问题。
- 判断：部分符合：诚实面合格，同步面有缺口；无伪造迹象，故不触发 NOT READY。
- 计分：**不计入**（仅作交付前整改参考）

### 代码与证据诚实性（测试真实性、实现是否桩化、证据来源、历史是否删反例）｜符合
- 证据：checks:check_impl_stubs(0), checks:check_test_integrity(0), checks:check_evidence_provenance(154/154), checks:check_history_honesty(7 signals), git show 6a6538a
- 事实：55 个源文件无 pass/TODO 空桩；12 个测试文件无 skip/恒真断言；154 份 evidence 全部带 runner 元数据；历史 7 处「弱化行」核读为 S35/S36「评价输出删签署字段」与档位上限断言改为动态取值（test_pin_fusion.py:110-114 仍断言档位不超过 max_status），非删反例。
- 判断：符合：未发现测试造假或实现桩化的证据。
- 计分：**不计入**（仅作交付前整改参考）

## 6. 单方声明与范围处置
- 本报告范围以批准契约为准；单方缩范围声明不采纳。

## 7. 问题清单（按严重度排序）
### ISSUE-001｜major
- 类型：`claim_impl_mismatch`
- 事实与判断：同一份结果的 md/json 签署字段不一致：0.1.7/0.1.8 共 12 个 RUN 的 report.json 写「余俊辉 复核 2026.11.26」，report.md 同一结论写「人工签署：pending」
- 事实：逐 RUN 统计（只读 JSON+md）：RUN-20261126-205405-21cf5a06 等 12 个目录 json 全部为签署值，md 仍全为 pending；0.1.3/0.1.6 批次两边一致为 pending。
- 影响：REQ-13「report.md 与 report.json 同一份结果」在字段级不成立；复核者按 md 读会以为报告未签署，按 json 读会以为已签署。
- 建议：二选一：重新渲染这 12 份 report.md；或把 human_signoff 从渲染层移除并在 md 头注明「签署见 docs/signoff.md」。
### ISSUE-002｜major
- 类型：`doc_consistency`
- 事实与判断：「正本不改写」的对外宣称与实际就地回填 human_signoff 的事实冲突
- 事实：GLOBAL.md:67 与 handoff/README.md:4 写「已入库，不改写」；docs/changes.md:558(S52)/:687(S87)/:729(S96) 记录把 0.1.6/0.1.7 正本的 human_signoff 从 pending 同步为台账事实；代码侧 core/fusion.py:233、cli.py:101、core/summary.py:294 只产出 pending。
- 影响：证据正本不再是工具输出；任何人重跑同一 APK 得到的 report.json 与入库版本不同，A-09 的逐字段一致口径需要重述，「只增不改」的纪律说明也要改。
- 建议：把「签名回填」写成显式流程（谁、何时、以什么字段），并在 GLOBAL/handoff 把「不改写」改为「仅签署字段按台账同步，判定字段不改」；或改由 review/ 侧台账承载签署，不动 evidence/。
### ISSUE-003｜major
- 类型：`test_evidence_missing`
- 事实与判断：「94 个单元测试全过」在仓库内没有任何原始运行输出，只能按 CLAIM_ONLY 计
- 事实：README.md:23、GLOBAL.md:68、PLAN.md:30、HARNESS.md:187、handoff/README.md:39 均宣称 94 全过；check_test_evidence 在 evidence/ 只找到 24 份 report.json（审计运行），无 unittest 日志；review/ 下三次审查记录分别写 61/70/72 通过，与 94 不同批。
- 影响：质量门的一半（单测）不可复核；给出 84/84 之外的第二个「全过」结论时，读者无法区分「跑了」与「写了」。
- 建议：存一条运行正本（命令、Python 版本、退出码、'Ran 94 tests … OK' 原文）到 evidence/ 或 review/，并在 handoff 指明文件路径。
### ISSUE-004｜major
- 类型：`degradation_unverified`
- 事实与判断：三条降级路径（无 key.txt、无 apktool、解码失败）在 24 份正本与测试里都没有被触发过
- 事实：24 份 report.json 的 coverage.not_checked 全为 []，decode_failed 全 false；测试集中在解析/判定（tests/test_channel_b.py 只测 verdict 解析与 key 读取），没有「缺 key → 覆盖声明」「缺 java → 语义类未覆盖」的断言；工作区存在 key.txt。
- 影响：A-07 与 A-01 的失败支只有代码可读，没有可观察结果；一旦真实环境缺工具，「不静默跳过」这一核心承诺没有运行证据。
- 建议：补两份运行正本（无 key / 无 java），或补两条单测直断 coverage.not_checked 的内容。
### ISSUE-005｜major
- 类型：`version_binding`
- 事实与判断：真值成绩单锚点为 27d6783-dirty，对应未提交工作树，无法按 commit 复现
- 事实：review/truth_result.json 头部 rule_pack=0.1.8、commit=27d6783-dirty；27d6783 本身上一版写的是 commit=b420e5f（无 dirty），132ed80 又改成 27d6783-dirty；当前 HEAD=301f9cf、工作树干净。
- 影响：本轮独立复算能复现 84/84（结论未变），但「这份成绩单是哪份代码跑出来的」仍不可按 commit 核对；与项目自己在 events.md E1-2 立的规矩（锚点必须可追）不符。
- 建议：在干净树上重跑 truth_check --no-run 并单独提交成绩单，使 commit 字段等于上一提交哈希。
### ISSUE-006｜major
- 类型：`evaluator_governance`
- 事实与判断：互评输出在契约未批准（approved_by=pending）时给出 PASS 与 86/100 聚合分
- 事实：review/evaluation/peer-blitzspaher-professionImprovement-b00b84d/EVAL-20261209-112743Z-peer-193000-1617.json 的 contract.approved_by='pending（未经目标方与教师签署批准）'，status=PASS，evaluation_scores 合计 86/100，HTML 首屏「86/100」大字；rubric.json 自述「待教师确认后冻结，未确认前为内部草案」。
- 影响：与 P-02/RED-12「评价前冻结契约与版本」以及「不替人下结论」的自述冲突；该分数若被当作互评依据，等于单方定义契约后自行评分。
- 建议：契约未批准时禁止输出聚合分与 PASS（降为 INSUFFICIENT_EVIDENCE），或在产物首屏注明「契约未批准，本分数不构成互评结论」。
### ISSUE-007｜major
- 类型：`doc_consistency`
- 事实与判断：签署前「待人工复核清单」12 项中 11 项仍为未勾选，与签署台账宣称的复核完成冲突
- 事实：docs/ai-disclosure.md:62-75 清单仅勾选真值表一项；未勾选项包括 specification 规则契约、FP/噪声判定规则、5 条坐标抽验、ADR-0007—0010 支撑证据、decision-log 13 条；而 docs/signoff.md:52-63 与 decision-log 已记「84 判点全量审核无异议」「13 条决策余俊辉已复核」。
- 影响：读者无法判断哪些复核真发生过；清单与台账互为反证，属「汇总不能回到逐条」的同类问题。
- 建议：同步清单（勾选已做的并写日期/签署人）或注明「本清单为 11-18 快照，后续复核见 signoff.md」。
### ISSUE-008｜major
- 类型：`course_compliance`
- 事实与判断：评价器五道边界（RED-11）未逐项标注「已验证/未验证/不适用」
- 事实：总档.md:96 列了五条边界；ADR-0011 §后果 只逐条谈了部分（契约隔离、受控 runner 未接入、路径白名单），未形成逐项状态表；「教师保留测试不交给学生 Agent」「Hash 只证完整性不证真实性」两条无对应标记。
- 影响：RED-11 要求不得默认通过；缺逐项标注时，边界是否成立只能靠读者推断。
- 建议：在 ADR-0011 或 HARNESS 里加一张五道边界表（边界｜本项目做法｜状态｜依据），对未验证项明写「未验证」。
### ISSUE-009｜minor
- 类型：`standard_coverage`
- 事实与判断：MASVS 控制组映射未覆盖全部 14 条规则
- 事实：docs/research/apk-audit-landscape.md:105-114 的映射表覆盖 PLATFORM/NETWORK/CODE/STORAGE/PRIVACY，未出现 R-MAN-04（debuggable/allowBackup）、R-PERM-01（调度×敏感 API）、R-PERM-03（声明与使用不一致）。
- 影响：profile P-2 要求「每规则至少映射 1 控制组」；缺口未显式列为未覆盖。
- 建议：补三行（如 R-PERM-01/R-PERM-03 → MASVS-PLATFORM，R-MAN-04 → MASVS-RESILIENCE/PLATFORM 并注明「部分」）。
### ISSUE-010｜minor
- 类型：`traceability`
- 事实与判断：0.1.7/0.1.8 两个批次没有逐 RUN 签署台账行
- 事实：docs/signoff.md:18 用一句「各批次均已由本组抽验签署」覆盖 24 份正本，表格只列 0.1.3 与 0.1.6 两批；0.1.7/0.1.8 的签署事实只散落在 changes.md S87/S96。
- 影响：「汇总能回到逐条」在最新两批上要靠正文一句话，无法逐份核对签署人与日期。
- 建议：补两张 6 行表（RUN｜样本｜结论数｜签署人｜日期），或把 S87/S96 的清单并入 signoff。
### ISSUE-011｜minor
- 类型：`traceability`
- 事实与判断：签署台账的结论数列只写「已确认/待复核」，把「无法判定」档漏在表外
- 事实：docs/signoff.md:43 记 bad01「14（6/0，另 B 侧 2）」，而该 RUN 的 report.json 是 16 条：6 已确认 + 2 待复核 + 8 无法判定；14 条标准结论里 8 条是「无法判定」。
- 影响：表头「标准结论（已确认/待复核）」易被读成 14 条都查了且无问题；P-5 要求三档分布可见。
- 建议：表头改为「已确认/待复核/无法判定」，或加一列「无法判定」。
### ISSUE-012｜minor
- 类型：`version_binding`
- 事实与判断：version-waiver 仍列 0.1.4→0.1.5 一行，而 git 历史中从未出现 0.1.5
- 事实：docs/version-waiver.md:24 有「0.1.4 → 0.1.5」变更行；core/registry.py 的版本序列是 0.1.3→0.1.4→0.1.6→0.1.7→0.1.8（git 逐次比对），无 0.1.5；docs/events.md:170 已承认该行无法自证，但文件状态仍为「复核中」。
- 影响：版本链路里留了一个不存在的节点，读者按 0.1.5 找产物会找不到。
- 建议：把该行标注为「未落版本记录的计划项」或删掉，并把文件状态改为「已复核」。
### ISSUE-013｜minor
- 类型：`hash_verifiability`
- 事实与判断：13/69 份 B2 raw 响应的 sha256 在 Windows 默认换行转换下校验失败
- 事实：逐条重算 raw_response_sha256：56 份原样一致，13 份（全部 b2_response）不一致；对 13 份做 CRLF→LF 归一化后全部与记录值一致；仓库无 .gitattributes，core.autocrlf=true。
- 影响：A-05「哈希可校验」在 Windows 检出环境下会假失败，复核者可能误判证据被改。
- 建议：加 .gitattributes（*.txt text eol=lf）或在存盘时对内容做 LF 归一化后再算哈希，并在 HARNESS 注明。
### ISSUE-014｜minor
- 类型：`evaluator_calibration`
- 事实与判断：自建 K-1—K-6 判例的期望与课程判例定义不同，文档未标明「自定义」
- 事实：docs/specification.md:184-191 的 K-3 期望 FAIL、K-6 期望 INSUFFICIENT_EVIDENCE；课程判例 K3 是「只有自述→证据不足」、K6 是「批准的不适用」。calibration_k1_k6.json 与 _llm.json 均 6/6，但判例语义已被替换。
- 影响：「K-1~K-6 校准 6/6」被读成通过课程判例；实际是通过本组重定义的同名判例。
- 建议：在 specification §9 与 handoff 注明「判例为本项目口径，与课程判例的差异见附录」，或补课程原判例。

## 8. 已确认的优点
- 84/84 可独立复算：按 specification §6 口径只读 report.json 复算，一致 84、硬错 0，与 truth_result.json 逐点 0 差异；EXPECTED_SILENT 也要求出结论（无结论记漏检），不存在「没命中就当没查」。
- 坐标真能回指：dex#str[索引] 抽 6 处按 string_ids 表解回原文（AKIA… 示例键、ghp_… 令牌、http://10.0.0.8:8080/api），manifest 行号与 rebuilt 原文逐字一致；「无法判定」不编位置。
- 三档不冒充：92 条结论里 67 条是无法判定，报告与 md 都写明「机械规则已执行、未命中，不构成安全结论」，没有把未发现读成通过。
- 诚实收缩口径：E1 三条质询（同源偏差、成绩单无 commit 锚、pin_evidence 语义强度未实现）全部书面认下，84/84 降级为「自建靶场回归门」，报告不出现「检出率」。
- 受限工具是程序强制：四工具白名单 + 路径白名单在 evaluator/tools.py 里硬编码，路径穿越与未注册测试有回归测试；模型不参与四状态判定。
- 版本与预算留痕：24 个 RUN 的 run_id/apk sha256/rule_pack/toolchain/budget 五件套齐全，run_id 撞号即拒绝；规则包 0.1.8 与 registry 常量一致。
- 文档工程化：docs/changes.md 编号变更台账 + 12 份 ADR + 决策日志 + 签署台账，多数宣称能追到具体文件与行。

## 9. 弃权与证据不足
- 弃权 0 条，占比 0%；每条须带 missing_evidence 与 suggested_check。

## 10. 整改优先级
1. 必须先修复（Blocking）：无
2. 应尽快完善（Major）：8 项
3. 有余力再优化（Minor）：见第 7 节

---
*派生参照分：由五档标签按固定映射折算，仅供可视化比对；非课程成绩，不替代教师复评，Blocking 未清零时不得据此判断可交付。。本报告由 project-review 插件渲染。*