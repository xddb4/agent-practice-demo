import json
from copy import deepcopy
from datetime import datetime
from zoneinfo import ZoneInfo

from backend.app.services.context import bounded_context
from backend.app.services.planning_context import workload_context, report_dimensions
from backend.app.services.scheduling import planning_slots, schedule_plan
from core_engine.ai.prompts.generation import initial_context

NOW = datetime(2026, 11, 25, 8, tzinfo=ZoneInfo('Asia/Shanghai'))


def test_totals_cover_unsampled_tasks_and_do_not_infer_unknown_durations():
    tasks = [{'id': i, 'title': '其他方案任务', 'duration': 30, 'agent_run_id': 'other',
              'date': '2026-11-26'} for i in range(70)]
    tasks += [{'id': 71, 'title': '无日期未知时长'},
              {'id': 72, 'title': '完成任务', 'duration': 600, 'done': True}]
    before = deepcopy(tasks)
    context = workload_context(tasks, [{'task': {'id': 99}}], plan_id='current', now=NOW)
    assert context['active_tasks'] == 71 and context['completed_tasks'] == 1
    assert context['known_flexible_minutes'] == 2100
    assert context['unknown_duration_tasks'] == 1 and context['undated_flexible_tasks'] == 1
    assert context['expired_tasks'] == 1 and context['omitted']
    assert len(context['related_tasks']) == 16
    assert tasks == before


def test_recurring_fixed_load_merges_overlaps_and_preserves_other_plan_identity():
    tasks = [{'id': 1, 'title': '每周课程', 'date': '2026-11-18', 'repeat': '每周',
              'start': '10:00', 'end': '12:00', 'agent_run_id': 'other'},
             {'id': 2, 'title': '重叠安排', 'date': '2026-11-25', 'start': '11:00', 'end': '12:00'}]
    context = workload_context(tasks, plan_id='current', now=NOW)
    assert context['fixed_minutes_in_window'] == 240
    assert context['related_tasks'][0]['agent_run_id'] == 'other'


def test_existing_flexible_commitment_reduces_real_scheduler_budget():
    text = json.dumps({'截止日期': '2026-12-01', '每周小时': 2})
    existing = [{'id': 1, 'title': '另一方案准备', 'duration': 90, 'date': '2026-11-26'},
                {'id': 2, 'title': '已完成', 'duration': 100, 'done': True}]
    slots, budget = planning_slots(text, existing, NOW)
    assert budget['minutes_available'] == 30
    assert budget['weeks'][0]['existing_flexible_minutes'] == 90
    items, result = schedule_plan([{'title': '新练习', 'estimated_minutes': 40}], text, existing, NOW, (slots, budget))
    assert not result['feasible'] and items[0]['date'] is None
    existing[0]['done'] = True
    assert planning_slots(text, existing, NOW)[1]['minutes_available'] == 120


def test_adopted_sessions_prevent_overlap_and_unknown_estimates_stay_visible():
    existing = [{'title': '已采纳方案', 'duration': 60, 'date': '2026-11-25',
                 'suggested_sessions': [{'start': '2026-11-25T08:00:00+08:00',
                                         'end': '2026-11-25T09:00:00+08:00'}]},
                {'title': '缺少预计用时'}]
    text = json.dumps({'截止日期': '2026-11-25', '每周小时': 2})
    items, budget = schedule_plan([{'title': '新练习', 'estimated_minutes': 30}], text, existing, NOW)
    assert budget['weeks'][0]['unknown_duration_tasks'] == 1
    assert items[0]['suggested_sessions'][0]['start'] >= '2026-11-25T09:00'


def test_report_counts_accepted_evidence_and_keeps_uncertainty():
    records = [{'dim': 2, 'status': '已接受', 'kind': 'self_report'},
               {'dim': 2, 'status': '待确认'}]
    rows = report_dimensions(records)
    assert rows[2]['evidence_count'] == 1
    assert rows[2]['level'] == '已有过程证据，水平待评估'
    assert rows[0]['level'] == '证据不足'


def test_summary_carries_evidence_even_when_model_does_not_call_profile_tool():
    context = bounded_context({'tasks': [], 'evidence': [
        {'id': 1, 'title': '个人实验过程', 'dim': 2, 'status': '已接受'}]})
    initial = initial_context({'route': 'recommend', 'context': context})
    assert initial['evidence'][0]['id'] == 1
    assert initial['ability_report'][2]['evidence_count'] == 1
    assert 'workload' in initial


def test_context_bound_keeps_global_counts_even_after_detail_trim():
    tasks = [{'id': i, 'title': '任务' * 200, 'duration': 60} for i in range(500)]
    context = bounded_context({'tasks': tasks, 'evidence': []}, limit=2000)
    assert len(json.dumps(context, ensure_ascii=False)) <= 2000
    assert context['workload']['active_tasks'] == 500
    assert context['workload']['known_flexible_minutes'] == 30000
