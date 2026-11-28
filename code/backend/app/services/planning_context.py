"""Read fresh workload and report facts; never infer proficiency from completion speed."""
import hashlib
import json
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .scheduling_availability import FixedScheduleCalendar
from ..schemas.agent import DIMENSIONS

LOCAL = ZoneInfo('Asia/Shanghai')
COORDINATION_POLICY = (
    '先结合当前目标、长期偏好、能力证据和整体任务负担，再确定本轮范围。'
    '当前明确要求优先于历史摘要；未知时长不按零工作量理解，不能承诺有空。'
    '其他方案任务只作协调参考，不能通过当前方案的编号修改；优先复用已有任务，避免重复新增。'
    '依赖按任务标识及来源方案区分，缺失或跨方案依赖须询问，不能凭同名断定已完成。'
    '证据不足不表示能力低；历时不是实际学习用时，延期、取消不直接归因于能力。'
    '任务负担过高时建议缩减或暂缓，并说明取舍；所有正式任务变更均待用户确认。'
)


def task_minutes(task):
    value = task.get('duration', task.get('estimated_minutes'))
    if isinstance(value, bool):
        return None
    try:
        minutes = float(value)
        return int(minutes) if 0 < minutes <= 10080 else None
    except (TypeError, ValueError, OverflowError):
        return None


def task_day(task):
    for key in ('date', 'ddl'):
        try:
            return date.fromisoformat(str(task.get(key, ''))[:10])
        except ValueError:
            continue
    return None


def deadline_day(task):
    try:
        return date.fromisoformat(str(task.get('ddl', task.get('deadline', '')))[:10])
    except ValueError:
        return None


def report_dimensions(evidence, include_evidence=False):
    confirmed = [item for item in evidence if item.get('status') == '已接受']
    result = []
    for index, name in enumerate(DIMENSIONS):
        records = [item for item in confirmed if item.get('dim') == index]
        row = {'name': name, 'evidence_count': len(records),
               'level': '已有过程证据，水平待评估' if records else '证据不足',
               'trend': '暂无可比历史', 'confidence': '有限',
               'next': '补充含问题、方法、对照数据和反思的作品'}
        if include_evidence:
            row['evidence'] = records
        result.append(row)
    return result


def coordination_fingerprint(tasks, evidence, expired_tasks):
    payload = json.dumps([tasks, evidence, expired_tasks], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def workload_context(tasks, expired_tasks=None, *, plan_id=None, now=None, limit=16):
    today = (now or datetime.now(LOCAL)).astimezone(LOCAL).date()
    end = today + timedelta(days=13)
    active = [task for task in tasks if not task.get('done')]
    flexible = [task for task in active if not task.get('start')]
    dated = [(task, task_day(task)) for task in flexible]
    near = [task for task, day in dated if day is not None and day <= end]
    deadlines = [deadline_day(task) for task in flexible]
    calendar = FixedScheduleCalendar([task for task in tasks if task.get('start')])
    fixed_minutes = 0
    for offset in range(14):
        intervals = calendar.busy_intervals(today + timedelta(days=offset))
        fixed_minutes += len({minute for start, stop in intervals for minute in range(max(0, start), min(1440, stop))})
    ordered = sorted(active, key=lambda task: (
        task_day(task) or date.max, task.get('q', 3), str(task.get('id', ''))))
    # Other plans must remain visible even when the current plan has many entries.
    others = [task for task in ordered if plan_id is None or task.get('agent_run_id') != plan_id]
    related = others[:limit]
    fields = ('id', 'title', 'date', 'start', 'end', 'ddl', 'duration', 'q',
              'agent_run_id', 'proposal_index', 'task_key', 'depends_on', 'repeat')
    return {
        'window': {'start': today.isoformat(), 'end': end.isoformat()},
        'total_tasks': len(tasks), 'active_tasks': len(active),
        'completed_tasks': sum(bool(task.get('done')) for task in tasks),
        'expired_tasks': len(expired_tasks or []),
        'fixed_tasks': len(active) - len(flexible), 'flexible_tasks': len(flexible),
        'known_flexible_minutes': sum(task_minutes(task) or 0 for task in flexible),
        'unknown_duration_tasks': sum(task_minutes(task) is None for task in flexible),
        'near_term_flexible_tasks': len(near),
        'due_within_window': sum(day is not None and today <= day <= end for day in deadlines),
        'overdue_active_tasks': sum(day is not None and day < today for day in deadlines),
        'near_term_known_minutes': sum(task_minutes(task) or 0 for task in near),
        'undated_flexible_tasks': sum(day is None for _, day in dated),
        'fixed_minutes_in_window': fixed_minutes,
        'other_tasks_count': len(others),
        'related_tasks': [{key: (str(task[key])[:160] if key == 'title' else task[key])
                           for key in fields if key in task} for task in related],
        'omitted': len(others) > len(related),
        'rule': COORDINATION_POLICY,
        'limitations': '汇总覆盖全部当前任务，明细仅为按日期与象限排序的样本；无日期任务也有负担。'
                        '固定安排按重复规则合并重叠分钟；灵活任务仅有预计时长，不代表已有精确时段。'
                        '未采纳的候选不计入正式负担；过期任务单独统计，不自动恢复。',
    }
