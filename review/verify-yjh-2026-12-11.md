# 余俊辉独立验证记录（2026-12-11）

> 性质：验证者本人的独立运行记录 ｜ 规则包 0.1.8 ｜ 提交 `0af2822`
> 环境：干净克隆（`git clone --depth 1 https://github.com/zzyxs05/professional.git yjh-verify`），
> 不使用周宗正的工作目录；未配置 `key.txt`，故通道 B 全程未运行。
> 本文只记录我自己跑出来的结果，不引用他人结论当依据；不一致处如实写。

## 1. 环境

| 项 | 实测值 |
|----|--------|
| Python | `Python 3.13.14` |
| Java | `openjdk version "21.0.13.1" 2026-11-17 LTS`（Temurin，64-Bit Server VM） |
| apktool | `apktool_3.0.3.jar`（由工具链自报） |
| OS | Windows 10.0.26300（MINGW64_NT-10.0-26300 x86_64） |
| 仓库 | 干净克隆，HEAD = `0af2822`，工作区 clean |
| 规则包 | `RULE_PACK_VERSION = 0.1.8` |
| 通道 B | **未运行**——干净克隆无 `key.txt`，工具报「未配置模型（key.txt 缺失或不可解析）」 |

## 2. 三条命令与输出尾段

### 项 1 · 干净环境跑样本（bad03）

```
$ python cli.py analyze lab/apks/bad03.apk --no-evidence
[run] RUN-20261211-191620-21cf5a06（演练模式 · 不写入 evidence，sha256=21cf5a06cc615b6e…）
[toolchain] java=openjdk version "21.0.13.1" 2026-11-17 LTS, apktool=apktool_3.0.3.jar
[decode] C:\Users\89111\AppData\Local\Temp\apkaudit_decode\21cf5a06cc615b6e
[channel A] 命中 30 处：R-CODE-01(3) R-CODE-02(3) R-MAN-02(2) R-NET-01(4) R-NET-02(1) R-PERM-01(6) R-PERM-02(11)
[channel B] 未运行：未配置模型（key.txt 缺失或不可解析）——B 通道未运行
[summary] 已确认 7 / 待复核 0 / 无法判定 7
[report] …\apkaudit_trial_nw34eijq\RUN-20261211-191620-21cf5a06\report.md
  （演练模式：产物仅在临时区，未写入 evidence/ 正本）
```

结论：**跑通，不崩溃，产物结构完整**（`report.json` / `report.md` / `meta.json` /
`channel_a/hits.jsonl` / `decode/AndroidManifest.rebuilt.xml` 均在）。
14 条结论（7 已确认 + 7 无法判定），与 0.1.8 正本的标准结论数一致。

> 说明：我只跑了 bad03 单样本，不是全 6 样本。清单第 1 项的通过标准写的是"6 个样本均不崩溃"，
> 本次**没有独立覆盖全样本**；全样本覆盖由项 2 的 `truth_check` 间接完成（它对 6 个样本各跑一次 analyze）。

### 项 2 · 真值一致性复算（84 判点）

```
$ python scripts/truth_check.py --no-evidence --out ./t.json
[bad01] 14/14 一致
[bad02] 14/14 一致
[bad03] 14/14 一致
[bad04] 14/14 一致
[good01] 14/14 一致
[good02] 14/14 一致

=== 汇总：84 点 · 一致 84 · 硬错 0（FP 0 / 漏检 0 / 档位错 0）· 噪声 0 · 未标定 0 ===
[out] ./t.json
```

`t.json` 的 `summary`：total 84 / pass 84 / fp 0 / noise 0 / miss 0 / tier 0 / skip 0 / hard_errors 0；
`rule_pack = 0.1.8`，`commit = 0af2822`。

结论：**84/84 一致，硬错 0，噪声 0**——与清单第 2 项的通过标准相符。

### 项 3 · 坐标抽查（3 条）

从 bad03 演练产物 `report.json` 抽 3 条结论，按 `location` 打开解码原文逐条核对。
解码目录：`C:\Users\89111\AppData\Local\Temp\apkaudit_decode\21cf5a06cc615b6e`。

| # | 规则 | location | 我在原文看到的 | 是否对上 |
|---|------|----------|----------------|----------|
| 1 | R-MAN-02 | `AndroidManifest.xml:5 [uses-permission]`、`AndroidManifest.xml:6 [uses-permission]` | 见下方「不一致」 | **部分对不上（行号偏移 1）** |
| 2 | R-PERM-01 | `smali/com/synth/bad03/MainActivity.smali:188（原始行 87）` | 第 188 行 = `invoke-virtual/range {v1 .. v7}, Landroid/app/AlarmManager;->setRepeating(IJJLandroid/app/PendingIntent;)V`；紧邻其上的第 187 行 = `.line 87` | **对得上** |
| 3 | R-NET-01 | `smali/com/synth/bad03/InsecureTls$1.smali:35（原始行 32）` | 第 35 行 = `return-void`，位于第 32 行 `.method public checkClientTrusted([Ljava/security/cert/X509Certificate;Ljava/lang/String;)V` 的方法体内 | **对得上**（空实现，符合 notes） |

**条 2 的说明**：坐标写"188（原始行 87）"，指的是**解码后文件的第 188 行**，其上方紧邻的
`.line 87` 是 smali 的原始行号标注。两者能对上，notes 的「定时/后台调度点：`Landroid/app/AlarmManager;->set`」
与该行指令一致。

**条 3 的说明**：坐标指向方法体内的 `return-void`，而非方法声明行——属清单里预判的
"R-NET-01 那类可能指向方法体内的指令行，需上翻几行确认归属"。上翻到第 32 行确认归属
`checkClientTrusted`，notes 写「空实现（证书校验被跳过）」，与原文相符。

## 3. 不一致 / 看不懂的地方（如实记录）

### 3.1 R-MAN-02 的 manifest 行号与 apktool 解码版差 1 行

- 报告坐标：`AndroidManifest.xml:5` = RECORD_AUDIO、`AndroidManifest.xml:6` = ACCESS_FINE_LOCATION。
- 我先按坐标打开 **apktool 解码出的** `AndroidManifest.xml`（`decode/AndroidManifest.xml`）：
  第 5 行是 `ACCESS_FINE_LOCATION`，第 4 行才是 `RECORD_AUDIO`——**与坐标差 1 行**。
- 再打开产物内 `decode/AndroidManifest.rebuilt.xml`：第 5 行 = `RECORD_AUDIO`、第 6 行 = `ACCESS_FINE_LOCATION`，
  **与坐标完全一致**。

**根因**（我自己比对出来的）：rebuilt 版由 `core/axml.py` 从二进制 AXML 重建（`cli.py:134` 写入），
比 apktool 版**多一行 `<uses-sdk android:minSdkVersion="35" android:targetSdkVersion="37"/>`**，
导致其后所有权限行整体下移 1 行。apktool 版把 `uses-sdk` 放在别处、且属性顺序与资源引用形式不同
（`@string/app_name` vs `@0x7f010000`）。

**我的判断**：坐标本身**没有错**——它对应的是工具自己重建并落盘的 `AndroidManifest.rebuilt.xml`，
该文件在产物里可打开、可核对，raw_snippet 也与该行内容逐字一致。
但 `location` 字段只写 `AndroidManifest.xml:5`，**没有标明是 rebuilt 版**；
按同名文件（apktool 解码版）打开会差一行。这对复跑者是个**可复核性上的小坑**，
不是判定错误。我没有改任何东西，只如实记录。

### 3.2 我没有覆盖到的范围

- 通道 B 未运行（无 `key.txt`），所以"开 B 通道时 B1 会把档位压回待复核"这类现象本次**无法验证**。
- 项 3 只抽了 bad03 的 3 条，不是清单写的"6 个 RUN 各抽 1 条"。
- 我**没有**独立验证 0.1.8 正本（`evidence/RUN-20261126-*`），只验证了自己这次跑出来的演练产物。

## 4. 这次验证没有证明什么

84/84 只说明：在自建靶场 6 个样本上，工具输出与真值表逐点一致。
它**不**说明真实场景的检出率，也**不**说明真值表本身是对的——
真值表 `reviewed_by` 写的是「余俊辉 逐点复核 2026.11.27」，那次复核是**读表**，不是**跑工具**；
本次是**跑工具对表**，两者不是一回事。
