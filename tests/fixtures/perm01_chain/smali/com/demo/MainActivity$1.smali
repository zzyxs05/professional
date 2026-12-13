.class public Lcom/demo/MainActivity$1;
.super Ljava/lang/Object;
.source "MainActivity.java"

# 匿名 Runnable：run() 里静态调用外部方法（非 invoke-interface，属可解析范围）。

.method public run()V
    .locals 1
    invoke-direct {p0}, Lcom/demo/MainActivity;->startRecordingService()V
    return-void
.end method
