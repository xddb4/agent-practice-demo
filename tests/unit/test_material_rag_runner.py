import importlib.util
import json
from pathlib import Path

import httpx
import pytest


spec = importlib.util.spec_from_file_location(
    'validate_material_rag', Path(__file__).resolve().parents[2] / 'scripts/validate_material_rag.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def test_prepare_does_not_connect_or_assume_a_model(monkeypatch, tmp_path):
    def forbidden(*_args, **_kwargs):
        pytest.fail('Preparation cannot connect to the API')
    monkeypatch.setattr(runner.httpx, 'Client', forbidden)
    path = tmp_path / 'report.json'
    assert runner.main(['--output', str(path)]) == 0
    report = json.loads(path.read_text(encoding='utf-8'))
    assert report['status'] == 'pending_live' and report['model'] is None
    assert len(report['cases']) == 3


def test_old_running_product_is_blocked_before_model_calls():
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json={'status': 'ok'}))
    with httpx.Client(base_url='http://localhost', transport=transport) as client:
        with pytest.raises(runner.CheckBlocked, match='尚未更新'):
            runner.verify_service(client)


def test_saved_account_provider_must_match_expected_provider():
    transport = httpx.MockTransport(lambda request: httpx.Response(200, json={
        'configured': True, 'provider': 'deepseek', 'model': 'example-model'}))
    with httpx.Client(base_url='http://localhost', transport=transport) as client:
        with pytest.raises(runner.CheckBlocked, match='不一致'):
            runner.account_model(client, 'qwen')


def test_runner_uses_product_api_and_keeps_manual_review_pending():
    calls = []
    def handle(request):
        payload = json.loads(request.content)
        calls.append(payload)
        assert request.url.path == '/api/agent'
        assert payload['material_ids'] == ['owned-file']
        if payload['route'] == 'evidence':
            output = {'items': [{'source_type': 'material_reading', 'kind': 'self_report',
                                 'dimension': None, 'personal_details_confirmed': False,
                                 'source': payload['text']}]}
        elif '珊瑚礁' in payload['text']:
            output = {'material_citations': [], 'material_retrieval': [{'status': 'no_match'}]}
        else:
            output = {'dialogue_reply': '方法见[M1-3]。', 'material_citations': [{'id': 'M1-3'}]}
        return httpx.Response(200, json=output)
    with httpx.Client(base_url='http://localhost', transport=httpx.MockTransport(handle)) as client:
        report = runner.run_cases(client, 'owned-file')
    assert len(calls) == 3
    assert all(row['status'] == 'generated_pending_manual' for row in report)
    assert all(row['manual_review'] == 'pending' for row in report)


def test_failed_requests_never_record_raw_provider_response():
    transport = httpx.MockTransport(lambda request: httpx.Response(502, json={'detail': 'private-provider-marker'}))
    with httpx.Client(base_url='http://localhost', transport=transport) as client:
        results = runner.run_cases(client, 'owned-file')
    assert all(item['status'] == 'request_failed' for item in results)
    assert 'private-provider-marker' not in json.dumps(results)
