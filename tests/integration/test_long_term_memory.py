import uuid
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import routes
from backend.app.core.db import Record, Session
from backend.app.services.long_term_memory import (
    apply_memory_updates, read_preferences, preference_context, validate_updates, filter_forgotten)


def update(quote, key='weekly_time', scope='stable', action='set'):
    return {'action': action, 'key': key, 'quote': quote, 'category': 'study_constraints', 'scope': scope}


def account():
    client = TestClient(app)
    user = client.post('/api/auth/register', json={
        'email': uuid.uuid4().hex + '@example.com', 'password': 'test-only-password'}).json()
    return client, user['id']


def save(owner, changes, text, **kwargs):
    with Session() as db:
        apply_memory_updates(db, owner, changes, text, 'source', **kwargs)
        db.commit()


def test_auto_capture_first_recommendation_and_followup_reaches_other_plan(monkeypatch):
    client, owner = account()
    other, other_owner = account()
    monkeypatch.setattr(routes, 'runtime_settings', lambda _: {})
    def generate(state):
        return {'route': 'recommend', 'result': {'items': [], 'notice': '',
            'memory_updates': [update('我通常每周有四小时学习时间')]}}
    monkeypatch.setattr(routes.workflow, 'invoke', generate)
    first = client.post('/api/agent', json={'route': 'recommend', 'text': '我通常每周有四小时学习时间'})
    assert first.status_code == 200, first.text
    assert 'memory_updates' not in first.json()
    assert preference_context(owner)['entries']['weekly_time']['quote'] == '我通常每周有四小时学习时间'
    assert not preference_context(other_owner)['entries']
    captured = []
    def next_generation(state):
        captured.append(state['context'])
        return {'route': 'recommend', 'result': {'items': [], 'notice': ''}}
    monkeypatch.setattr(routes.workflow, 'invoke', next_generation)
    second = client.post('/api/agent', json={'route': 'recommend', 'text': '准备另一门课程'})
    assert second.status_code == 200
    assert captured[0]['用户长期偏好']['entries']['weekly_time']['quote'].endswith('四小时学习时间')
    monkeypatch.setattr(routes.dialogue_workflow, 'invoke', lambda _: {'result': {
        'reply': '后续按新的投入时间安排。', 'changes': [],
        'memory_updates': [update('我以后每周只有两小时')]}})
    result = client.post(f"/api/plans/{first.json()['id']}/dialogue", json={'text': '我以后每周只有两小时'})
    assert result.status_code == 200, result.text
    assert preference_context(owner)['entries']['weekly_time']['quote'] == '我以后每周只有两小时'
    assert client.post(f"/api/plans/{first.json()['id']}/dialogue/withdraw",
                       json={'token': result.json()['withdraw_token']}).status_code == 200
    assert preference_context(owner)['entries']['weekly_time']['quote'].endswith('四小时学习时间')


@pytest.mark.parametrize('text,quote', [
    ('假设我每周有四小时', '我每周有四小时'),
    ('作者每周有四小时', '每周有四小时'),
    ('我读了这篇论文', '我读了这篇论文'),
    ('安排下一步', '我每周有四小时'),
    ('我刚完成三组实验', '我刚完成三组实验'),
])
def test_inference_attachment_quotes_and_third_party_statements_are_not_saved(text, quote):
    assert validate_updates([update(quote)], text) == []


def test_temporary_conditions_expire_and_unknown_deadlines_not_saved_forever():
    owner = uuid.uuid4().hex
    now = datetime(2026, 11, 28, 14, tzinfo=timezone.utc)
    save(owner, [update('我今天晚上没空', scope='stable')], '我今天晚上没空', now=now)
    assert preference_context(owner, now)['entries']['weekly_time__today']['expires_at'].startswith('2026-11-29')
    assert not preference_context(owner, now + timedelta(hours=3))['entries']
    save(owner, [update('我这周每晚都没空', key='evening')], '我这周每晚都没空', now=now)
    assert preference_context(owner, now)['entries']['evening__this_week']['expires_at'].startswith('2026-11-30')
    assert not validate_updates([update('我下周每天都没空')], '我下周每天都没空')


def test_temporary_override_does_not_destroy_stable_background():
    owner = uuid.uuid4().hex
    now = datetime(2026, 11, 28, 14, tzinfo=timezone.utc)
    save(owner, [update('我通常每周有四小时')], '我通常每周有四小时', now=now)
    save(owner, [update('我这周只有一小时')], '我这周只有一小时', now=now)
    assert len(preference_context(owner, now)['entries']) == 2
    after = preference_context(owner, now + timedelta(days=3))['entries']
    assert list(after) == ['weekly_time']


def test_forget_requires_explicit_intent_clears_summaries_and_masks_old_history():
    owner = uuid.uuid4().hex
    quote = '我通常每周有四小时'
    save(owner, [update(quote)], quote)
    assert validate_updates([update('讨论下一步', action='delete')], '讨论下一步') == []
    with Session() as db:
        db.add(Record(id=owner + ':plan', owner=owner, kind='run', data={
            'dialogue': {'memory': '用户每周投入四小时', 'messages': [{'role': 'assistant', 'text': '答复', 'previous_memory': '旧摘要'}]}}))
        db.commit()
    save(owner, [update('忘记每周时间约束', action='delete')], '忘记每周时间约束')
    assert not preference_context(owner)['entries']
    assert quote not in str(filter_forgotten(owner, {'历史': quote}))
    assert filter_forgotten(owner, {'本轮消息': quote})['本轮消息'] == quote
    with Session() as db:
        assert db.get(Record, owner + ':plan').data['dialogue']['memory'] == ''
    save(owner, [update(quote)], quote)
    assert not preference_context(owner)['entries']


def test_failed_transaction_does_not_write_memory_and_stale_version_is_rejected():
    owner = uuid.uuid4().hex
    quote = '我每周有四小时'
    with Session() as db:
        apply_memory_updates(db, owner, [update(quote)], quote, 'plan', expected_version=0)
        db.rollback()
    assert read_preferences(owner)['version'] == 0
    save(owner, [update(quote)], quote, expected_version=0)
    with pytest.raises(HTTPException) as error:
        save(owner, [update('我每周有两小时')], '我每周有两小时', expected_version=0)
    assert error.value.status_code == 409


def test_show_and_clear_work_without_model_and_prevent_recall_in_other_plan(monkeypatch):
    client, owner = account()
    quote = '我每周有四小时'
    save(owner, [update(quote)], quote)
    def forbidden(*_):
        raise AssertionError('control must not invoke model or request settings')
    monkeypatch.setattr(routes, 'runtime_settings', forbidden)
    monkeypatch.setattr(routes.workflow, 'invoke', forbidden)
    response = client.post('/api/agent', json={'route': 'recommend', 'text': '你记得我什么'})
    assert response.status_code == 200 and quote in response.json()['dialogue_reply']
    cleared = client.post('/api/agent', json={'route': 'recommend', 'text': '忘记所有记忆'})
    assert cleared.status_code == 200 and not preference_context(owner)['entries']
    assert quote not in str(filter_forgotten(owner, {'历史': quote}))
