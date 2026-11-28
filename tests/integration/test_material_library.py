"""Existing uploads automatically populate the private backend document store."""
import uuid

import pymupdf
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.app.main import app
from backend.app.core.db import Record, Session
from backend.app.repositories.material_documents import MaterialDocumentRepository
import backend.app.api.routes as routes


def account():
    client = TestClient(app)
    response = client.post('/api/auth/register', json={
        'email': uuid.uuid4().hex + '@example.com', 'password': 'library-test-password',
    })
    assert response.status_code == 200
    return client, response.json()['id']


def upload(client, name, content):
    response = client.post('/api/files', files={'file': (name, content, 'application/octet-stream')})
    assert response.status_code == 200, response.text
    return response.json()


def test_long_document_tail_is_saved_beyond_legacy_preview(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    client, owner = account()
    content = '实验方法与数据记录。\n\n' * 4000 + '独特的文末结论'
    result = upload(client, 'research.md', content.encode())
    assert len(result['text']) == 30000
    assert '独特的文末结论' not in result['text']
    metadata = result['document']
    assert metadata['characters'] == len(content)
    assert metadata['status'] == 'ready' and metadata['index_status'] == 'not_indexed'
    with Session() as db:
        repository = MaterialDocumentRepository(db, owner)
        listing = repository.list(0, 20)
        assert listing['total'] == 1
        assert listing['items'][0]['id'] == result['id']
        assert 'text' not in listing['items'][0]
        last = repository.chunks(result['id'], metadata['chunk_count'] - 1, 1)
        assert '独特的文末结论' in last['items'][0]['text']


def test_pdf_page_positions_and_redaction_survive_storage(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    client, owner = account()
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((40, 40), 'Methods. author@example.com')
        pdf.new_page().insert_text((40, 40), 'Results and limitations.')
        raw = pdf.tobytes()
    result = upload(client, 'paper.pdf', raw)
    with Session() as db:
        response = MaterialDocumentRepository(db, owner).chunks(result['id'], 0, 10)
    assert response['document']['page_count'] == 2
    assert [item['page'] for item in response['items']] == [1, 2]
    assert 'author@example.com' not in str(response)
    assert '[邮箱已隐藏]' in response['items'][0]['text']
    assert response['items'][1]['text'] == 'Results and limitations.'


def test_backend_documents_and_original_files_are_owner_scoped(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    first, owner = account()
    other, other_owner = account()
    result = upload(first, 'notes.txt', b'Private study notes')
    key = result['id']
    with Session() as db:
        repository = MaterialDocumentRepository(db, other_owner)
        assert repository.list(0, 20)['total'] == 0
        with pytest.raises(HTTPException) as caught:
            repository.chunks(key, 0, 10)
        assert caught.value.status_code == 404
        with pytest.raises(HTTPException):
            repository.remove(key)
    assert other.get(result['url']).status_code == 404
    assert first.get(result['url']).status_code == 200
    with Session() as db:
        MaterialDocumentRepository(db, owner).remove(key)
        db.commit()
        assert db.get(Record, 'material:' + key) is None
        assert db.get(Record, 'file:' + key) is None
        assert db.scalars(select(Record).where(Record.kind == 'material-chunk',
                          Record.data['file_id'].as_string() == key)).first() is None


def test_empty_scanned_pdf_is_not_reported_as_readable(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    client, _ = account()
    with pymupdf.open() as pdf:
        pdf.new_page()
        result = upload(client, 'scan.pdf', pdf.tobytes())
    assert result['document']['status'] == 'no_text'
    assert result['document']['chunk_count'] == 0
    assert result['document']['page_count'] == 1


def test_existing_upload_requires_login_and_no_public_library_api_is_added():
    client = TestClient(app)
    assert client.post('/api/files', files={'file': ('notes.txt', b'notes', 'text/plain')}).status_code == 401
    assert not any(path.startswith('/api/materials') for path in app.openapi()['paths'])


def test_document_failure_rolls_back_metadata_and_removes_new_original(monkeypatch, tmp_path):
    monkeypatch.setattr(routes, 'root', tmp_path)
    client, owner = account()
    def fail(*_args):
        raise RuntimeError('storage failure')
    monkeypatch.setattr(MaterialDocumentRepository, 'save', fail)
    with pytest.raises(RuntimeError):
        client.post('/api/files', files={'file': ('notes.txt', b'notes', 'text/plain')})
    with Session() as db:
        assert db.scalars(select(Record).where(Record.owner == owner, Record.kind == 'file')).first() is None
        assert MaterialDocumentRepository(db, owner).list(0, 20)['total'] == 0
    assert not list((tmp_path / 'uploads').glob('*'))
