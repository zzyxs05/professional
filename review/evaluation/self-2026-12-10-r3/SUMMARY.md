# 本组项目评价 · 2026-12-10 r3（评价器 self 模式）

> 口径：`python cli.py evaluate`，纯 harness（不调模型、不用 key）。审查对象为规则包 0.1.8 的 6 个运行正本；
> 评分对象为本组项目证据（S1—S4）。产物目录 `review/evaluation/self-2026-12-10-r3/`。
> 工作树 HEAD `fd9efb8`（clean，无未提交改动、无冲突标记），Python 3.14.8。
> 评测分是分项参照，**不是课程最终成绩**；四状态只覆盖引用/版本/结构/字段层，结论语义正确性仍待人工复核。

## 1. 总结论

| 项 | 结果 |
|---|---|
| 四状态（6 个 RUN） | **PASS ×6**（无 FAIL / INSUFFICIENT_EVIDENCE / NOT_APPLICABLE） |
| 证据审查项 | **10/10 PASS ×6**（每 RUN 32 个字段，6×32 全 `match`，无 mismatch / missing） |
| 版本核对 | 6 份 `version_check.mismatch=false`（报告 0.1.8 ↔ 契约 0.1.8） |
| 判定指纹 | 与今日上午两批（`self-2026-12-10`、`-r2`）逐字节一致 → 同快照重跑可复现 |
| 84 判点复算 | 本次在干净树重算：**一致 84、硬错 0、噪声 0**（`recompute_84.json`） |
| S1—S4 参照分 | **89 / 100**（较 r2 的 84 上调 5，逐项理由见 §3、§4；2026-12-11 更正为 **91**，见 §7） |

一句话：**机械层没有任何新增缺口；分数上调来自 r2 之后两个提交把当时扣分的具体事项闭合了，不是放宽口径。**

## 2. 六个正本

| RUN | 样本 | 结论数 | 审查项 | 字段核对 | 版本 | 状态 | 判定指纹 |
|---|---|---|---|---|---|---|---|
| RUN-20261126-205219-3356097a | bad01 | 18 | 10/10 PASS | 32/32 match | 一致 | PASS | 894ed007363fed51 |
| RUN-20261126-205330-232666b8 | bad02 | 15 | 10/10 PASS | 32/32 match | 一致 | PASS | 414254e89423e1b7 |
| RUN-20261126-205405-21cf5a06 | bad03 | 15 | 10/10 PASS | 32/32 match | 一致 | PASS | 4ecb60fc9787ab66 |
| RUN-20261126-205537-e1152264 | bad04 | 14 | 10/10 PASS | 32/32 match | 一致 | PASS | c90c02ed47c27996 |
| RUN-20261126-205607-4cbacbdd | good01 | 14 | 10/10 PASS | 32/32 match | 一致 | PASS | 9f4e1f2826fa5650 |
| RUN-20261126-205617-710b457d | good02 | 16 | 10/10 PASS | 32/32 match | 一致 | PASS | 5b784b3199afa442 |

> 指纹算法见 `evaluator/agent.py::_mechanical_verdict`，只含 run_id / 状态 / 字段三态 / 版本核对，
> 不含时间、eval_id、模型文本。good01 的 reason 是「判点全部执行、机械未命中（干净样本）」，其余 5 个是
> 「引用、版本、结构检查通过」——两种 PASS 含义不同，不要混读。

## 3. 评分：为什么从 84 调到 89

r2 的 84 是**沿用**上午基线（当时工作树有未解决的合并冲突，重打分会把改动混进依据）。现在树已 clean，
且 r2 §5 列的四条待处理项已被两个提交处置，逐条复核后按证据重打：

| 子项 | r2 | 本次 | 变化依据（可核） |
|---|---|---|---|
| S1.功能与安全验证 | 12/14 | **13/14** | 单测原始输出已入库：`review/test_runs/unittest-2026-12-10.md` 有 `Ran 134 tests` / `OK`（原文第 158/160 行）。降级支仍只覆盖 `--no-channel-b` 与 `--force-decode`（后者解码成功），**无 key / 无 java / 解码失败三条仍未触发**，扣 1 分保留 |
| S1.变化修复 | 7/8 | **8/8** | 唯一扣分项就是回归里的单测缺原始输出，现已可复核 |
| S1.交接发布 | 7/8 | **8/8** | signoff 已补四批 24 个 RUN 的逐行登记（含对抗组 2026-12-10），不再只有一句总述；peer 未执行在 `handoff/README` §6 如实声明 |
| S1.治理 | 3/4 | **4/4** | 签署逐份登记 + `docs/ai-disclosure.md` §5 明确「清单是 11-18 快照、勾选不回填」，消除清单与台账互为反证 |
| S2.工程实验与取舍 | 12/15 | **13/15** | 真值锚点从 dirty 工作树改为干净 commit（`review/truth_result.json` 记 `dda2c1e`），本次可按 commit 复算 → 该扣分闭合；实验只 1 条规则 × 6 自建样本，-2 保留 |
| 其余 10 项 | 不变 | — | 未见新证据，未加分 |

**89 = 6+5+13+8+8+4+13+4+4+3+2+6+6+4+3。** 未加分的项与 r2 相同：
S3.校准（判例按本项目口径重定义未逐条标注，4/5）、S3.实际复核（评价器自身仍无第三方交叉复核，3/4）、
S4 四项（自述只到 CLAIM_ONLY：6/8、6/8、4/5、3/4）。

## 4. 只陈述事实的复核发现

1. **降级支仍是缺口，别把两条演练读成三条**：`review/degradation_runs/degradation-run-2026-12-10.json`
   是 `--no-channel-b` 与 `--force-decode` 两条，且两条解码都成功（`decode_failed=false`）。
   「无 key 走 B 降级」「无 java 走语义类降级」「apktool 解码失败」三条路径**在库内仍无运行记录**。
   提交信息写「闭合自评 r2 复核发现」，实际只闭合了其中一部分。
2. **真值锚点与 HEAD 差一个提交，属预期**：`truth_result.json` 记 `commit=dda2c1e`，HEAD 是 `fd9efb8`，
   后者只改了锚点这一件事（提交信息自述）。代码未变，本次 `--no-run` 复算 84/84 一致。
3. **对抗组复核是真的、也有底稿**：`review/redteam/signoff_recheck_2026-12-10.md` 有 24 个正本的机械计数
   （非台账抄录）+ 5 条正向 1 条反向坐标抽验，其中 R-NET-01 一条是「语义一致、非逐字」（location 指向
   方法体内的 `return-void`，片段给签名行），并登记为改进项 N-1；另 N-2 指出 `channel_a/hits.jsonl` 混入
   源=B2 的记录。两条都不阻断签署，但是可复核性问题，值得进任务台账。
4. **评分不参与判定**：`verdict_digest` 回填后仍是 `4ecb60fc9787ab66`，与未回填前一致；分数只在顶层
   `evaluation_scores`，HTML 里审查区与评分区分开渲染。

## 5. 产物与复跑

本目录（`review/evaluation/self-2026-12-10-r3/`）：

- 6 × `EVAL-*.json`（四状态 + 字段核对 + 证据包 + 缺口 + 判定指纹）
- 6 × `EVAL-*.trace.jsonl`（逐次工具轨迹）
- 6 × `EVAL-*.html`（判定区与建议分区分离）
- 6 × `EVAL-*.scores.template.json`（空模板）
- 1 份回填评分的 EVAL（bad03 `EVAL-20261210-142440Z-self-521506-071f`，`scoring_status=scored`，89/100；更正后 91/100）+ `scores.json`
- `recompute_84.json`（本次干净树复算，带 HEAD 与 dirty 标记）

```bash
# 六个正本逐个重评（确定性，不调 API）
for r in RUN-20261126-205219-3356097a RUN-20261126-205330-232666b8 RUN-20261126-205405-21cf5a06 \
         RUN-20261126-205537-e1152264 RUN-20261126-205607-4cbacbdd RUN-20261126-205617-710b457d; do
  python cli.py evaluate --run $r --out-dir review/evaluation/self-2026-12-10-r3
done

# 复算 84 判点（不重跑报告，不覆盖 review/truth_result.json）
python scripts/truth_check.py --no-run --out review/evaluation/self-2026-12-10-r3/recompute_84.json

# 回填评分
python cli.py evaluate --apply-scores review/evaluation/self-2026-12-10-r3/EVAL-20261210-142440Z-self-521506-071f.json \
                       --scores-file review/evaluation/self-2026-12-10-r3/scores.json
```

> 评价输出是测试产物，不进签署台账。89 分是 harness 依证据满足度给的分项参照，最终成绩只在教师层。

---

## 7. 更正（2026-12-11）：S3.校准 4→5、S1.功能 13→14，总分 89→91

> 本节是事后更正，不改写上面 §1—§6 的原始记录（当次结论按当次证据保留）。

复核 `docs/specification.md` §9 后确认：六个判例已逐条对照课程口径，K-3、K-6 标为「不同」，
并写明「只表示通过本组重定义的同名判例，不表示通过课程判例」「课程原判例未在本仓库实现，
若按原判例校准需另建判例集并重跑」。这正是 §3 里「未逐条标注差异」扣分项要求的内容，
该扣分依据不成立——属于沿用时未重新核验，不是本项目新增了材料。

- 子项：S3.校准与错误分析 4/5 → **5/5**；
- 合计：**89 → 90**（S3.校准）；S1.功能再更正后为 **91**，见本节末。
- 机械层不受影响：`verdict_digest` 仍为 `4ecb60fc9787ab66`（分数不进判定）；
- 回填后 HTML 与 JSON 已重渲染，`scoring_status=scored`。

同时把「三条降级支」补齐：`review/degradation_runs/degradation-run-2026-12-11.json`
（无 key / 无 java / 解码失败）。S1.功能与安全验证仍为 13/14，但**扣分理由换了**：
不再是「降级支没触发」，而是演练暴露的报告字段缺陷 F-1（`coverage.decode_failed` 在降级运行时被硬置 false，
与 `decode_note` 自相矛盾）。该缺陷不影响 14 条结论与 84 判点，但让覆盖声明在降级场景下不可靠，待负责人修复。
同批还发现 F-2：`tests/test_degradation.py` 里解码失败那 5 个用例是自造 dict 自断言，不经过被测代码，
所以 134 单测全过也拦不住 F-1——`docs/changes.md` S139「从代码可读变为可回归判据」的说法被高估。
两条均已记入 `review/degradation_runs/degradation-run-2026-12-11.json` 与 TASKS T-M5-16。

**同日修复与复测（2026-12-11 14:53）**：F-1 改为 `decode_failed = not decode.ok`、两分支共用
`cli._apply_decode_status`；F-2 的用例改调真实实现并新增 4 例不变式断言（单测 134→138）。
复测：无 java / 解码失败 → `decode_failed=true`，无 key → `false`（解码本身成功）；84 判点仍 84/84，e2e PASS。
据此 S1.功能与安全验证 **13→14**，合计 **91/100**。改动记录见 `docs/changes.md` S190/S190-2，
`RULE_PACK_VERSION` 保持 0.1.8（未改任何判定条件）。
