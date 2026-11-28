import re

import pytest
from fastapi import HTTPException

from backend.app.services.material_documents import build_document, document_chunks, CHUNK_CHARACTERS


def test_chunks_keep_all_non_whitespace_text_and_stable_page_references():
    text = '第一页长正文' * 300 + '\n\n段落二\f第二页的结论'
    chunks = list(document_chunks(text, is_pdf=True))
    assert all(len(chunk['text']) <= CHUNK_CHARACTERS for chunk in chunks)
    assert chunks[-1]['page'] == 2
    assert chunks[-1]['text'] == '第二页的结论'
    assert [chunk['index'] for chunk in chunks] == list(range(len(chunks)))
    assert re.sub(r'\s', '', ''.join(chunk['text'] for chunk in chunks)) == re.sub(r'\s', '', text)
    assert list(document_chunks(text, is_pdf=True)) == chunks


def test_text_document_does_not_invent_pdf_page_numbers():
    metadata, chunks = build_document('id', 'notes.txt', '正文\n\n更多正文', '.txt')
    assert metadata['page_count'] is None
    assert all(chunk['page'] is None for chunk in chunks)
    assert [chunk['paragraph'] for chunk in chunks] == [1, 2]


def test_excessive_extracted_text_is_rejected_before_document_storage():
    with pytest.raises(HTTPException) as caught:
        build_document('id', 'notes.txt', '文' * 2_000_001, '.txt')
    assert caught.value.status_code == 413
