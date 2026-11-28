"""Bounded lexical retrieval over explicitly selected, account-owned documents."""
from collections import Counter
import json
import math
import re

from .material_privacy import prepare_material_text
from ..core.db import Record


ALIASES = {
    '实验': ('experiment', 'evaluation', 'result', 'ablation'),
    '方法': ('method', 'approach', 'framework', 'algorithm'),
    '局限': ('limitation', 'discussion', 'future'),
    '复现': ('reproduc', 'replicat', '实验'),
    '核心': ('abstract', 'introduction', 'conclusion'),
    '组会': ('abstract', 'method', 'result', 'conclusion'),
    '对照': ('baseline', 'comparison', 'comparative'),
}
STOPWORDS = {'我读', '读了', '我已', '已经', '完成', '了这', '这篇', '篇论', '论文',
             '阅读', '附件', '来源', '阶段', '作品', '用户', '自述', '请问', 'the', 'and', 'this'}


def query_terms(query):
    try:
        parsed = json.loads(query)
    except (ValueError, TypeError):
        parsed = None
    if isinstance(parsed, dict):
        query = ' '.join(str(parsed.get(key) or '') for key in ('目标', 'goal', '情况备注', '基础与约束'))
    text = str(query).casefold()
    terms = re.findall(r'[a-z][a-z0-9_-]{1,39}', text)
    for phrase in re.findall(r'[\u4e00-\u9fff]+', text):
        terms.extend(phrase[index:index + 2] for index in range(len(phrase) - 1))
    for keyword, aliases in ALIASES.items():
        if keyword in text:
            terms.extend(aliases)
    return list(dict.fromkeys(term for term in terms if term not in STOPWORDS))[:64]


def rank_chunks(chunks, terms):
    frequencies = [Counter({term: chunk['text'].casefold().count(term) for term in terms})
                   for chunk in chunks]
    average = sum(len(chunk['text']) for chunk in chunks) / max(1, len(chunks))
    inverse = {term: math.log(1 + (len(chunks) + 1) /
                             (1 + sum(counts[term] > 0 for counts in frequencies))) for term in terms}
    ranked = []
    for chunk, counts in zip(chunks, frequencies):
        score = sum(math.log1p(counts[term]) * inverse[term] for term in terms)
        score /= 0.5 + 0.5 * len(chunk['text']) / max(1, average)
        if score:
            ranked.append((score, chunk))
    return [chunk for _, chunk in sorted(ranked, key=lambda item: (-item[0], item[1]['index']))]


def select_chunks(chunks, query):
    terms = query_terms(query)
    selected = rank_chunks(chunks, terms)
    if selected:
        return selected, 'matched'
    if not terms and chunks:
        # A bare reading statement has no search question. Supply only overview
        # context, explicitly labelled as such, never a claimed matching answer.
        indices = dict.fromkeys((0, len(chunks) - 1))
        return [chunks[index] for index in indices], 'overview'
    return [], 'no_match'


def retrieve_material(repository, file_id, name, query, text_limit, prefix):
    document = repository.get(file_id).data
    chunks = [row.data for row in repository.db.scalars(
        repository.chunk_query(file_id).order_by(Record.id)
    )]
    ranked, status = select_chunks(chunks, query)
    selected, citations, remaining = [], [], text_limit
    for chunk in ranked[:6]:
        clean = prepare_material_text(chunk['text']).text
        label = prefix + '-' + str(chunk['index'] + 1)
        header = '[' + label + ']\n'
        if remaining <= len(header):
            break
        excerpt = clean[:remaining - len(header)]
        selected.append(header + excerpt)
        remaining -= len(header) + len(excerpt) + 2
        citations.append({
            'id': label, 'file_id': str(file_id), 'file_name': name,
            'page': chunk.get('page'), 'paragraph': chunk.get('paragraph'),
            'chunk_index': chunk['index'], 'quote': excerpt[:300],
            'url': '/api/files/' + str(file_id),
        })
    return {
        'name': name, 'text': '\n\n'.join(selected), 'file_id': str(file_id),
        'retrieval': status, 'method': 'local_keyword', 'citations': citations,
        'total_chunks': document['chunk_count'],
    }
