import uuid

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import routes
from backend.app.core.db import Record, Session


def account():
    client = TestClient(app)
    user = client.post('/api/auth/register', json={
        'email': uuid.uuid4().hex + '@example.com', 'password': 'test-only-password'}).json()
    plan = uuid.uuid4().hex
    with Session() as db:
        db.add(Record(id=plan, owner=user['id'], kind='run', data={
            'route': 'recommend', 'input_source': '准备科研汇报',
            'items': [{'title': '整理实验', 'estimated_minutes': 30, 'date': '2090-01-02'}]}))
        db.commit()
    return client, plan


def test_generation_and_followup_read_latest_shared_workload_report(monkeypatch):
    client, plan = account()
    other, _ = account()
    monkeypatch.setattr(routes, 'runtime_settings', lambda _: {})
    other.put('/api/state', json={'tasks': [{'id': 1, 'title': '别人的私有任务'}], 'evidence': []})
    tasks = [{'id': i, 'title': '其他方案任务', 'duration': 20, 'q': 1} for i in range(60)]
    evidence = [{'id': 1, 'title': '已确认实验过程', 'dim': 2, 'status': '已接受'}]
    assert client.put('/api/state', json={'tasks': tasks, 'evidence': evidence}).status_code == 200
    seen = []
    def generate(state):
        seen.append(state['context'])
        return {'route': 'recommend', 'result': {'items': [], 'notice': ''}}
    monkeypatch.setattr(routes.workflow, 'invoke', generate)
    assert client.post('/api/agent', json={'route': 'recommend', 'text': '准备实验'}).status_code == 200
    assert seen[-1]['workload']['active_tasks'] == 60
    assert seen[-1]['ability_report'][2]['evidence_count'] == 1
    assert '别人的私有任务' not in str(seen)
    def dialogue(state):
        seen.append(state['context'])
        return {'result': {'reply': '根据最新任务量调整范围。', 'changes': []}}
    monkeypatch.setattr(routes.dialogue_workflow, 'invoke', dialogue)
    path = f'/api/plans/{plan}/dialogue'
    assert client.post(path, json={'text': '现在适合加量吗'}).status_code == 200
    assert seen[-1]['整体任务负担']['known_flexible_minutes'] == 1200
    assert seen[-1]['能力报告概况'][2]['evidence_count'] == 1
    client.put('/api/state', json={'tasks': tasks[:3], 'evidence': []})
    assert client.post(path, json={'text': '已经取消部分任务，再看一下'}).status_code == 200
    assert seen[-1]['整体任务负担']['active_tasks'] == 3
    assert seen[-1]['能力报告概况'][2]['evidence_count'] == 0


def test_other_task_changes_invalidate_pending_adjustment_without_writing(monkeypatch):
    client, plan = account()
    monkeypatch.setattr(routes, 'runtime_settings', lambda _: {})
    monkeypatch.setattr(routes.dialogue_workflow, 'invoke', lambda _: {'result': {
        'reply': '建议改到后一天。',
        'changes': [{'action': 'modify', 'index': 0, 'fields': {'date': '2090-01-03'}}]}})
    path = f'/api/plans/{plan}/dialogue'
    response = client.post(path, json={'text': '调整日期'})
    assert response.status_code == 200, response.text
    pending = response.json()['pending']['id']
    task = {'id': 1, 'title': '刚加入的另一任务', 'duration': 120}
    client.put('/api/state', json={'tasks': [task], 'evidence': []})
    before = client.get('/api/state').json()
    result = client.post(path + '/decision', json={'proposal_id': pending, 'apply': True})
    assert result.status_code == 409 and '任务负担' in result.text
    assert client.get('/api/state').json() == before
    assert client.post(path + '/decision', json={'proposal_id': pending, 'apply': False}).status_code == 200
