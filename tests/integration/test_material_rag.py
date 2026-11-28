import uuid

from fastapi.testclient import TestClient

from backend.app.main import app
import backend.app.api.routes as routes


def account():
    client = TestClient(app)
    assert client.post('/api/auth/register', json={
        'email': uuid.uuid4().hex + '@example.com', 'password': 'rag-test-password',
    }).status_code == 200
    return client


def source_file(client):
    raw = ('General introduction.\n\n' * 1800 +
           'Zeta experiment results show a limitation: the validation covers only two datasets.')
    response = client.post('/api/files', files={'file': ('paper.txt', raw.encode(), 'text/plain')})
    assert response.status_code == 200
    return response.json()['id']


def test_late_document_section_reaches_model_and_sources_return_from_server(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    monkeypatch.setattr(routes, 'runtime_settings', lambda _: {})
    client, other = account(), account()
    key = source_file(client)
    def invoke(state):
        material = state['materials'][0]
        assert 'Zeta experiment results' in material['text']
        assert len(material['text']) <= 3500
        citation = material['citations'][0]
        assert citation['chunk_index'] > 1000
        return {'route': 'recommend', 'result': {'items': [], 'notice': '参考[' + citation['id'] + ']'}}
    monkeypatch.setattr(routes.workflow, 'invoke', invoke)
    payload = {'route': 'recommend', 'text': 'zeta experiment limitation', 'material_ids': [key]}
    assert other.post('/api/agent', json=payload).status_code == 404
    response = client.post('/api/agent', json=payload)
    assert response.status_code == 200, response.text
    assert response.json()['material_citations'][0]['file_id'] == key
    assert response.json()['material_retrieval'][0]['status'] == 'matched'


def test_paper_attachment_creates_reading_record_not_author_ability(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    monkeypatch.setattr(routes, 'runtime_settings', lambda _: {})
    client = account()
    key = source_file(client)
    monkeypatch.setattr(routes.workflow, 'invoke', lambda _: {'route': 'evidence', 'result': {
        'items': [{'title': '掌握高级算法', 'source': '作者提出算法并完成实验',
                   'dimension': '计算与系统思维', 'rationale': '模型推断'}], 'notice': ''}})
    response = client.post('/api/agent', json={'route': 'evidence', 'text': '我读了这篇论文', 'material_ids': [key]})
    assert response.status_code == 200, response.text
    item = response.json()['items'][0]
    assert item['source'] == '我读了这篇论文' and item['dimension'] is None
    assert not item['personal_details_confirmed']
    assert '掌握高级算法' not in response.text
    assert all(not entry['evidence'] for entry in client.get('/api/report').json()['dimensions'])
    candidate = {'id': 1, 'title': item['title'], 'body': item['source'], 'desc': item['rationale'],
                 'source_type': item['source_type'], 'kind': item['kind'], 'dim': -1,
                 'personal_details_confirmed': False, 'status': '待确认'}
    assert client.put('/api/state', json={'tasks': [], 'evidence': [candidate]}).status_code == 200
    accepted = {**candidate, 'dim': 1, 'status': '已接受'}
    assert client.put('/api/state', json={'tasks': [], 'evidence': [accepted]}).status_code == 422
    accepted.update(personal_details_confirmed=True, body='我逐项比较了两种方法的假设，并整理了未覆盖的数据情形。')
    assert client.put('/api/state', json={'tasks': [], 'evidence': [accepted]}).status_code == 200
    report = client.get('/api/report').json()
    assert report['dimensions'][1]['evidence'][0]['kind'] == 'self_report'
    assert '待评估' in report['dimensions'][1]['level']


def test_followup_reuses_only_current_conversation_material_and_not_its_author_evidence(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    monkeypatch.setattr(routes, 'runtime_settings', lambda _: {})
    client = account()
    key = source_file(client)
    monkeypatch.setattr(routes.workflow, 'invoke', lambda _: {'route': 'recommend', 'result': {'items': [], 'notice': ''}})
    plan = client.post('/api/agent', json={'route': 'recommend', 'text': '阅读论文', 'material_ids': [key]}).json()
    def followup(state):
        assert state['materials'][0]['file_id'] == key
        assert 'Zeta experiment results' in state['materials'][0]['text']
        label = state['materials'][0]['citations'][0]['id']
        return {'result': {'reply': '原文只覆盖两个数据集[' + label + ']。', 'changes': [],
                           'evidence_candidates': [{'quote': '请解释zeta实验局限', 'title': '作者能力'}]}}
    monkeypatch.setattr(routes.dialogue_workflow, 'invoke', followup)
    response = client.post('/api/plans/' + plan['id'] + '/dialogue', json={'text': '请解释zeta实验局限'})
    assert response.status_code == 200, response.text
    turn = response.json()['messages'][-1]
    assert turn['material_citations'][0]['file_id'] == key
    assert turn['evidence_candidates'] == []
