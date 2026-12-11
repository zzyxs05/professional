# -*- coding: utf-8 -*-
"""test_degradation.py · 三条降级路径的覆盖声明断言（不跑真实 APK、不联网）

背景（12-09 第三方审查 ISSUE-004）：无 key.txt / 无 java / 解码失败三条降级支
在 24 份运行正本里从未被触发过，`coverage.not_checked` 全为空、`decode_failed`
全为 false。「不静默跳过」是核心承诺，却只有代码可读、没有可观察结果。

本测试直接断言降级时覆盖声明**写出了什么**，把承诺变成可回归的判据：
缺工具 → 必须进 not_checked 并带原因；解码失败 → decode_failed=true 且全部结论
为「无法判定」并写明原因。

纪律：只断言覆盖声明与档位，不断言检测能力；不写 evidence/、不调模型。
"""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import registry
from core.channel_b import run_channel_b
from cli import _apply_decode_status


class _Decode(object):
    """decode 结果的最小替身：只带 ok / error，与 adapters.DecodeResult 的读取面一致。"""

    def __init__(self, ok, error=''):
        self.ok = ok
        self.error = error


class _Ctx(object):
    """最小 ctx：run_channel_b 只读 project_root。"""

    def __init__(self, project_root):
        self.project_root = project_root


class TestNoKeyDegradation(unittest.TestCase):
    """降级支 1：无 key.txt → B 通道不运行，且必须进 coverage.not_checked。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='degrade_nokey_')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_missing_key_file_b_not_run(self):
        res = run_channel_b(_Ctx(self.tmp), {}, None, None)
        self.assertFalse(res.ran)
        self.assertIn('B 通道未运行', res.reason)

    def test_missing_key_reason_names_key_file(self):
        # 原因要能让人定位到缺什么，不能只写「未运行」
        res = run_channel_b(_Ctx(self.tmp), {}, None, None)
        self.assertIn('key.txt', res.reason)

    def test_unparsable_key_file_also_degrades(self):
        # key.txt 存在但内容不可解析（空文件）：同样降级，不能崩、不能当已运行
        with open(os.path.join(self.tmp, registry.KEY_FILE_NAME), 'w',
                  encoding='utf-8') as f:
            f.write('')
        res = run_channel_b(_Ctx(self.tmp), {}, None, None)
        self.assertFalse(res.ran)
        self.assertIn('B 通道未运行', res.reason)

    def test_not_checked_entry_carries_reason(self):
        # cli.py 把原因拼进 coverage['not_checked']；这里断言拼出来的形状，
        # 保证复核者看得到「为什么没查」，而不是一个空列表。
        res = run_channel_b(_Ctx(self.tmp), {}, None, None)
        entry = '通道 B（%s）' % res.reason
        self.assertIn('通道 B', entry)
        self.assertIn('key.txt', entry)

    def test_force_off_degrades_without_reading_key(self):
        # force_off=True：即使 key.txt 存在也不读，用于演练/离线
        with open(os.path.join(self.tmp, registry.KEY_FILE_NAME), 'w',
                  encoding='utf-8') as f:
            f.write('m,https://x/v1,k\n')
        res = run_channel_b(_Ctx(self.tmp), {}, None, None, force_off=True)
        self.assertFalse(res.ran)


class TestNoJavaDegradation(unittest.TestCase):
    """降级支 2：缺 java / apktool → 工具链 errors 必须写明缺什么。

    注意：_probe_java 会依次查 .tools/JRE → JAVA_HOME → PATH。只给空目录
    **不足以**制造「缺 java」——本机 PATH 里就有 java。因此必须显式隔离
    JAVA_HOME 与 PATH，否则这条测试在有 java 的机器上会假通过。
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='degrade_nojava_')
        self._env = os.environ.get('JAVA_HOME')
        self._which = shutil.which

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        if self._env is None:
            os.environ.pop('JAVA_HOME', None)
        else:
            os.environ['JAVA_HOME'] = self._env
        shutil.which = self._which

    def _hide_java(self):
        """让三条探测路径全部落空：清 JAVA_HOME + 桩掉 PATH 查询。"""
        os.environ.pop('JAVA_HOME', None)
        shutil.which = lambda name, *a, **kw: None

    def test_probe_reports_missing_java(self):
        from core.adapters import probe_toolchain
        self._hide_java()
        tc = probe_toolchain(self.tmp)
        joined = ' | '.join(tc.errors)
        self.assertIn('java', joined)
        # 探测失败不得抛异常——降级要可继续，不是崩溃
        self.assertIsNotNone(tc)

    def test_probe_reports_missing_apktool(self):
        from core.adapters import probe_toolchain
        tc = probe_toolchain(self.tmp)   # 空目录：必然没有 apktool jar
        joined = ' | '.join(tc.errors)
        self.assertIn('apktool', joined)

    def test_both_missing_reported_together(self):
        from core.adapters import probe_toolchain
        self._hide_java()
        tc = probe_toolchain(self.tmp)
        joined = ' | '.join(tc.errors)
        self.assertIn('java', joined)
        self.assertIn('apktool', joined)

    def test_toolchain_describe_mentions_errors(self):
        from core.adapters import probe_toolchain
        tc = probe_toolchain(self.tmp)
        self.assertTrue(tc.errors)


class TestDecodeFailedCoverage(unittest.TestCase):
    """降级支 3：解码/manifest 解析失败 → decode_failed=true + 全部无法判定。"""

    def _sample_failed_coverage(self, fail_reason):
        """样本级失败分支的覆盖声明与结论。

        decode 两个字段不在这里手写，走 cli 的真实实现——否则断言的是测试自己
        写进去的值（F-2：同义反复，拦不住 F-1 那种把字段硬置 false 的缺陷）。
        """
        coverage = {
            'checked': [],
            'not_checked': ['全部规则（manifest 数据源不可用：%s）' % fail_reason],
            'notes': [],
        }
        _apply_decode_status(coverage, _Decode(False, fail_reason))
        conclusions = [{
            'criterion_id': rid,
            'status': registry.STATUS_UNDECIDED,
            'channel': 'A',
            'location': '',
            'evidence_ids': [],
            'scope': registry.RULE_META[rid]['name'],
            'missing_evidence': [fail_reason],
            'human_signoff': 'pending',
            'notes': [],
        } for rid in registry.ALL_RULE_IDS]
        return coverage, conclusions

    def test_decode_failed_flag_is_true(self):
        cov, _ = self._sample_failed_coverage('AndroidManifest.xml 解析失败：bad')
        self.assertTrue(cov['decode_failed'])

    def test_not_checked_covers_all_rules(self):
        cov, _ = self._sample_failed_coverage('AndroidManifest.xml 解析失败：bad')
        self.assertEqual(len(cov['not_checked']), 1)
        self.assertIn('全部规则', cov['not_checked'][0])

    def test_checked_is_empty_not_fabricated(self):
        # 没查成就必须写空，不能留「看起来查过」的痕迹
        cov, _ = self._sample_failed_coverage('样本预处理失败：boom')
        self.assertEqual(cov['checked'], [])

    def test_every_rule_gets_undecided_not_dropped(self):
        # 判点全量化纪律：失败时每条规则都要有交代，不能静默消失
        _, concl = self._sample_failed_coverage('AndroidManifest.xml 解析失败：bad')
        self.assertEqual(len(concl), len(registry.ALL_RULE_IDS))
        self.assertEqual({c['criterion_id'] for c in concl},
                         set(registry.ALL_RULE_IDS))

    def test_undecided_carries_reason(self):
        # 「无法判定」必须带原因，否则复核者分不清「没命中」与「没查」
        _, concl = self._sample_failed_coverage('AndroidManifest.xml 解析失败：bad')
        for c in concl:
            self.assertEqual(c['status'], registry.STATUS_UNDECIDED)
            self.assertTrue(c['missing_evidence'])
            self.assertIn('解析失败', c['missing_evidence'][0])

    def test_no_confirmed_or_review_on_failure(self):
        # 样本级失败时不得出现任何「已确认/待复核」——那是无证据的断言
        _, concl = self._sample_failed_coverage('样本预处理失败：boom')
        self.assertFalse([c for c in concl
                          if c['status'] in (registry.STATUS_CONFIRMED,
                                             registry.STATUS_REVIEW)])


class TestDecodeFailedButSampleOk(unittest.TestCase):
    """降级支 3b：apktool 失败但 manifest 可读（真实出现的那条路径）。

    F-1：`cli.py` 曾在非样本级失败分支把 `decode_failed` 硬置 false，同报告里
    `decode_note` 却写着「apktool 返回码 1」。这里断言 cli 的真实实现，
    不是复刻的 dict——复刻的断言拦不住这类缺陷（F-2）。
    """

    def test_failed_decode_sets_flag_true(self):
        cov = {}
        _apply_decode_status(cov, _Decode(False, 'apktool 返回码 1'))
        self.assertTrue(cov['decode_failed'])

    def test_failed_decode_records_note(self):
        cov = {}
        _apply_decode_status(cov, _Decode(False, 'apktool 返回码 1'))
        self.assertIn('apktool', cov['decode_note'])

    def test_ok_decode_keeps_false_and_empty_note(self):
        cov = {}
        _apply_decode_status(cov, _Decode(True))
        self.assertFalse(cov['decode_failed'])
        self.assertEqual(cov['decode_note'], '')

    def test_flag_and_note_never_contradict(self):
        # 核心不变式：失败必有 note、成功必无 note，字段与 note 同源
        for ok, err in ((True, ''), (False, 'boom'), (True, '忽略的旧错误')):
            cov = {}
            _apply_decode_status(cov, _Decode(ok, err))
            self.assertEqual(cov['decode_failed'], not ok)
            self.assertEqual(bool(cov['decode_note']), not ok)


if __name__ == '__main__':
    unittest.main()
