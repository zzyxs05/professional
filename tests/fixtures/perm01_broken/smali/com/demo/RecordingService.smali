.class public Lcom/demo/RecordingService;
.super Landroid/app/Service;

# 敏感目标组件：录制音频。

.method public start()V
    .locals 2
    new-instance v0, Landroid/media/MediaRecorder;
    invoke-direct {v0}, Landroid/media/MediaRecorder;-><init>()V
    invoke-virtual {v0}, Landroid/media/MediaRecorder;->start()V
    return-void
.end method
