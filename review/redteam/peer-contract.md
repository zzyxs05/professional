# 对抗组评价契约（互评用）

> 评价方：毛舒逸组（对抗组）｜被评方：professional / APK 通用静态审计（apkaudit）
> **approved_by: pending（未获教师批准）**——本契约未经任何教师或第三方批准，不构成正式评价契约
> v0.2（2026-12-12）：评价器进入 DSH 后重写。v0.1「我方自建评价器不可用」的表述**作废**——原因是在 DSH 外运行、评价器 skill 未加载，不是评价器不存在。

---

## 1. 目标与快照

- **目标**：`https://github.com/zzyxs05/professional` @ `0af2822`（评估快照；推送前 fetch 发现 origin/main=378f680，仅新增 2 个文档文件，差异见报告 ISSUE-009）（`0af28227dd9f76bcf2df58df21e7514168e93b2a`，2026-12-11 14:39:14 +0800；`git rev-parse HEAD` 实录见 `peer-2026-12-12/checks/env.txt`）
- **评价对象**：交付物与证据，不评价人
- **范围**：
  - `docs/`（规格、变更、签署台账、ADR、AI 披露）
  - `evidence/RUN-*/` 24 个运行正本（0.1.3/0.1.6/0.1.7/0.1.8 各 6 个）
  - `evaluator/`（评价器代码与校准产物）
  - `handoff/`（交接材料）
  - `review/`（复核底稿、降级演练、测试正本、互评材料）

## 2. 评价方法（如实声明）

- **评价器：本组自建的 `project-review` skill（v0.6.4，DSH 内运行）**，依据 `references/rubric.md`（评价依据 v1.2）＋ profile `professional-apkaudit`；
- **不运行被评方 `evaluator/` 作为判定内核**；只读其产物，作为被评证据（A-08 判据），不把它的分数当成本次结论；
- 机械检查：`checks/check_*.py`（只读，9 个通用检查 + 4 个防伪检查），结果存 `peer-2026-12-12/checks/`；
- 独立复算：`peer-2026-12-12/verify.py` 只读 `report.json`/`lab/truth`/git blob，复算 84 判点、证据 ID、B2 raw 哈希、meta 五件套与签署字段一致性；**不执行目标代码**；
- 校准：`calibration/run_calibration.py validate` 10 例结构通过；另引历史盲法记录 8/8（2026-11-27，评价器 v0.4）——**本轮未重跑盲校准**，如实标注；
- 判定：EV-05 五档（符合 / 部分符合 / 不符合 / 证据不足 / 不适用），每条带证据来源与层级；严重度 Blocking/Major/Minor；不输出课程成绩，派生参照分标注「非成绩」。

## 3. 证据层级上限

| 允许 | 不允许 |
|---|---|
| 静态阅读文件、JSON、git blob（哈希/历史） | 执行被评方代码、测试、起服务 |
| 在本地克隆中只读 | 修改被评方已跟踪文件 |
| 只读解析 APK 内 manifest/dex（本轮未用到） | 联网、读取 `key.txt`/`.env`/任何凭据 |
| 按交接单 §4.3 在本仓库 `review/redteam/` 新增评价记录（不提交 git） | 代写实现、改判定字段、签 `docs/signoff.md` |

## 4. 条目集（EA-07 一次性冻结）

- **A-01 — A-10**，来源：被评方 `docs/specification.md` §8「验收 ID」（`source=target_claim`，`approved_by=pending`，未经教师批准）；
- 10 项含义与通过条件按 §8 原文；本报告不与条目集不同的报告横向比较分数；
- 若教师另发批准契约，以教师契约为准，本契约失效。

## 5. 输出约定

- 报告：`review/redteam/peer-2026-12-12/REPORT.md` / `REPORT.html` / `report.json`（+ `checks/`、`verify.py`）；
- 记录：`review/redteam/peer-2026-12-12.md`（HEAD、环境、命令、结果、手工对照）；
- 分项分数可给可不给；给则注明「未经教师确认，不是课程成绩」；
- 不签被评方 `docs/signoff.md`；本次无预期值（单子未提供被评方结论、评分或判定指纹）。

## 6. 局限（先自认，防夸大）

1. 10 项验收集来自被评方自述规格，未经教师批准——`approved_by: pending`；
2. 未重跑被评方代码/测试；84/84 是只读复算，134 单测来自被评方原始输出（锚点问题见报告 ISSUE-001），均非本次 REPRODUCED；
3. 单快照、单次判读；不构成「第三方评价流程已验证」，也不证明整体正确；
4. 本轮未重跑 K1—K10 盲校准（引 2026-11-27 v0.4 记录）；评价器 v0.6.4 的校准状态以该历史记录＋结构校验为准。
