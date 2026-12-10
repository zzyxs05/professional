# requirement-change-archive · 对抗组需求变更前后留档

> 性质：review ｜ 版本：v1.0 ｜ 状态：生效
> 职责：说明对抗组需求变更的"变更前 / 变更后第一版"快照在哪、怎么对比；不记录变更内容本身。
> 关联：变更请求 `review/redteam/e2_change_relay.md`；影响分析 `docs/impact-map.md` CHG-004—006；验收 `review/redteam/e2_acceptance_samples.md`、`reply_v2_deviation.md`。
> 签署：状态统一见 `docs/signoff.md`，本文不设独立签署栏。

## 1. 变更点（按 git 修改历史定位）

口径：**"根据需求修改对应功能后的第一版"之前的那一次 = 变更前；那一版本身 = 变更后第一版。**

对抗组的 change 是**口述转达后由本组实施**的（不是对抗组 git 提交），所以按"功能实际改动"定位，
不按对方提交的时间点定位。git 历史里对抗组 E2 的 CHG-004（R-PERM-01 跨方法链功能门）
有两次相关改动，必须分清：

| commit | 内容 | 是不是"根据需求改功能" |
|---|---|---|
| `6a6538a`（0.1.7） | 修 E3 Finding F-01/02/03/05、CHG-005 权限标签补全、CHG-004 **范围修正与边界声明** | 否——`impact-map.md` CHG-004 原文："V-1 升为已确认的功能门当时**未做**"；这一版只补了 `missing_evidence` 声明 |
| `3c7a371`（0.1.8） | `r_perm_01.py` **+107 行**：跨方法 Runnable 链解析（调度点 → `Runnable.run()` → 目标方法 → `const-class` 组件 → 敏感 API），V-1 待复核 → 已确认 | **是**——这是根据对抗组 change 要求真正改功能的**第一版** |

因此前后快照取 `3c7a371` 及其直接父提交（两者相邻，无中间提交干扰）：

| 时点 | commit | 分支 | 规则包 | 说明 |
|---|---|---|---|---|
| 变更前（功能未改） | `9c99e97`（2026-11-26） | `e2-change-before` | 0.1.7 | 签署台账对抗组栏填写；跨方法链功能尚未实现 |
| 变更后（改功能第一版） | `3c7a371`（2026-11-27） | `e2-change-after` | 0.1.8 | CHG-006 跨方法链升档实施；`r_perm_01.py` +107 行、`fusion.py` 结构事实第三态；V-1 升"已确认" |

两个分支都已推到 `origin`，对抗组/教师可直接 checkout 对比，不必从 main 翻历史。

## 2. 变更前后差了什么

`git diff e2-change-before e2-change-after` 的核心功能变化：

- **R-PERM-01**（`core/rules/perm/r_perm_01.py`，+107 行）：跨方法 Runnable 链解析——调度点 →
  匿名 `Runnable.run()` → 静态 invoke 目标方法（剥 `-$$Nest$m` bridge）→ `const-class` 组件 → 敏感 API；
  限 2 跳，遇 `invoke-interface`/反射即停；
- **融合层**（`core/fusion.py`，+34 行）：`pin_evidence` 第三态 `structural`——结构已核对、意图未证实，
  不升档、不冒充规则结论；
- **规则包**：0.1.7 → 0.1.8（`registry.py`）；
- **配套**：6 个 0.1.8 新正本、CHG-006 提案与轮换周期 2、对抗组验收留痕。

质量门：94 单测（当时；现为 134）、84 判点一致 84、双模式校准各 6/6。

## 3. 对比命令（给复核者）

```bash
git checkout e2-change-before     # 变更前：功能未改（0.1.7）
git checkout e2-change-after      # 变更后：改功能第一版（0.1.8 跨方法链）
git diff e2-change-before e2-change-after --stat
git diff e2-change-before e2-change-after -- core/rules/perm/r_perm_01.py core/fusion.py core/registry.py
```

## 4. 说明

- 两个分支是**只读快照**，不在其上继续开发；后续改动都在 main；
- 本留档只钉"对抗组 change → 第一版功能修改"这一个变更点；
  更早的 0.1.7（E3 缺陷修复）与之后的对抗组验收（V-2bis）都不在这个变更点内；
- 不改写历史、不补造变更前的实现——变更前本来就没有跨方法链，这是事实；
- 本说明只回答"看哪、怎么比"：变更请求看 `e2_change_relay.md`，影响与回归看 `impact-map.md`，
  验收结论看 `e2_acceptance_samples.md` 与 `reply_v2_deviation.md`。
