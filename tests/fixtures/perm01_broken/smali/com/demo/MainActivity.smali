.class public Lcom/demo/MainActivity;
.super Landroid/app/Activity;

# 夹具用途：R-PERM-01 跨方法 Runnable 链（CHG-006 / V-1）的正向路径。
# 结构：postDelayed 的实参是一个匿名 Runnable → run() → startRecordingService()
#       → const-class 指向含 MediaRecorder 的 RecordingService。
# 这段 smali 由人工按 v2_crossmethod 样本的结构裁剪而成，不含真实应用代码。

.method public onCreate()V
    .locals 3
    new-instance v0, Lcom/demo/MainActivity$1;
    invoke-direct {v0, p0}, Lcom/demo/MainActivity$1;-><init>(Lcom/demo/MainActivity;)V
    const-wide/16 v1, 0x3e8
    invoke-virtual {v0, v1, v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    return-void
.end method

.method public logOnly()V
    .locals 2
    const-string v0, "tick"
    const-string v1, "noop"
    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I
    return-void
.end method
