# -*- coding: utf-8 -*-
"""report.py · 双渲染：report.md（人读主交付物）+ report.json（机器读支撑件）"""

import json

from . import registry

STATUS_TO_MD_TITLE = {
    registry.STATUS_CONFIRMED: '已确认',
    registry.STATUS_REVIEW: '待复核',
    registry.STATUS_UNDECIDED: '无法判定',
}


def build_report_json(run_id, apk_name, apk_sha256, versions, conclusions, coverage,
                      state_history=None, budget=None, observations=None):
    return {
        'run_id': run_id,
        'target': {'apk_name': apk_name, 'apk_sha256': apk_sha256},
        'versions': versions,
        'conclusions': conclusions,
        'observations': observations or [],
        'coverage': coverage,
        'state': state_history,
        'budget': budget,
    }


def render_md(report, meta_extra=None):
    lines = []
    tgt = report['target']
    lines.append('# APK 静态审计报告 %s' % report['run_id'])
    lines.append('')
    lines.append('- 样本：`%s`' % tgt['apk_name'])
    lines.append('- sha256：`%s`' % tgt['apk_sha256'])
    lines.append('- 规则包版本：`%s`　｜　通道 B 模型：`%s`'
                 % (report['versions'].get('rule_pack'),
                    report['versions'].get('channel_b_model', 'none')))
    if meta_extra:
        for k, v in meta_extra.items():
            lines.append('- %s：%s' % (k, v))
    lines.append('')
    lines.append('> 证据层级说明：本项目只读、不执行被测 APK，全部证据层级上限为 STATIC。')
    lines.append('> 签署：本报告不含签署字段。签署状态以 `docs/signoff.md` 为唯一来源，'
                 '本文件不复制、不回填签署值。')
    lines.append('')

    cov = report['coverage']
    lines.append('## 覆盖声明')
    lines.append('')
    lines.append('- 已检查（%d 条）：%s' % (len(cov.get('checked', [])), '；'.join(cov.get('checked', [])) or '—'))
    not_checked = cov.get('not_checked', [])
    lines.append('- 未覆盖（%d 条）：%s' % (len(not_checked), '；'.join(not_checked) or '—'))
    if cov.get('decode_failed'):
        lines.append('- 解码状态：**失败** —— %s' % cov.get('decode_note', ''))
    else:
        lines.append('- 解码状态：正常%s' % ('（复用缓存）' if cov.get('decode_reused') else ''))
    for note in cov.get('notes', []):
        lines.append('- 附注：%s' % note)
    lines.append('')

    groups = {registry.STATUS_CONFIRMED: [], registry.STATUS_REVIEW: [], registry.STATUS_UNDECIDED: []}
    for c in report['conclusions']:
        status = c.get('status')
        if status not in groups:
            # 未知档位会在下面三档遍历里被静默丢弃——宁可报错，也不让判点消失
            raise ValueError('结论 %s 的状态非法：%r'
                             % (c.get('criterion_id', '?'), status))
        groups[status].append(c)

    for status in (registry.STATUS_CONFIRMED, registry.STATUS_REVIEW, registry.STATUS_UNDECIDED):
        items = groups.get(status, [])
        lines.append('## %s（%d 条）' % (status, len(items)))
        lines.append('')
        if status == registry.STATUS_UNDECIDED and items:
            no_hit = sum(1 for c in items if not c.get('missing_evidence'))
            missing = len(items) - no_hit
            lines.append('> 其中：规则已执行、机械未命中 %d 条（不构成安全结论）｜'
                         '规则未执行 %d 条（覆盖缺口）' % (no_hit, missing))
            lines.append('')
        if not items:
            lines.append('（无）')
            lines.append('')
            continue
        for i, c in enumerate(items, 1):
            lines.append('### %d. %s · %s' % (i, c['criterion_id'], c.get('scope', '')))
            lines.append('')
            # 签署字段不在报告里渲染：report.md 与 report.json 曾在同一份结果上给出
            # 互相矛盾的签署状态（json 写签署值、md 写 pending），根因是签署值由人工
            # 回填进 evidence/ 正本、而渲染层读不到。签署唯一来源是 docs/signoff.md，
            # 这里不显示、不推断、不回填——读不到就不写，不写"pending"冒充未签。
            lines.append('- 状态：%s ｜ 通道：%s' % (c['status'], c['channel']))
            if c.get('evidence_ids'):
                lines.append('- 证据：%s' % ', '.join('`%s`' % e for e in c['evidence_ids']))
            loc = c.get('location', '')
            lines.append('- 定位坐标：')
            for part in loc.split(' | '):
                if part:
                    lines.append('    - `%s`' % part)
            for note in c.get('notes', []):
                if note:
                    lines.append('- 说明：%s' % note)
            if c.get('missing_evidence'):
                lines.append('- 缺口：%s' % '；'.join(c['missing_evidence']))
            lines.append('')

    obs = report.get('observations') or []
    if obs:
        lines.append('## B 通道观察（非结论 · 保留模型原声）')
        lines.append('')
        lines.append('> 以下为 LLM 复核/扫描的补充观察，**未经机械核查、不作为结论、不计入三档统计**；'
                     '仅用于人工参考。')
        lines.append('')
        for o in obs:
            tag = o.get('source', 'B')
            rid = o.get('rule_id', '')
            loc = o.get('location', '')
            lines.append('- [%s%s] %s%s' % (
                tag, ('·' + rid) if rid else '', o.get('claim', ''),
                ('（位置：%s）' % loc) if loc else ''))
            if o.get('note'):
                lines.append('    - %s' % o['note'])
        lines.append('')

    lines.append('---')
    lines.append('*本报告由 apkaudit 生成（规则包 %s）。复核方式：按定位坐标直达原文，'
                 '比对 raw_snippet 与证据 JSONL；签署状态见 `docs/signoff.md`，'
                 '未经签署的结论不生效。*'
                 % report['versions'].get('rule_pack'))
    return '\n'.join(lines) + '\n'


def dump_json(report):
    return json.dumps(report, ensure_ascii=False, indent=2)
