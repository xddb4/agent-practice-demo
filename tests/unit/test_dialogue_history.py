import json
from copy import deepcopy

from backend.app.services.dialogue_history import compress_history
from core_engine.ai.prompts.dialogue import dialogue_instructions


def long_history():
    messages = [{'role': 'user', 'text': '长期目标是完成论文组会汇报，每周最多投入四小时。'},
                {'role': 'assistant', 'text': '建议分阶段准备。'}]
    for index in range(35):
        messages.extend([{'role': 'user', 'text': f'普通讨论{index}：' + '这段是其他话题的背景。' * 45},
                         {'role': 'assistant', 'text': '可以进一步讨论。' * 35}])
    return messages


def all_text(result):
    return json.dumps(result.context, ensure_ascii=False)


def test_short_conversation_is_kept_whole_without_fixed_ten_message_window():
    messages = [{'role': 'user' if index % 2 == 0 else 'assistant', 'text': f'短消息{index}'}
                for index in range(20)]
    result = compress_history(messages, '进展如何')
    assert result.context['近期对话'] == messages
    assert not result.context['对话压缩说明']['omitted']


def test_early_goal_survives_when_summary_and_recent_window_missed_it():
    messages = long_history()
    before = deepcopy(messages)
    result = compress_history(messages, '接下来怎么安排', summary='最近讨论了一些细节。')
    assert '每周最多投入四小时' in all_text(result)
    assert '论文组会汇报' in all_text(result)
    assert result.context['近期对话'][-1]['text'] == messages[-1]['text']
    assert result.context['对话压缩说明']['omitted']
    assert len(all_text(result)) <= 9000
    assert messages == before


def test_query_recalls_middle_history_and_selection_changes_with_question():
    messages = long_history()
    messages[20] = {'role': 'user', 'text': '材料甲的装置编号是蓝色盒子。'}
    messages[28] = {'role': 'user', 'text': '材料乙的标注方法是红色画线。'}
    first = compress_history(messages, '材料甲的装置编号是什么')
    second = compress_history(messages, '材料乙的标注方法是什么')
    assert '蓝色盒子' in all_text(first)
    assert '红色画线' in all_text(second)
    assert first.selected_indexes != second.selected_indexes


def test_latest_correction_is_preserved_with_order_and_explicit_priority_rule():
    messages = long_history()
    messages[50] = {'role': 'user', 'text': '更正：以后每周只能投入两小时，原先四小时不适用了。'}
    result = compress_history(messages, '接下来安排什么', summary='每周四小时。')
    entries = result.context['关键历史信息']
    assert any('以后每周只能投入两小时' in entry['text'] for entry in entries)
    assert [entry['message_index'] for entry in entries] == sorted(entry['message_index'] for entry in entries)
    assert '最新用户纠正' in result.context['对话压缩说明']['rule']
    assert '旧约束被更新时不得沿用' in result.context['对话压缩说明']['rule']


def test_relevant_clause_at_end_of_old_long_message_is_not_prefix_truncated():
    messages = long_history()
    messages[12] = {'role': 'user', 'text': '普通背景。' * 500 + '最关键的限制：只能使用开放数据集，不能购买私有数据。'}
    result = compress_history(messages, '数据集的限制是什么')
    assert '只能使用开放数据集' in all_text(result)
    for entry in result.context['关键历史信息']:
        assert entry['text'] in messages[entry['message_index'] - 1]['text']


def test_summary_and_excerpts_are_bounded_and_do_not_turn_assistant_claims_into_user_facts():
    messages = long_history()
    messages[18] = {'role': 'assistant', 'text': '模型建议尝试量子计算方法。'}
    result = compress_history(messages, '量子计算方法是什么', summary='摘要内容。' * 500)
    assert len(result.context['用户长期情况摘要']) == 1800
    assert len(all_text(result)) <= 9000
    related = [entry for entry in result.context['关键历史信息'] if '量子计算' in entry['text']]
    assert related and all(entry['role'] == 'assistant' for entry in related)
    assert '不能只总结最近几轮' in dialogue_instructions([])
