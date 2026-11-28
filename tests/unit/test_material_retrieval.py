import pytest

from backend.app.services.agent_errors import AgentOutputError
from backend.app.services.material_retrieval import query_terms, select_chunks
from backend.app.services.material_provenance import attach_material_provenance, personal_evidence_only
from backend.app.services.state_snapshot import validate_evidence
from fastapi import HTTPException


def chunk(index, text):
    return {'index': index, 'text': text, 'page': index + 1, 'paragraph': 1}


def test_specific_query_retrieves_tail_instead_of_head():
    chunks = [chunk(0, 'General introduction to a paper'),
              chunk(1, 'Unrelated background'),
              chunk(2, 'Results: the zeta experiment has an important limitation.')]
    selected, status = select_chunks(chunks, 'zeta experiment limitation')
    assert status == 'matched'
    assert selected[0]['index'] == 2


def test_chinese_questions_expand_basic_english_section_terms():
    selected, status = select_chunks([chunk(0, 'Introduction'), chunk(1, 'Limitations and future work')], '这篇论文的局限')
    assert status == 'matched' and selected[0]['index'] == 1
    assert 'limitation' in query_terms('论文的局限')


def test_no_match_is_not_replaced_with_unrelated_prefix():
    selected, status = select_chunks([chunk(0, 'Graph algorithms and experiments')], '海洋生态')
    assert selected == [] and status == 'no_match'


def test_bare_reading_statement_gets_explicit_overview_not_matching_claim():
    chunks = [chunk(0, 'Introduction'), chunk(1, 'Methods'), chunk(2, 'Conclusions')]
    selected, status = select_chunks(chunks, '我读了这篇论文')
    assert status == 'overview'
    assert [item['index'] for item in selected] == [0, 2]


def test_material_authors_achievement_never_becomes_personal_evidence():
    result = {'items': [{'title': '已掌握新算法', 'source': '作者提出算法并完成实验', 'dimension': '计算与系统思维'}]}
    guarded = personal_evidence_only(result, '我读了这篇论文', [{'name': 'paper.pdf'}])
    item = guarded['items'][0]
    assert item['source'] == '我读了这篇论文'
    assert item['dimension'] is None
    assert item['source_type'] == 'material_reading' and item['kind'] == 'self_report'
    assert not item['personal_details_confirmed']
    assert '作者提出算法并完成实验' not in str(guarded)


def test_reading_record_cannot_be_accepted_without_personal_details():
    item = {'id': 1, 'source_type': 'material_reading', 'kind': 'self_report',
            'status': '待确认', 'dim': -1, 'body': '我读了论文'}
    validate_evidence([item])
    with pytest.raises(HTTPException):
        validate_evidence([{**item, 'dim': 1, 'status': '已接受'}])
    validate_evidence([{**item, 'dim': 1, 'status': '已接受', 'personal_details_confirmed': True,
                        'body': '我整理了研究问题与两项实验局限，并对照原文核对图表。'}])


def test_reference_labels_must_exist_in_server_retrieval():
    materials = [{'name': 'paper.pdf', 'retrieval': 'matched', 'citations': [
        {'id': 'M1-3', 'page': 3, 'file_name': 'paper.pdf', 'quote': 'Results'}]}]
    result = attach_material_provenance({'reply': '依据[M1-3]。'}, materials)
    assert result['material_citations'][0]['page'] == 3
    with pytest.raises(AgentOutputError):
        attach_material_provenance({'reply': '依据[M1-999]。'}, materials)
