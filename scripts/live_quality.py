#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
live_quality.py —— 直播线路质量台账与定期轮转策略

设计目标（用户需求）:
  - 优质线路靠前优先使用；质量不佳的靠后，并降低扫描频率。
  - 质量不佳线路一周复扫一次，看是否"复活"，复活则恢复权重。

档位(tier):
  0 优质   : 连续成功 >= GOOD_STREAK 次
  1 常规   : 新线路 / 成败交替（默认）
  2 冷藏   : 连续失败 >= BAD_STREAK 次，质量不佳

轮转规则:
  - 每日探测(live_probe_all.py)跳过 tier=2 线路，减少扫描时间；
  - 周扫日(LIVE_WEEKLY_RECHECK=1，由 update_live.sh 在 UTC 周日设置)
    复扫全部线路，冷藏线路若连续成功达到阈值即自动"复活"回到 tier 0/1；
  - 构建订阅(build_own_live.py)把 tier=2 一律排到频道线路末尾，
    即便本次探测可播也要再观察，避免误选偶活线路。

持久化: data/live_line_quality.json （仅记录 URL -> 计数，不缓存探测结果）
"""
import os, json, sys
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, 'data')
QUALITY_PATH = os.path.join(DATA, 'live_line_quality.json')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import atomic_write_json

GOOD_STREAK = 3   # 连续成功次数 -> 优质
BAD_STREAK  = 3   # 连续失败次数 -> 冷藏(质量不佳)


def now_cn():
    return datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S CST')


def is_weekly():
    """周扫模式开关（由 update_live.sh 在 UTC 周日 export）"""
    return os.environ.get('LIVE_WEEKLY_RECHECK', '').strip() == '1'


def load():
    """读取台账；文件缺失/损坏时返回空台账，不影响主流程。"""
    if not os.path.exists(QUALITY_PATH):
        return {'updated_at': '', 'policy': {'good_streak': GOOD_STREAK,
                'bad_streak': BAD_STREAK}, 'lines': {}}
    try:
        d = json.load(open(QUALITY_PATH, encoding='utf-8'))
        if not isinstance(d, dict) or not isinstance(d.get('lines'), dict):
            raise ValueError('quality file shape invalid')
        return d
    except Exception:
        return {'updated_at': '', 'policy': {'good_streak': GOOD_STREAK,
                'bad_streak': BAD_STREAK}, 'lines': {}}


def save(state):
    state['updated_at'] = now_cn()
    state.setdefault('policy', {})['good_streak'] = GOOD_STREAK
    state['policy']['bad_streak'] = BAD_STREAK
    atomic_write_json(QUALITY_PATH, state)


def tier_of(entry):
    """由计数记录算档位：0 优质 / 1 常规 / 2 冷藏。"""
    if not entry:
        return 1
    if entry.get('bad_streak', 0) >= BAD_STREAK:
        return 2
    if entry.get('ok_streak', 0) >= GOOD_STREAK:
        return 0
    return 1


def tier_for(url, state):
    return tier_of(state.get('lines', {}).get(url))


def should_probe(url, state, weekly=None):
    """是否纳入本次探测：周扫全扫；日常跳过冷藏线路。"""
    if weekly is None:
        weekly = is_weekly()
    if weekly:
        return True
    return tier_for(url, state) != 2


def update(results, state):
    """
    用本次探测结果滚动更新台账。
    results: [(url, ok_bool), ...] —— 仅传实际探测过的线路，
             跳过的冷藏线路不更新（保持 last_check 不变，真正实现"一周一扫"）。
    """
    stamp = now_cn()
    lines = state.setdefault('lines', {})
    for url, ok in results:
        e = lines.get(url)
        if e is None:
            e = {'ok_streak': 0, 'bad_streak': 0, 'ok_count': 0,
                 'fail_count': 0, 'last_ok': '', 'last_check': ''}
            lines[url] = e
        if ok:
            e['ok_streak'] = e.get('ok_streak', 0) + 1
            e['bad_streak'] = 0
            e['ok_count'] = e.get('ok_count', 0) + 1
            e['last_ok'] = stamp
        else:
            e['bad_streak'] = e.get('bad_streak', 0) + 1
            e['ok_streak'] = 0
            e['fail_count'] = e.get('fail_count', 0) + 1
        e['last_check'] = stamp
    return state


def summary(state):
    c = {0: 0, 1: 0, 2: 0}
    for e in state.get('lines', {}).values():
        c[tier_of(e)] += 1
    return c


if __name__ == '__main__':
    s = load()
    c = summary(s)
    print(f'质量台账: 共 {len(s["lines"])} 条线路 | 优质 {c[0]} | 常规 {c[1]} | '
          f'冷藏(质量不佳) {c[2]} | 更新于 {s.get("updated_at", "-")}')
    print(f'本次模式: {"周扫(复扫冷藏)" if is_weekly() else "日常(跳过冷藏)"}')
