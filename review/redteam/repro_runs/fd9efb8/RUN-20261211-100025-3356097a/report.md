# APK 静态审计报告 RUN-20261211-100025-3356097a

- 样本：`bad01.apk`
- sha256：`3356097a33fb044d848ee1930523924b2d08ba7bbfdf47f43c7dbad10aae1414`
- 规则包版本：`0.1.8`　｜　通道 B 模型：`none`
- 工具链：java=openjdk version "11.0.0.2" 2024-07-02, apktool=apktool_3.0.3.jar

> 证据层级说明：本项目只读、不执行被测 APK，全部证据层级上限为 STATIC。
> 签署：本报告不含签署字段。签署状态以 `docs/signoff.md` 为唯一来源，本文件不复制、不回填签署值。

## 覆盖声明

- 已检查（14 条）：R-MAN-01(manifest)；R-MAN-02(manifest)；R-MAN-03(manifest+res_decoded)；R-MAN-04(manifest)；R-MAN-05(manifest)；R-PERM-01(smali_src)；R-PERM-02(manifest/smali_src)；R-PERM-03(manifest/smali_src)；R-STR-01(dex_strings)；R-STR-02(dex_strings)；R-CODE-01(dex_strings/smali_src)；R-CODE-02(smali_src)；R-NET-01(smali_src)；R-NET-02(smali_src)
- 未覆盖（1 条）：通道 B（显式禁用（--no-channel-b：离线确定性运行，不调模型）——B 通道未运行）
- 解码状态：正常（复用缓存）

## 已确认（6 条）

### 1. R-MAN-01 · 导出组件无权限保护

- 状态：已确认 ｜ 通道：A
- 证据：`EV-20261211-100025-3356097a-001`, `EV-20261211-100025-3356097a-002`, `EV-20261211-100025-3356097a-003`, `EV-20261211-100025-3356097a-004`
- 定位坐标：
    - `AndroidManifest.xml:16-16 [activity com.synth.bad01.MainActivity]`
    - `AndroidManifest.xml:17-17 [service com.synth.bad01.SyncService]`
    - `AndroidManifest.xml:18-24 [receiver com.synth.bad01.BootReceiver]`
    - `AndroidManifest.xml:25-25 [provider com.synth.bad01.LeakyProvider]`
- 说明：导出组件 com.synth.bad01.MainActivity 无权限保护（android:exported="true"）
- 说明：导出组件 com.synth.bad01.SyncService 无权限保护（android:exported="true"）
- 说明：导出组件 com.synth.bad01.BootReceiver 无权限保护（android:exported="true"）
- 说明：导出组件 com.synth.bad01.LeakyProvider 无权限保护（android:exported="true"）

### 2. R-MAN-02 · 危险权限声明

- 状态：已确认 ｜ 通道：A
- 证据：`EV-20261211-100025-3356097a-005`, `EV-20261211-100025-3356097a-006`, `EV-20261211-100025-3356097a-007`, `EV-20261211-100025-3356097a-008`, `EV-20261211-100025-3356097a-009`, `EV-20261211-100025-3356097a-010`, `EV-20261211-100025-3356097a-011`, `EV-20261211-100025-3356097a-012`, `EV-20261211-100025-3356097a-013`, `EV-20261211-100025-3356097a-014`, `EV-20261211-100025-3356097a-015`
- 定位坐标：
    - `AndroidManifest.xml:4 [uses-permission]`
    - `AndroidManifest.xml:5 [uses-permission]`
    - `AndroidManifest.xml:6 [uses-permission]`
    - `AndroidManifest.xml:7 [uses-permission]`
    - `AndroidManifest.xml:8 [uses-permission]`
    - `AndroidManifest.xml:9 [uses-permission]`
    - `AndroidManifest.xml:10 [uses-permission]`
    - `AndroidManifest.xml:11 [uses-permission]`
    - `AndroidManifest.xml:12 [uses-permission]`
    - `AndroidManifest.xml:13 [uses-permission]`
    - `AndroidManifest.xml:14 [uses-permission]`
- 说明：声明敏感权限：android.permission.RECORD_AUDIO（录音）
- 说明：声明敏感权限：android.permission.CAMERA（相机）
- 说明：声明敏感权限：android.permission.ACCESS_FINE_LOCATION（精确定位）
- 说明：声明敏感权限：android.permission.READ_CONTACTS（读取通讯录）
- 说明：声明敏感权限：android.permission.RECEIVE_SMS（接收短信）
- 说明：声明敏感权限：android.permission.READ_PHONE_STATE（读取电话状态）
- 说明：声明敏感权限：android.permission.CALL_PHONE（拨打电话）
- 说明：声明敏感权限：android.permission.SYSTEM_ALERT_WINDOW（悬浮窗）
- 说明：声明敏感权限：android.permission.REQUEST_INSTALL_PACKAGES（请求安装应用）
- 说明：声明敏感权限：android.permission.QUERY_ALL_PACKAGES（查询所有包）
- 说明：声明敏感权限：android.permission.RECEIVE_BOOT_COMPLETED（开机自启动）

### 3. R-MAN-03 · 明文流量许可

- 状态：已确认 ｜ 通道：A
- 证据：`EV-20261211-100025-3356097a-016`, `EV-20261211-100025-3356097a-017`
- 定位坐标：
    - `AndroidManifest.xml [application]`
    - `res/xml/network_security_config.xml:3 [base-config]`
- 说明：显式开启明文流量许可
- 说明：networkSecurityConfig 允许明文流量

### 4. R-MAN-04 · 调试与备份风险

- 状态：已确认 ｜ 通道：A
- 证据：`EV-20261211-100025-3356097a-018`, `EV-20261211-100025-3356097a-019`
- 定位坐标：
    - `AndroidManifest.xml [application]`
    - `AndroidManifest.xml [application]`
- 说明：应用显式开启调试标记
- 说明：允许备份（未设置限制）

### 5. R-MAN-05 · 敏感广播监听

- 状态：已确认 ｜ 通道：A
- 证据：`EV-20261211-100025-3356097a-020`
- 定位坐标：
    - `AndroidManifest.xml:18-24 [receiver com.synth.bad01.BootReceiver]`
- 说明：静态注册监听敏感事件：android.intent.action.BOOT_COMPLETED（开机完成）、android.provider.Telephony.SMS_RECEIVED（短信接收）、android.intent.action.PHONE_STATE（电话状态）

### 6. R-PERM-03 · 声明与使用不一致

- 状态：已确认 ｜ 通道：A
- 证据：`EV-20261211-100025-3356097a-021`
- 定位坐标：
    - `AndroidManifest.xml:4-10 [uses-permission × 7]`
- 说明：敏感权限声明后未发现使用：在当前 APK 自有代码范围内检索无对应调用，且样本未使用反射/JNI/动态加载等可隐藏调用的机制（不排除运行时动态下发的代码调用）
- 缺口：机械层已完成：扫描自有代码 7 个文件；检索 7 项权限对应的 API 使用模式（例：Landroid/media/MediaRecorder;->、Landroid/media/AudioRecord;->）均无命中；隐藏调用通道检测（反射/JNI/动态加载）：无

## 待复核（0 条）

（无）

## 无法判定（8 条）

> 其中：规则已执行、机械未命中 8 条（不构成安全结论）｜规则未执行 0 条（覆盖缺口）

### 1. R-PERM-01 · 定时/后台结构 × 敏感权限

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

### 2. R-PERM-02 · 非交互组件使用敏感 API

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

### 3. R-STR-01 · 硬编码凭据

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

### 4. R-STR-02 · 内网/明文端点

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

### 5. R-CODE-01 · 动态代码加载

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

### 6. R-CODE-02 · WebView 危险组合

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

### 7. R-NET-01 · 证书校验绕过结构

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

### 8. R-NET-02 · WebView SSL 错误忽略

- 状态：无法判定 ｜ 通道：A
- 定位坐标：
- 说明：机械规则已执行、未命中。仅代表本规则集范围内未发现问题，不构成「安全」结论。

---
*本报告由 apkaudit 生成（规则包 0.1.8）。复核方式：按定位坐标直达原文，比对 raw_snippet 与证据 JSONL；签署状态见 `docs/signoff.md`，未经签署的结论不生效。*
