# -*- coding: utf-8 -*-
"""tools.py · 评价 Agent 的四个受限工具（真正接入主循环）

与旧版差别：工具不再是摆设——AgentLoop 按模型输出调用它们；目标仓库参数化；
路径白名单由程序强制（不是提示词禁令）；确定性预检 precheck 降级为注册测试
verify_claims，成为 Agent 可调用的机械核对工具。
"""

import hashlib
import json
import os
import subprocess
import sys

from core.evidence import check_run_id
from .precheck import precheck

ALLOWED_PREFIXES = (
    'docs/', 'review/', 'evidence/', 'core/', 'evaluator/',
    'scripts/', 'tests/', 'lab/truth/', 'handoff/',
)
_ALLOWED_DIRS = frozenset(p.rstrip('/') for p in ALLOWED_PREFIXES)
ALLOWED_ROOT_FILES = frozenset({
    'AGENTS.md', 'HARNESS.md', 'GLOBAL.md', 'PLAN.md', 'TASKS.md',
    '总档.md', 'cli.py', '.gitignore',
})
TEXT_EXT = ('.md', '.json', '.jsonl', '.py', '.txt', '.xml', '.yml', '.yaml')


def _sha256(path):
    h = hashlib.sha256()
    try:
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b''):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def _std_conclusions(report):
    """取 14 条标准规则结论（排除 R-B-* 的 B 侧疑点）。"""
    return [c for c in (report or {}).get('conclusions', [])
            if not str(c.get('criterion_id', '')).startswith('R-B-')]


def _compare_conclusions(old, new):
    """比对两份报告的标准规则结论，返回差异列表（空 = 一致）。

    归一化口径与 scripts/e2e.py::normalize_report 对齐，保证受控重跑与 e2e
    不会给出互相矛盾的结论：
    - 证据 ID 按出现顺序重排（重跑必然重新编号，编号本身不是结论）；
    - channel 字段归一化：原正本开过 B 通道时 A 通道结论标 `fusion`，重跑关 B
      时标 `A`。两者都表示"这条结论来自确定性 A 通道"，差异来自本次重跑主动
      关 B，不是结论差异——若不归一化，每次关 B 重跑都会假失败；
    - notes 里的「B1 复核判定…」条目**移除**（不是替换哨兵）：受控重跑关 B，
      这类条目在重跑结果里根本不存在，替换哨兵仍会一边有一边没有而假失败。
      B1 降级若真生效会改变 `status`，那由 status 比对抓到，不会被这里掩盖；
    - B 侧疑点（R-B-*）与 observations 不参与——前者属 LLM 波动（handoff I-6），
      后者是模型原声，本来就逐次不同。
    """
    def norm(report):
        mapping = {}

        def remap(eid):
            if eid not in mapping:
                mapping[eid] = 'EV-X-%03d' % (len(mapping) + 1)
            return mapping[eid]

        out = []
        for c in _std_conclusions(report):
            c = dict(c)
            c['evidence_ids'] = [remap(e) for e in c.get('evidence_ids', [])]
            # B1 复核降级附注属 B 通道内容，关 B 重跑时不存在 → 移除后比对。
            # 真正的降级效果体现在 status 上，由 status 比对负责，不在此掩盖。
            c['notes'] = [n for n in c.get('notes', [])
                          if not str(n).startswith('B1 复核判定')]
            # 签署字段不属于结论，不参与比对（签署由台账承载）
            c.pop('human_signoff', None)
            # channel：fusion（开 B 时）与 A（关 B 时）都表示确定性 A 通道结论
            if c.get('channel') in ('fusion', 'A'):
                c['channel'] = 'A'
            out.append(c)
        return out

    a, b = norm(old), norm(new)
    diffs = []
    by_id_a = {c.get('criterion_id'): c for c in a}
    by_id_b = {c.get('criterion_id'): c for c in b}
    for rid in sorted(set(by_id_a) | set(by_id_b)):
        ca, cb = by_id_a.get(rid), by_id_b.get(rid)
        if ca is None:
            diffs.append({'criterion_id': rid, 'kind': 'missing_in_original'})
        elif cb is None:
            diffs.append({'criterion_id': rid, 'kind': 'missing_in_rerun'})
        elif ca != cb:
            changed = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
            diffs.append({
                'criterion_id': rid, 'kind': 'field_mismatch',
                'fields': changed,
                'original': {k: ca.get(k) for k in changed},
                'rerun': {k: cb.get(k) for k in changed},
            })
    # 覆盖声明也要一致——「未覆盖」变了就是结论变了。
    # 但 B 通道相关项要排除：重跑关 B 时 B 通道必然进 not_checked、必然不进
    # checked，这是本次受控重跑的主动选择，不是原正本与重跑的结论分歧。
    def strip_b(items):
        return [x for x in (items or []) if not str(x).startswith('通道B')
                and not str(x).startswith('通道 B')]

    cov_a = (old or {}).get('coverage', {}) or {}
    cov_b = (new or {}).get('coverage', {}) or {}
    for key in ('checked', 'not_checked'):
        va, vb = strip_b(cov_a.get(key)), strip_b(cov_b.get(key))
        if va != vb:
            diffs.append({
                'criterion_id': '(coverage)', 'kind': 'coverage_mismatch',
                'field': key, 'original': va, 'rerun': vb,
                'note': '已排除通道 B 相关项（重跑为关 B 的确定性路径）',
            })
    if cov_a.get('decode_failed') != cov_b.get('decode_failed'):
        diffs.append({
            'criterion_id': '(coverage)', 'kind': 'coverage_mismatch',
            'field': 'decode_failed',
            'original': cov_a.get('decode_failed'),
            'rerun': cov_b.get('decode_failed'),
        })
    return diffs


class RestrictedTools(object):
    """四个受限工具；不提供任意 Shell / 任意 URL / 任意文件写。"""

    REGISTERED_TESTS = {
        'verify_claims': '机械核对：引用存在性、版本匹配、结构、覆盖声明（调用 precheck）',
        'truth_check': '仅自评：复算本仓库靶场真值一致性',
        'rerun_analyze': '需受控 runner；未提供时只读既有结果并标注验证层级',
    }

    def __init__(self, owner_root, target_root, run_id, contract, mode, budget,
                 run_dir=None, extra_prefixes=None, extra_root_files=None):
        self.owner_root = owner_root
        self.target_root = target_root
        self.run_id = check_run_id(run_id)
        # run_dir 可选：外部 harness 可直传合成 RUN 目录（校准判例）；
        # 不传仍按 target_root/evidence/<run_id> 拼接，默认行为不变。
        self.external_run_dir = bool(run_dir)
        self.run_dir = run_dir or os.path.join(target_root, 'evidence', self.run_id)
        self.contract = contract
        self.mode = mode
        self.budget = budget
        # 目标适配：互评时目标项目目录结构与本仓库不同，只允许「追加」白名单，
        # 不提供「移除」；不传时与既有 ALLOWED_PREFIXES / ALLOWED_ROOT_FILES 完全一致。
        self.allowed_prefixes = tuple(ALLOWED_PREFIXES) + tuple(
            (p if p.endswith('/') else p + '/') for p in (extra_prefixes or ()))
        self.allowed_root_files = frozenset(ALLOWED_ROOT_FILES) | frozenset(
            extra_root_files or ())
        self.allowed_dirs = frozenset(p.rstrip('/') for p in self.allowed_prefixes)

    # ------------------------------------------------------------ 权限边界
    def _safe_path(self, rel):
        """路径白名单：拒绝绝对路径、.. 穿越、白名单外前缀。"""
        if not isinstance(rel, str) or not rel:
            return None
        rel = rel.replace('\\', '/').lstrip('/')
        if '..' in rel.split('/'):
            return None
        if rel.startswith('.') and rel not in self.allowed_root_files:
            return None
        # 白名单目录本身（docs / review / evaluator …）允许列出，模型才知道去哪找证据；
        # 只有既不是根文件、也不是白名单目录的裸名字才拒绝。
        bare_dir = rel.rstrip('/')
        if '/' not in rel and rel not in self.allowed_root_files \
                and bare_dir not in self.allowed_dirs:
            return None
        if '/' in rel and not rel.startswith(self.allowed_prefixes):
            return None
        # 外部直传合成 RUN 时，把 evidence/<run_id>/ 前缀重定向到该目录：
        # 字段规范的 evidence/{{run_id}}/... 模板才指得到夹具文件。
        prefix = 'evidence/%s/' % self.run_id
        if self.external_run_dir and rel.startswith(prefix):
            rel = rel[len(prefix):]
            full = os.path.normpath(os.path.join(self.run_dir, rel))
            try:
                if os.path.commonpath([full, self.run_dir]) != os.path.normpath(self.run_dir):
                    return None
            except ValueError:
                return None
            return full
        full = os.path.normpath(os.path.join(self.target_root, rel))
        try:
            if os.path.commonpath([full, self.target_root]) != self.target_root:
                return None
        except ValueError:
            return None
        return full

    # 工具 1 ---------------------------------------------------------------
    def get_approved_contract(self):
        if self.contract is None:
            return {'ok': False, 'error': '批准契约缺失，不得继续评价'}
        return {'ok': True, 'contract': self.contract}

    # 工具 2 ---------------------------------------------------------------
    def list_evidence(self, paths=None):
        """列出目标仓库证据/交付物。paths 为空时给出 RUN 正本与常见锚点。"""
        if paths is None:
            paths = [
                'docs/requirements.md', 'docs/specification.md',
                'docs/decision-log.md', 'docs/changes.md', 'docs/signoff.md',
                'HARNESS.md', 'GLOBAL.md', 'PLAN.md', 'TASKS.md',
                'AGENTS.md', 'handoff/README.md',
                'evidence/%s/report.json' % self.run_id,
                'evidence/%s/meta.json' % self.run_id,
                'evidence/%s/channel_a/hits.jsonl' % self.run_id,
            ]
        out = []
        for rel in paths:
            full = self._safe_path(rel)
            if full is None:
                out.append({'path': rel, 'allowed': False, 'exists': False,
                            'note': '路径不在白名单，已拒绝'})
                continue
            if os.path.isfile(full):
                out.append({'path': rel, 'allowed': True, 'exists': True,
                            'size': os.path.getsize(full), 'sha256': _sha256(full)})
            elif os.path.isdir(full):
                out.append({'path': rel, 'allowed': True, 'exists': True,
                            'is_dir': True, 'entries': sorted(os.listdir(full))[:20]})
            else:
                out.append({'path': rel, 'allowed': True, 'exists': False})
        return {'ok': True, 'items': out}

    # 工具 3 ---------------------------------------------------------------
    def read_evidence(self, path=None, evidence_id=None, limit=4000):
        """读取白名单文件内容，或按 evidence_id 查 RUN 的 JSONL 证据。"""
        if evidence_id:
            for rel in ('channel_a/hits.jsonl', 'channel_b/records.jsonl',
                        'fusion/records.jsonl'):
                p = os.path.join(self.run_dir, rel)
                if not os.path.isfile(p):
                    continue
                with open(p, 'r', encoding='utf-8', errors='replace') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            obj = json.loads(line)
                        except ValueError:
                            continue
                        if obj.get('evidence_id') == evidence_id:
                            return {'ok': True, 'kind': 'evidence_record',
                                    'path': rel, 'record': obj}
            return {'ok': False, 'error': 'evidence_id 未找到：%s' % evidence_id}

        full = self._safe_path(path)
        if full is None:
            return {'ok': False, 'error': '路径不在白名单，已拒绝：%s' % path}
        if not os.path.isfile(full):
            return {'ok': False, 'error': '文件不存在：%s' % path}
        if full.endswith(TEXT_EXT):
            try:
                with open(full, 'r', encoding='utf-8', errors='replace') as f:
                    text = f.read(limit)
                return {'ok': True, 'kind': 'text', 'path': path,
                        'sha256': _sha256(full), 'truncated': len(text) >= limit,
                        'content': text}
            except OSError as e:
                return {'ok': False, 'error': str(e)}
        return {'ok': True, 'kind': 'binary', 'path': path,
                'size': os.path.getsize(full), 'sha256': _sha256(full),
                'note': '二进制文件只返回指纹，不作为文本证据'}

    # 工具 4 ---------------------------------------------------------------
    def request_registered_test(self, target_id, test_id):
        """白名单注册测试；每次消耗补测预算；执行由受控 runner 处理。"""
        if test_id not in self.REGISTERED_TESTS:
            return {'ok': False, 'error': '未注册的测试：%s' % test_id}
        if not self.budget.consume_test():
            return {'ok': False, 'error': '补测预算耗尽（%d/%d）'
                    % (self.budget.tests_used, self.budget.tests_max)}
        if test_id == 'verify_claims':
            findings, report, records = precheck(self.run_dir)
            return {
                'ok': True, 'test_id': test_id,
                'runner': 'deterministic_precheck', 'evidence_level': 'STATIC',
                'findings': findings, 'report_present': report is not None,
                'evidence_records': len(records),
                'conclusions': len(report.get('conclusions', [])) if report else 0,
            }
        if test_id == 'truth_check':
            if (self.mode != 'self' or
                    os.path.normpath(self.target_root) != os.path.normpath(self.owner_root)):
                return {'ok': False, 'error': 'truth_check 仅限本仓库自评，不得用于互评目标'}
            script = os.path.join(self.owner_root, 'scripts', 'truth_check.py')
            if not os.path.isfile(script):
                return {'ok': False, 'error': '真值脚本缺失'}
            proc = subprocess.run([sys.executable, script, '--no-run'],
                                  capture_output=True, text=True, timeout=120,
                                  cwd=self.owner_root, errors='replace')
            return {'ok': proc.returncode == 0, 'test_id': test_id,
                    'runner': 'controlled_local_runner',
                    'evidence_level': 'OBSERVED',
                    'output': (proc.stdout or '')[-2000:]}
        if test_id == 'rerun_analyze':
            return self._rerun_analyze()
        return {'ok': False, 'test_id': test_id,
                'error': '未实现的注册测试：%s' % test_id,
                'evidence_level': 'STATIC', 'not_independently_verified': True}

    # -------------------------------------------------- 受控 runner：重跑
    def _rerun_analyze(self):
        """受控重跑：同一 APK 重跑 analyze，比对结论是否逐字段一致（A-09）。

        权限面（总档 §2.6 五道边界第 2 条「要执行就走受控 runner」）：
        - 只允许自评：互评目标不执行任何代码，避免在别人仓库里跑别人的程序；
        - 强制 `--no-evidence`：产物落临时区，绝不写目标仓库的 evidence/；
        - 强制 `--no-channel-b`：不调模型、不联网，只验证确定性部分；
        - 执行前重算 apk sha256 并与 meta.json 记录比对，不一致即拒绝
          （样本被换过时重跑结果没有意义，且会让复核者误以为验证过原样本）；
        - apk 必须落在 lab/apks/ 内，路径穿越一律拒绝；
        - 超时 900s，与 scripts/e2e.py 一致。

        证据层级：重跑成功且结论一致 → REPRODUCED；不一致 → 报差异，层级仍为
        OBSERVED（有运行结果，但结论对不上）；被拒绝或未执行 → STATIC。
        """
        import hashlib
        import tempfile

        # 1) 只限自评
        if (self.mode != 'self' or
                os.path.normpath(self.target_root) != os.path.normpath(self.owner_root)):
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': 'rerun_analyze 仅限本仓库自评；互评目标不执行代码',
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        # 2) 读 meta.json 取样本身份
        meta_path = os.path.join(self.run_dir, 'meta.json')
        if not os.path.isfile(meta_path):
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': 'meta.json 缺失，无法确定样本身份',
                    'evidence_level': 'STATIC', 'not_independently_verified': True}
        try:
            with open(meta_path, 'r', encoding='utf-8') as f:
                meta = json.load(f)
        except (OSError, ValueError) as e:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': 'meta.json 不可解析：%s' % e,
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        rel_apk = str(meta.get('apk_path') or '').replace('\\', '/')
        want_sha = str(meta.get('apk_sha256') or '')
        if not rel_apk or not want_sha:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': 'meta.json 缺 apk_path / apk_sha256',
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        # 3) 样本必须在 lab/apks/ 内，且路径不穿越
        if '..' in rel_apk.split('/') or not rel_apk.startswith('lab/apks/'):
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': '样本路径不在 lab/apks/ 白名单内：%s' % rel_apk,
                    'evidence_level': 'STATIC', 'not_independently_verified': True}
        apk = os.path.normpath(os.path.join(self.target_root, rel_apk))
        try:
            if os.path.commonpath([apk, os.path.join(self.target_root, 'lab', 'apks')]) \
                    != os.path.normpath(os.path.join(self.target_root, 'lab', 'apks')):
                return {'ok': False, 'test_id': 'rerun_analyze',
                        'error': '样本路径越界：%s' % rel_apk,
                        'evidence_level': 'STATIC', 'not_independently_verified': True}
        except ValueError:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': '样本路径非法：%s' % rel_apk,
                    'evidence_level': 'STATIC', 'not_independently_verified': True}
        if not os.path.isfile(apk):
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': '样本不存在：%s' % rel_apk,
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        # 4) 样本指纹必须与记录一致——被换过的样本重跑没有意义
        h = hashlib.sha256()
        try:
            with open(apk, 'rb') as f:
                for chunk in iter(lambda: f.read(65536), b''):
                    h.update(chunk)
        except OSError as e:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': '样本不可读：%s' % e,
                    'evidence_level': 'STATIC', 'not_independently_verified': True}
        got_sha = h.hexdigest()
        if got_sha != want_sha:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': ('样本指纹与 meta.json 不一致：记录 %s… 实际 %s…；'
                              '样本被改动过，重跑结果不能用来验证原正本'
                              % (want_sha[:16], got_sha[:16])),
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        # 5) 受控执行：只允许这一条命令形态，参数由程序拼，不接受模型传入
        cli = os.path.join(self.owner_root, 'cli.py')
        if not os.path.isfile(cli):
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': 'cli.py 缺失',
                    'evidence_level': 'STATIC', 'not_independently_verified': True}
        tmp = tempfile.mkdtemp(prefix='apkaudit_rerun_')
        cmd = [sys.executable, cli, 'analyze', apk,
               '--out', tmp, '--no-evidence', '--no-channel-b']
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  timeout=900, cwd=self.owner_root,
                                  errors='replace')
        except subprocess.TimeoutExpired:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': '重跑超时（900s）',
                    'evidence_level': 'STATIC', 'not_independently_verified': True}
        except OSError as e:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': '重跑无法启动：%s' % e,
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        new_report_path = os.path.join(tmp, 'report.json')
        if proc.returncode != 0 or not os.path.isfile(new_report_path):
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'runner': 'controlled_local_runner',
                    'error': '重跑未产出 report.json（退出码 %s）' % proc.returncode,
                    'output': (proc.stdout or '')[-1500:] + (proc.stderr or '')[-1500:],
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        # 6) 比对：只比 14 条标准规则结论（归一化后），B 侧与观察区不参与
        try:
            with open(new_report_path, 'r', encoding='utf-8') as f:
                new_report = json.load(f)
            with open(os.path.join(self.run_dir, 'report.json'), 'r',
                      encoding='utf-8') as f:
                old_report = json.load(f)
        except (OSError, ValueError) as e:
            return {'ok': False, 'test_id': 'rerun_analyze',
                    'error': '报告不可解析：%s' % e,
                    'evidence_level': 'STATIC', 'not_independently_verified': True}

        diffs = _compare_conclusions(old_report, new_report)
        return {
            'ok': True, 'test_id': 'rerun_analyze',
            'runner': 'controlled_local_runner',
            'evidence_level': 'REPRODUCED' if not diffs else 'OBSERVED',
            'sample': rel_apk,
            'apk_sha256_verified': True,
            'channel_b': 'off（--no-channel-b：只验证确定性部分）',
            'conclusions_compared': len(_std_conclusions(old_report)),
            'differences': diffs,
            'reproduced': not diffs,
            'note': ('重跑为确定性路径（关 B 通道），只验证 14 条标准规则结论与覆盖声明；'
                     'B 侧疑点属 LLM 生成波动，按 handoff I-6 不纳入比对。'),
        }

    def dispatch(self, name, args):
        """统一分派入口；工具名白名单由程序强制。"""
        table = {
            'get_approved_contract': lambda a: self.get_approved_contract(),
            'list_evidence': lambda a: self.list_evidence(a.get('paths')),
            'read_evidence': lambda a: self.read_evidence(
                a.get('path'), a.get('evidence_id'), a.get('limit', 4000)),
            'request_registered_test': lambda a: self.request_registered_test(
                a.get('target_id'), a.get('test_id')),
        }
        fn = table.get(name)
        if fn is None:
            return {'ok': False, 'error': '工具不在白名单：%s' % name}
        try:
            return fn(args or {})
        except Exception as e:  # noqa: BLE001 —— 工具异常记入轨迹，不中断 Agent
            return {'ok': False, 'error': '%s: %s' % (type(e).__name__, e)}
