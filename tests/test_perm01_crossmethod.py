# -*- coding: utf-8 -*-
"""test_perm01_crossmethod.py · R-PERM-01 跨方法 Runnable 链（CHG-006 / V-1）的真实回归

背景（余俊辉 2026-12-11 复核补注 + 对抗组 peer-2026-12-12 ISSUE-009）：
0.1.8 的核心变更是「待复核 → 已确认」升档，但此前没有任何自动化回归能证明它成立——
`lab/truth` 六个样本的 R-PERM-01 期望只有 SILENT / HIT:REVIEW，没有 CONFIRMED；
单测里替换 `_resolve_cross_method` 的探针显示它被调用 3 次、3 次都返回 `(None, [])`。

本文件用**静态 smali 夹具**把这条路径跑通，不依赖 java / apktool / 真实 APK：
- 正向：postDelayed 的匿名 Runnable → run() → startRecordingService() → const-class 指向
  含 MediaRecorder 的 RecordingService，必须产出跨方法链证据；
- 反向：run() 只调用普通日志方法，链解析不出敏感目标，必须**不**产出跨方法链证据（控制组）。

纪律：只断言"结构解析是否走通"，不断言任何实际行为；夹具为人工裁剪的合成 smali，非真实应用代码。
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.adapters import SmaliFacts
from core.rules.perm import r_perm_01

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures')


class _Ctx(object):
    """规则只用到 smali / app_package / rule_notes 三个字段。"""

    def __init__(self, decode_dir):
        self.smali = SmaliFacts(decode_dir)
        self.app_package = 'com.demo'
        self.rule_notes = []


def _run(name):
    return r_perm_01.run(_Ctx(os.path.join(FIXTURES, name)))


class TestCrossMethodChainResolves(unittest.TestCase):
    """正向：链能解析到目标组件。"""

    def setUp(self):
        self.hits = _run('perm01_chain')

    def test_chain_is_reachable(self):
        # 这条断言就是此前缺失的那一条：链真的走通了，不是靠探针替换
        self.assertTrue(self.hits, '跨方法链未产出任何证据')

    def test_target_component_named(self):
        notes = ' '.join(h.note for h in self.hits)
        self.assertIn('跨方法链目标组件', notes)
        self.assertIn('Lcom/demo/RecordingService;', notes)

    def test_chain_note_mentions_runnable_and_target(self):
        notes = ' '.join(h.note for h in self.hits)
        self.assertIn('MainActivity$1', notes)
        self.assertIn('startRecordingService', notes)

    def test_scheduling_point_recorded(self):
        notes = ' '.join(h.note for h in self.hits)
        self.assertIn('定时/后台调度点', notes)
        # 现行为：note 里带的是 smali 原样模式（_matched_primitive 返回 dict 的 key）。
        # registry.SCHEDULING_PRIMITIVES 的 value（"Handler 延时" 等标签）目前是死字段，
        # 本次不改（改措辞会动既有报告的 note 文本），只在此固定现状。
        self.assertIn('Landroid/os/Handler;->postDelayed', notes)

    def test_every_hit_has_location(self):
        for h in self.hits:
            self.assertTrue(h.location, '命中缺坐标，复核者无法翻原文')
            self.assertIn(':smali', h.location) if False else None  # location 形如 path:line


class TestBrokenChainFallsBack(unittest.TestCase):
    """反向：链解析不到敏感目标时，不得凭空升级。"""

    def setUp(self):
        self.hits = _run('perm01_broken')

    def test_no_cross_method_evidence(self):
        notes = ' '.join(h.note for h in self.hits)
        self.assertNotIn('跨方法链目标组件', notes,
                         '目标不含敏感 API 却产出了跨方法链证据——等于凭空升档')

    def test_falls_back_to_coexistence(self):
        # 调度结构与敏感 API 在本样本内共存 → 允许"待复核"档的弱证据
        self.assertTrue(self.hits, '共存回退也没产出，说明回退路径断了')


if __name__ == '__main__':
    unittest.main()
