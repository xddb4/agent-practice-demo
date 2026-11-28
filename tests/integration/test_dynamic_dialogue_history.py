import uuid

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import routes
from backend.app.core.db import Record, Session


def test_early_history_is_selected_and_source_preserved_without_rewriting_saved_turns(monkeypatch):
    client = TestClient(app)
    user = client.post('/api/auth/register', json={
        'email': uuid.uuid4().hex + '@example.com', 'password': 'test-only-password'}).json()
    plan = uuid.uuid4().hex
    source = {'title': '旧资料来源', 'url': 'https://example.com/reference', 'checked_at': '2026-11-01'}
    messages = [{'role': 'user', 'text': '最初的目标是复现开放数据实验，只能在周末进行。'},
                {'role': 'assistant', 'text': '可以先核对材料。', 'sources': [source]}]
    for _ in range(40):
        messages.extend([{'role': 'user', 'text': '背景话题。' * 100},
                         {'role': 'assistant', 'text': '讨论细节。' * 100}])
    with Session() as db:
        db.add(Record(id=plan, owner=user['id'], kind='run', data={
            'route': 'recommend', 'input_source': '实验准备', 'items': [],
            'dialogue': {'messages': messages, 'memory': '近期讨论细节。', 'pending': None}}))
        db.commit()
    monkeypatch.setattr(routes, 'runtime_settings', lambda _: {})
    seen = []
    def invoke(state):
        seen.append(state['context'])
        return {'result': {'reply': '仍按周末安排实验准备。', 'changes': [],
                           'memory': '目标：复现开放数据实验；约束：只能周末进行。'}}
    monkeypatch.setattr(routes.dialogue_workflow, 'invoke', invoke)
    path = f'/api/plans/{plan}/dialogue'
    response = client.post(path, json={'text': '最初的实验目标和时间限制是什么'})
    assert response.status_code == 200, response.text
    assert any('只能在周末进行' in entry['text'] for entry in seen[0]['关键历史信息'])
    assert source in seen[0]['历史检索线索（保留原检索时间，不代表本轮已核验）']
    assert response.json()['messages'][:len(messages)] == [
        {key: value for key, value in message.items() if key in ('role', 'text', 'sources')} for message in messages]
    with Session() as db:
        saved = db.get(Record, plan).data['dialogue']
        assert saved['messages'][:len(messages)] == messages
        assert '只能周末进行' in saved['memory']
    withdrawn = client.post(path + '/withdraw', json={'token': response.json()['withdraw_token']})
    assert withdrawn.status_code == 200
    with Session() as db:
        assert db.get(Record, plan).data['dialogue']['memory'] == '近期讨论细节。'
