# requirement-change-archive · 对抗组需求变更前后留档

> 性质：review ｜ 版本：v1.0 ｜ 状态：生效
> 职责：说明对抗组需求变更的"变更前 / 变更后第一版"快照在哪、怎么对比；不记录变更内容本身。
> 关联：变更请求 `review/redteam/e2_change_relay.md`；影响分析 `docs/impact-map.md` CHG-004—006；验收 `review/redteam/e2_acceptance_samples.md`、`reply_v2_deviation.md`。
> 签署：状态统一见 `docs/signoff.md`，本文不设独立签署栏。

## 1. 变更点（按 git 修改历史定位）

口径：**"根据需求修改对应功能后的第一版"之前的那一次 = 变更前；那一版本身 = 变更后第一版。**

从 git 历史看，对抗组 2026-11-25 交付需求与验收样本（`1cb0d42`），
本组收到后**第一版功能修改**是紧接其后的 `6a6538a`（规则包 0.1.7：修 E3 四条确认缺陷
F-01/02/03/05、实施 CHG-005、落 CHG-004 范围修正）。这两个提交直接相邻（父提交关系），
是干净的变更分界线。

| 时点 | commit | 分支 | 规则包 | 说明 |
|---|---|---|---|---|
| 变更前（收到需求、尚未改功能） | `1cb0d42`（2026-11-25） | `e2-change-before` | 0.1.6 | 对抗组交付 F-01/02/03/05 脚本、F-04 复测、E2 验收样本；本组功能尚未改动 |
| 变更后（改功能第一版） | `6a6538a`（2026-11-26） | `e2-change-after` | 0.1.7 | 根据对抗组需求改功能的第一版：`r_perm_01.py`、`axml.py`、`channel_b.py`、`fusion.py`、规则表等；93 单测、84/84、校准 6/6 |

两个分支都已推到 `origin`，对抗组/教师可直接 checkout 对比，不必从 main 翻历史。

## 2. 变更前后差了什么

`git diff e2-change-before e2-change-after` 的核心功能变化：

- **R-PERM-01**（`core/rules/perm/r_perm_01.py`）：调度目标能力边界声明（F-05）；
- **R-MAN-02**（`core/rules/man/r_man_02.py`）：`uses-permission-sdk-23` 权限标签补全（CHG-005 / F-02）；
- **R-MAN-05**（`core/rules/man/r_man_05.py`）：敏感广播判定修正；
- **通道 B / 融合层**（`channel_b.py`、`fusion.py`、`rules/common.py`）：B1 降级方向与误报判定对齐（F-01/03）；
- **规则包**：0.1.6 → 0.1.7（`registry.py`）；
- **质量门**：93 单测、84 判点一致 84、K-1~K-6 6/6。

即：对抗组提的"某项功能要改"，在第一版里落到具体规则实现与版本 bump 上，
前后两个 commit 直接相邻，没有中间提交干扰对比。

## 3. 对比命令（给复核者）

```bash
git checkout e2-change-before     # 变更前：收到需求、功能未改
git checkout e2-change-after      # 变更后：改功能的第一版（0.1.7）
git diff e2-change-before e2-change-after --stat
git diff e2-change-before e2-change-after -- core/rules/ core/registry.py
```

## 4. 说明

- 两个分支是**只读快照**，不在其上继续开发；后续改动都在 main；
- 本留档只钉"收到对抗组需求 → 第一版功能修改"这一个变更点的前后，
  后续 CHG-006（0.1.8 跨方法链）与对抗组验收（V-2bis）都在 main 上，另有记录；
- 不改写历史、不补造变更前的实现——变更前本来就没有这些修改，这是事实；
- 本说明只回答"看哪、怎么比"：变更请求看 `e2_change_relay.md`，影响与回归看 `impact-map.md`，
  验收结论看 `e2_acceptance_samples.md` 与 `reply_v2_deviation.md`。
