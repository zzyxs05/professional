# 对抗变更（CHG）实现验收报告

> 视角：毛舒逸组（对抗组）｜**核对快照：`1e06e0c`（2026-12-16 12:02）**｜规则包 **0.1.8**
> 核对时间：2026-12-23｜环境：Python 3.13.14 / OpenJDK 11.0.0.2 / apktool 3.0.3 / Windows 10 19045
> 对象：对抗组提出的 E2 变更（CHG-004）与 E3 四条确认 Finding（F-01/02/03/05）在对方仓库的实现情况

---

## 一、初始计划（对抗组提了什么）

| # | 来源 | 内容 | 我方要求 |
|---|---|---|---|
| 1 | E3 F-01（A-13） | R-NET-01 假校验 TrustManager 漏报（方法体仅 Log.d） | 判据从"无 invoke"扩为"除 `Landroid/util/Log;->*` 外无其他 invoke 且无 throw" |
| 2 | E3 F-02（A-02） | `<uses-permission-sdk-23>` 敏感权限漏报 | 两种标签都收，混用去重不重复计数 |
| 3 | E3 F-03（A-04） | `enabled="false"` 静态 Receiver 误报 | 仅 `android:enabled="false"` 排除/降档并注明；缺省/true 照报 |
| 4 | E3 F-05（A-05） | Runnable 跨方法链漏报 + `missing_evidence` 空 | 链解析升档；或至少声明"未解析链" |
| 5 | E2 候选 CHG-004 | 原提案"跨方法可达性"——我方实测**范围修正**：const-class 跨类已支持（证伪），真正要修的是**不可直接解析的调度目标（Runnable/回调/动态类名）** | 认 CHG-004 + 范围修正；验收三样本 V-1/V-2bis/V-2旧 |
| 6 | 我方提案（change_proposals.md，已 gitignore） | CHG-005/006/007 三个小 Change（权限标签 / enabled=false / 假校验） | 建议分三批，各带硬门 |

**验收硬门（我方定的）**：V-1 `v2_crossmethod.apk` 待复核→已确认；V-2bis `v2bis_isolated.apk` 保持待复核（防串链）；既有 6 样本 84/84 逐点不变；F-01/02/03/05 回归 4/4 PASS。

---

## 二、实现步骤与说明（对方怎么做的）

### 2.1 0.1.7（`6a6538a`，2026-11-26）—— 四条确认 Finding 一次修完

| 项 | 改动落点（实测 `git show --stat`） | 做法 |
|---|---|---|
| F-01 | `core/rules/common.py`（+38）、`core/rules/net/r_net_01.py` | 空实现判据放宽：方法体只含 `Landroid/util/Log;` 调用亦视同空实现；被测 4 条 R-NET-01 子结构全部重新命中 |
| F-02 | `core/axml.py`（+13）、`core/rules/man/r_man_02.py`（+12） | `uses-permission` 与 `uses-permission-sdk-23` 都收；`PermissionDecl` 加 `tag` 写真实标签；R-MAN-02 按权限名去重（混用只出一条） |
| F-03 | `core/rules/man/r_man_05.py`（+24） | 读 `android:enabled`；`false` 时降档并注明；`tools:enabled`/缺省/`true` 不排除（照我方提案写死） |
| F-05（声明侧） | `core/rules/perm/r_perm_01.py`（+15） | 试跨方法解析后仍解析不了 → `missing_evidence` 写入"存在跨方法链，未解析"；升档功能门当时未做（如实标"部分实施"） |

另：`impact-map.md` 增 CHG-005 条目（权限标签）与 CHG-004 状态；`changes.md` 记 S 条目。

### 2.2 0.1.8（`3c7a371`，2026-11-27）—— CHG-006（Runnable 跨方法链升档）

- **`core/rules/perm/r_perm_01.py` +107 行**（核心）：
  - `_method_index`：建全 app 方法名索引 + 类描述符索引；
  - `_resolve_cross_method`：调度点往上 8 行找 `new-instance` 含 `$` 的匿名 Runnable 类 → `run()` → 取**首个**匹配 `invoke-static/direct/virtual` 的目标方法（剥 `-$$Nest$m` bridge 前缀）→ 目标方法体内 `const-class` → 目标类含敏感 API；
  - 约束：最多 2 跳、遇 `invoke-interface` 立即停、找不到静态目标就退回待复核；
  - 命中后产 3 条证据：调度点、跨方法链目标组件、链路径（`MainActivity$1 → startRecordingService → RecordingService`）。
- **`core/fusion.py` +34 行**：`pin_evidence` 增第三态 `structural`——"结构已核对、意图未证实"，不升档、不冒充规则结论。
- **`core/registry.py`**：`RULE_PACK_VERSION` 0.1.7 → 0.1.8。
- **V-2 偏差**：旧 V-2 样本含真实链被升档；对方未推行"孤立敏感类就降档"的坏规则，如实交对抗组确认——我方回执确认样本缺陷、重做 V-2bis 补齐硬门。
- **留档**：`e2-change-before`（`9c99e97`，0.1.7）/`e2-change-after`（`3c7a371`，0.1.8）两个分支 + `docs/requirement-change-archive.md` 说明。

### 2.3 0.1.8 之后的补强（12-11 → 12-13）

| commit | 内容 | 归属 |
|---|---|---|
| `70334d9` | `tests/test_perm01_crossmethod.py` 7 例 + 正反夹具（`tests/fixtures/perm01_chain/`、`perm01_broken/`），**闭合 ISSUE-009** | 补自动化回归（此前单测从未走通跨方法链） |
| `28e195d` | `decode_failed` 与 `decode_note` 同源（S190） | 降级分支 |
| `7ec1cf2` | ISSUE-005/007：peer 首屏提示、成绩单记命令/时间/退出码 | 评价可复核性 |
| `818ba06` | 单测数表述统一 145（S193） | 文档 |

---

## 三、本次实测（对抗组独立执行，`1e06e0c`）

| 项 | 期望 | 实际 | 判定 |
|---|---|---|---|
| `python -m unittest discover -s tests` | 145 OK | **Ran 145 tests OK**（2.404s） | ✅ |
| `python scripts/truth_check.py --no-run` | 84/84 硬错 0 噪声 0 | **84 点 · 一致 84 · 硬错 0 · 噪声 0** | ✅ |
| `fix_verify.py --phase regression` | 4/4 PASS | **4/4 PASS**（F-01/02/03/05） | ✅ |
| V-1 `v2_crossmethod.apk` | 待复核→已确认 | **7/0/7，R-PERM-01 已确认**（`RUN-20261223-141213-3464015c`） | ✅ |
| V-2bis `v2bis_isolated.apk` | 仍待复核 | **5/1/8，R-PERM-01 待复核**（`RUN-20261223-141248-867c78d2`） | ✅ |
| V-2 旧 `v4_isolated.apk` | 已确认（正确） | 已确认（同 11-27 结论） | ✅ |
| 6 既有样本 | 84/84 不变 | 84/84 不变 | ✅ |

---

## 四、问题反馈（不掩盖）

| # | 问题 | 严重度 | 说明 |
|---|---|---|---|
| P-1 | **`_resolve_cross_method` 目标解析脆弱**：`_INVOKE_METHOD_RE` 的 `[^,]*` 使含逗号的**多参数** invoke 行匹配不上（如 `invoke-static {v0, v1}, Log;->i` 被跳过），只有**单参数** invoke 才能命中；`run()` 里若先出现一个单参数调用（如 `invoke-static {v0}, LString;->valueOf`）就会被当成目标名 → 找不到 → 直接返回失败 | 中 | 本次能跑通是"靠参数个数碰巧"（Log.i 是 2 参数不匹配、startRecordingService 是 1 参数匹配）。建议改按行解析参数表长度或取所有 invoke 逐个试 |
| P-2 | `_method_index` 按**方法名全局合并**（不分类），`by_name.get(target)` 可能命中同名异类方法，存在误链风险 | 中 | 夹具/样本未覆盖同名方法；建议索引键用 `(类, 方法名)` |
| P-3 | **CHG-006 边界外改了 `fusion.py` +34 行**（`structural` 第三态），`impact-map.md` CHG-006 的"改动边界"只写 `r_perm_01.py` | 低-中 | 改动本身有 `requirement-change-archive.md` 与 ADR-0004 记录，但 CHG 边界表未列 → 边界申报不完整 |
| P-4 | 自动化回归晚 2 周：11-27 实施，12-13 才补 7 例（ISSUE-009 先由我方 peer 评价与余俊辉补注指出） | 中 | 已闭合（S191） |
| P-5 | 编号错位：我方提案 CHG-005/006/007 在对方 `impact-map.md` 里没有 006/007 条目（F-01/F-03 归入 0.1.7 的 S 条目；CHG-006 被用于 Runnable 链） | 低 | 我方提案文档在 `.gitignore` 未入库、对方没看到；功能本身已修，只是台账映射不清 |
| P-6 | I-10（201 条「无法判定」同话术）登记但未改 | 低 | 对方理由：改 notes 需动 24 份正本、要升版本——合理，属已知遗留 |

---

## 五、结果评分（对抗组对"变更实现"的专项评价）

**综合 88 / 100**（变更专项；仅评对抗组提出的变更与修复，不评整体项目）

| 维度 | 权重 | 得分 | 依据 |
|---|---|---|---|
| 需求覆盖 | 30 | **30** | F-01/02/03/05 四条确认项全部修复、回归 4/4 PASS；CHG-004 接受我方范围修正并收窄为"不可解析调度目标"；F-04（不成立）未误修 |
| 实现质量与保守性 | 25 | **21** | 2 跳上限、遇 `invoke-interface` 停、不猜链、`structural` 第三态不冒充结论——保守克制；扣 4：P-1 脆弱的目标解析、P-2 按方法名全局索引 |
| 回归与可复核性 | 25 | **21** | 145 单测（含 7 例跨方法链真回归）、84/84、双模式校准、before/after 分支留档、成绩单记命令/时间/退出码；扣 4：P-4 自动化回归晚 2 周、P-3 边界外改动未入 CHG 边界 |
| 文档与披露 | 20 | **16** | `impact-map`/`changes`/`requirement-change-archive` 详实、V-2 偏差如实上报不迎合；扣 4：P-5 编号/台账映射不清、P-3 披露分散 |

**结论**：变更全部落地且经我方独立复验通过；未发现为迎合预期而扭曲判定逻辑的行为（V-2 偏差处理是加分项）；剩余问题集中在**链解析实现的健壮性**（P-1/P-2，若后续样本出现单参数前置调用会漏）与**申报边界/编号一致性**，不推翻本次变更的成立性。
