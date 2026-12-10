# -*- coding: utf-8 -*-
"""test_rerun_analyze.py · 受控 runner（rerun_analyze）的权限边界与比对口径

背景：五道边界第 2 条「要执行就走受控 runner」。此前 rerun_analyze 只返回
「未执行」，证据层级永远停在 STATIC；2026-12-10 接入受控 runner 后，评价器
第一次具备执行能力——因此权限边界的回归测试比功能本身更重要。

本测试不跑真实 APK（慢且依赖 java），只验证**拒绝路径**与**比对口径**：
- 互评目标必须拒绝（不在别人仓库里跑别人的代码）；
- 样本路径必须在 lab/apks/ 内，穿越与绝对路径一律拒绝；
- 样本指纹与 meta.json 不一致必须拒绝（被换过的样本重跑没有意义）；
- 比对归一化：证据 ID 重排、channel 归一、B 通道项排除；
- 真实差异必须能被发现——不能为了「通过」把差异也归一化掉。
"""

import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from evaluator.agent import Budget
from evaluator.tools import (RestrictedTools, _compare_conclusions,
                             _std_conclusions)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = 'RUN-20261126-205219-3356097a'


def _report(conclusions=None, coverage=None):
    return {
        'conclusions': conclusions if conclusions is not None else [],
        'coverage': coverage if coverage is not None else {},
    }


def _conc(rid, status='已确认', channel='A', notes=None, eids=None, loc='x:1'):
    return {
        'criterion_id': rid, 'status': status, 'channel': channel,
        'location': loc, 'evidence_ids': eids if eids is not None else [],
        'notes': notes or [], 'missing_evidence': [],
        'human_signoff': 'pending',
    }


class TestPermissionBoundaries(unittest.TestCase):
    """受控 runner 的拒绝路径：这些必须永远成立。"""

    def test_peer_mode_rejected(self):
        # 互评目标不执行代码——最重要的一条
        t = RestrictedTools(ROOT, ROOT, RUN, {}, 'peer', Budget())
        out = t.request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertIn('仅限本仓库自评', out['error'])

    def test_target_differs_from_owner_rejected(self):
        # 即使 mode=self，target 与 owner 不同也必须拒绝
        t = RestrictedTools(ROOT, os.path.join(ROOT, 'docs'), RUN, {}, 'self', Budget())
        out = t.request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertIn('仅限本仓库自评', out['error'])

    def test_rejection_never_claims_reproduced(self):
        # 被拒绝时不得声称验证过
        t = RestrictedTools(ROOT, ROOT, RUN, {}, 'peer', Budget())
        out = t.request_registered_test('x', 'rerun_analyze')
        self.assertEqual(out['evidence_level'], 'STATIC')
        self.assertTrue(out.get('not_independently_verified'))


class TestSamplePathBoundary(unittest.TestCase):
    """样本路径白名单：不在 lab/apks/ 内或含穿越一律拒绝。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='rerun_path_')
        self.run_dir = os.path.join(self.tmp, 'evidence', RUN)
        os.makedirs(self.run_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _tools(self):
        return RestrictedTools(self.tmp, self.tmp, RUN, {}, 'self', Budget(),
                               run_dir=self.run_dir)

    def _write_meta(self, apk_path, sha='a' * 64):
        with open(os.path.join(self.run_dir, 'meta.json'), 'w',
                  encoding='utf-8') as f:
            json.dump({'run_id': RUN, 'apk_path': apk_path,
                       'apk_sha256': sha}, f)

    def test_path_outside_lab_apks_rejected(self):
        self._write_meta('lab/truth/bad01.json')
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertIn('lab/apks/', out['error'])

    def test_path_traversal_rejected(self):
        self._write_meta('lab/apks/../../secret.apk')
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertNotEqual(out['evidence_level'], 'REPRODUCED')

    def test_absolute_path_rejected(self):
        self._write_meta('/etc/passwd')
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])

    def test_missing_meta_rejected(self):
        # 不写 meta.json：无法确定样本身份，必须拒绝而不是猜
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertIn('meta.json', out['error'])

    def test_meta_without_apk_fields_rejected(self):
        with open(os.path.join(self.run_dir, 'meta.json'), 'w',
                  encoding='utf-8') as f:
            json.dump({'run_id': RUN}, f)
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertIn('apk_path', out['error'])

    def test_unparsable_meta_rejected(self):
        with open(os.path.join(self.run_dir, 'meta.json'), 'w',
                  encoding='utf-8') as f:
            f.write('{ not json')
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])


class TestSampleFingerprint(unittest.TestCase):
    """样本指纹：被换过的样本重跑没有意义，必须拒绝。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='rerun_sha_')
        self.run_dir = os.path.join(self.tmp, 'evidence', RUN)
        os.makedirs(self.run_dir)
        self.apk_dir = os.path.join(self.tmp, 'lab', 'apks')
        os.makedirs(self.apk_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _tools(self):
        return RestrictedTools(self.tmp, self.tmp, RUN, {}, 'self', Budget(),
                               run_dir=self.run_dir)

    def test_sha_mismatch_rejected(self):
        apk = os.path.join(self.apk_dir, 'x.apk')
        with open(apk, 'wb') as f:
            f.write(b'fake apk content')
        with open(os.path.join(self.run_dir, 'meta.json'), 'w',
                  encoding='utf-8') as f:
            json.dump({'run_id': RUN, 'apk_path': 'lab/apks/x.apk',
                       'apk_sha256': 'b' * 64}, f)   # 与实际不符
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertIn('指纹', out['error'])
        self.assertEqual(out['evidence_level'], 'STATIC')

    def test_missing_sample_rejected(self):
        with open(os.path.join(self.run_dir, 'meta.json'), 'w',
                  encoding='utf-8') as f:
            json.dump({'run_id': RUN, 'apk_path': 'lab/apks/nope.apk',
                       'apk_sha256': 'b' * 64}, f)
        out = self._tools().request_registered_test('x', 'rerun_analyze')
        self.assertFalse(out['ok'])
        self.assertIn('不存在', out['error'])


class TestCompareNormalization(unittest.TestCase):
    """比对口径：归一化该归的，真实差异必须留着。"""

    def test_identical_no_diff(self):
        a = _report([_conc('R-MAN-01')])
        self.assertEqual(_compare_conclusions(a, _report([_conc('R-MAN-01')])), [])

    def test_evidence_id_renumbering_tolerated(self):
        # 重跑必然重新编号证据 ID，编号本身不是结论
        a = _report([_conc('R-MAN-01', eids=['EV-1', 'EV-2'])])
        b = _report([_conc('R-MAN-01', eids=['EV-9', 'EV-8'])])
        self.assertEqual(_compare_conclusions(a, b), [])

    def test_channel_fusion_vs_a_tolerated(self):
        # 原正本开过 B 时标 fusion，重跑关 B 时标 A：同一结论的不同标注
        a = _report([_conc('R-MAN-01', channel='fusion')])
        b = _report([_conc('R-MAN-01', channel='A')])
        self.assertEqual(_compare_conclusions(a, b), [])

    def test_b1_downgrade_note_tolerated(self):
        # B1 复核降级理由在关 B 重跑时必然不同，收敛为哨兵
        a = _report([_conc('R-MAN-01', notes=['B1 复核判定：误报'])])
        b = _report([_conc('R-MAN-01', notes=[])])
        self.assertEqual(_compare_conclusions(a, b), [])

    def test_b_side_excluded(self):
        # R-B-* 是 B 侧疑点，属 LLM 波动，不参与比对
        a = _report([_conc('R-MAN-01'), _conc('R-B-001', status='待复核')])
        b = _report([_conc('R-MAN-01')])
        self.assertEqual(_compare_conclusions(a, b), [])

    def test_status_change_is_detected(self):
        # 档位变了就是结论变了，必须报出来
        a = _report([_conc('R-MAN-01', status='已确认')])
        b = _report([_conc('R-MAN-01', status='待复核')])
        diffs = _compare_conclusions(a, b)
        self.assertEqual(len(diffs), 1)
        self.assertEqual(diffs[0]['kind'], 'field_mismatch')
        self.assertIn('status', diffs[0]['fields'])

    def test_location_change_is_detected(self):
        # 坐标变了也是结论变了
        a = _report([_conc('R-MAN-01', loc='smali:10')])
        b = _report([_conc('R-MAN-01', loc='smali:99')])
        diffs = _compare_conclusions(a, b)
        self.assertEqual(len(diffs), 1)
        self.assertIn('location', diffs[0]['fields'])

    def test_missing_rule_is_detected(self):
        a = _report([_conc('R-MAN-01'), _conc('R-MAN-02')])
        b = _report([_conc('R-MAN-01')])
        diffs = _compare_conclusions(a, b)
        self.assertEqual(len(diffs), 1)
        self.assertEqual(diffs[0]['kind'], 'missing_in_rerun')

    def test_extra_rule_is_detected(self):
        a = _report([_conc('R-MAN-01')])
        b = _report([_conc('R-MAN-01'), _conc('R-MAN-02')])
        diffs = _compare_conclusions(a, b)
        self.assertEqual(diffs[0]['kind'], 'missing_in_original')

    def test_coverage_b_channel_excluded(self):
        # 重跑关 B：checked 少通道B项、not_checked 多通道B项，都不算差异
        a = _report([_conc('R-MAN-01')],
                    {'checked': ['R-MAN-01', '通道B(模型:x)'], 'not_checked': []})
        b = _report([_conc('R-MAN-01')],
                    {'checked': ['R-MAN-01'],
                     'not_checked': ['通道 B（显式禁用）']})
        self.assertEqual(_compare_conclusions(a, b), [])

    def test_coverage_real_change_detected(self):
        # 非 B 通道的覆盖变化必须报出来
        a = _report([_conc('R-MAN-01')], {'checked': ['R-MAN-01'], 'not_checked': []})
        b = _report([_conc('R-MAN-01')],
                    {'checked': ['R-MAN-01'],
                     'not_checked': ['R-PERM-01（smali 不可用）']})
        diffs = _compare_conclusions(a, b)
        self.assertTrue(any(d.get('field') == 'not_checked' for d in diffs))

    def test_decode_failed_change_detected(self):
        a = _report([_conc('R-MAN-01')], {'decode_failed': False})
        b = _report([_conc('R-MAN-01')], {'decode_failed': True})
        diffs = _compare_conclusions(a, b)
        self.assertTrue(any(d.get('field') == 'decode_failed' for d in diffs))

    def test_signoff_field_not_compared(self):
        # 签署由台账承载，不属于结论
        a = _report([_conc('R-MAN-01')])
        b = _report([dict(_conc('R-MAN-01'), human_signoff='余俊辉 复核')])
        self.assertEqual(_compare_conclusions(a, b), [])

    def test_std_conclusions_filters_b_side(self):
        r = _report([_conc('R-MAN-01'), _conc('R-B-001')])
        self.assertEqual(len(_std_conclusions(r)), 1)


if __name__ == '__main__':
    unittest.main()
