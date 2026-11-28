"""Budgeted extractive history plus a rolling model summary; stored turns stay intact."""
import json
import re
from dataclasses import dataclass


HISTORY_BUDGET = 9000
SUMMARY_LIMIT = 1800
IMPORTANCE = {
    'correction': re.compile(r'更正|改为|改成|纠正|不再|之前.{0,12}(?:不|错)|不是.{0,16}而是|以后'),
    'constraint': re.compile(r'只能|不能|不要|没空|每周|每天|通常|固定|最多|至少|必须|预算|截止|小时|分钟'),
    'goal': re.compile(r'目标|希望|打算|准备|想要|重点|优先|长期'),
    'progress': re.compile(r'已经|做完|完成了|还没|尚未|进度|卡在|遇到|困难|不会'),
}
HISTORY_RULE = (
    '摘要可能遗漏细节；历史摘录为带原消息序号的原话，按原顺序排列，不保证仍然适用。'
    '根据本轮明确要求、最新用户纠正和实时数据库判断；旧约束被更新时不得沿用。'
    '临时、假设、转述或引用不能自动当成长期事实；assistant内容不是用户自述。'
    '有冲突且无法确认时询问，不编造省略部分。'
)


def encoded_size(value):
    return len(json.dumps(value, ensure_ascii=False))


def query_terms(text):
    words = re.findall(r'[a-z0-9]{2,}|[\u4e00-\u9fff]+', text.lower())
    terms = set()
    for word in words:
        if re.fullmatch(r'[\u4e00-\u9fff]+', word):
            terms.update(word[index:index + 2] for index in range(len(word) - 1))
        else:
            terms.add(word)
    return terms - {'什么', '这个', '那个', '一下', '可以', '怎么', '我们', '现在', '之前'}


@dataclass(frozen=True)
class Excerpt:
    turn: int
    offset: int
    text: str
    role: str
    labels: tuple
    relevance: int

    def rank(self):
        user = self.role == 'user'
        return (self.relevance * (6 if user else 3)
                + (8 if 'correction' in self.labels else 0)
                + (5 if 'constraint' in self.labels else 0)
                + (3 if user and self.labels else 0), self.turn)

    def public(self):
        return {'message_index': self.turn + 1, 'role': self.role, 'text': self.text}


def excerpts(messages, terms):
    result = []
    for turn, message in enumerate(messages):
        role = message.get('role')
        if role not in ('user', 'assistant'):
            continue
        text = str(message.get('text', ''))
        # Windows cover the whole message, including important clauses near its end.
        for sentence in re.finditer(r'[^。！？!?\n]+[。！？!?\n]*', text):
            for offset in range(sentence.start(), sentence.end(), 360):
                fragment = text[offset:min(offset + 360, sentence.end())]
                labels = tuple(label for label, pattern in IMPORTANCE.items()
                               if role == 'user' and pattern.search(fragment))
                relevance = min(20, sum(term in fragment.lower() for term in terms))
                result.append(Excerpt(turn, offset, fragment, role, labels, relevance))
    return result


@dataclass
class CompressedHistory:
    context: dict
    selected_indexes: tuple


class HistoryCompressor:
    def __init__(self, messages, query, summary='', limit=HISTORY_BUDGET):
        self.messages = messages
        self.limit = limit
        terms = query_terms(query)
        self.parts = excerpts(messages, terms)
        self.min_relevance = min(2, len(terms)) if terms else 1
        self.selected = {}
        self.recent_indexes = []
        self.context = {
            '用户长期情况摘要': str(summary or '')[:SUMMARY_LIMIT],
            '近期对话': [], '关键历史信息': [],
            '对话压缩说明': {'strategy': 'importance_relevance_summary_v1',
                         'total_messages': len(messages), 'character_limit': limit,
                         'omitted': False, 'rule': HISTORY_RULE},
        }

    def build(self):
        complete = [{'role': turn['role'], 'text': str(turn.get('text', ''))}
                    for turn in self.messages]
        self.context['近期对话'] = complete
        if encoded_size(self.context) <= self.limit:
            return CompressedHistory(self.context, tuple(range(len(self.messages))))
        self.context['近期对话'] = []
        self.context['对话压缩说明']['omitted'] = True
        self._recent()
        self._anchors()
        self._relevant()
        indexes = sorted({*self.recent_indexes, *(part.turn for part in self.selected.values())})
        return CompressedHistory(self.context, tuple(indexes))

    def _recent(self):
        budget = min(3000, self.limit // 3)
        for index in range(len(self.messages) - 1, -1, -1):
            message = self.messages[index]
            content = str(message.get('text', ''))
            if len(content) > 800:
                ranked = sorted((part for part in self.parts if part.turn == index), key=lambda part: part.rank(), reverse=True)
                chosen = sorted(ranked[:2], key=lambda part: part.offset)
                content = ' […] '.join(part.text for part in chosen)
            candidate = {'role': message['role'], 'text': content}
            recent = [candidate, *self.context['近期对话']]
            if encoded_size(recent) > budget:
                break
            self.context['近期对话'] = recent
            self.recent_indexes.insert(0, index)

    def _add(self, part, budget=None):
        key = (part.turn, part.offset)
        if part.turn in self.recent_indexes or key in self.selected:
            return
        selected = {**self.selected, key: part}
        entries = [value.public() for _, value in sorted(selected.items())]
        candidate = {**self.context, '关键历史信息': entries}
        if encoded_size(candidate) > (budget or self.limit):
            return
        self.selected = selected
        self.context['关键历史信息'] = entries

    def _anchors(self):
        users = [part for part in self.parts if part.role == 'user']
        if not users:
            return
        # Protect an early goal even when summary generation missed it. Reserve space
        # for the newest correction/constraints instead of filling it with the first turn.
        anchor_budget = self.limit - min(2000, self.limit // 4)
        first = [part for part in users if part.turn == users[0].turn]
        for part in sorted(first, key=lambda part: part.rank(), reverse=True)[:2]:
            self._add(part, anchor_budget)
        for label in ('correction', 'constraint', 'goal', 'progress'):
            candidates = [part for part in users if label in part.labels]
            if candidates:
                latest = max(candidates, key=lambda part: (part.turn, part.offset))
                self._add(latest)

    def _relevant(self):
        for part in sorted(self.parts, key=lambda part: part.rank(), reverse=True):
            if part.relevance >= self.min_relevance or part.labels:
                self._add(part)


def compress_history(messages, query, summary='', limit=HISTORY_BUDGET):
    return HistoryCompressor(messages, query, summary, limit).build()
