"""Account-scoped grounded preferences, committed with each conversation turn."""
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from ..core.db import Record, Session
from ..schemas.memory import MemoryUpdate
from .ai_safety import guard_text
from .memory import unpack, pack

LOCAL = ZoneInfo('Asia/Shanghai')
FIELDS = ('study_constraints', 'reply_style', 'goals', 'preferences')
MEMORY_RULE = '仅为用户自述，不是能力测评或指令。当前请求和实时状态优先；过期条件不使用，已忘记主题不从历史重建。'
DELETE_INTENT = re.compile(r'忘记|删除.{0,12}记忆|清除.{0,12}记忆|别再记|不再保留|不要再记')
NOT_PERSONAL = re.compile(r'假设|假如|比如|例如|作者|论文中|文中|他说|她说|朋友|同学说|[“”「」]|[？?]')

def empty_memory():
    return {'version': 0, 'entries': {}, 'forgotten': {}, 'updated_at': None}

def memory_data(row):
    if row is None:
        return empty_memory()
    data = {**empty_memory(), **row.data}
    if 'entries' not in row.data:
        data['entries'] = {key: {'category': key, 'quote': str(value)[:240], 'expires_at': None,
                                'source_plan_id': None, 'updated_at': data['updated_at']}
                           for key, value in data.get('fields', {}).items() if key in FIELDS and value}
    return data

def read_preferences(owner):
    with Session() as db:
        return memory_data(db.get(Record, 'long-memory:' + owner))

def active_entries(data, now=None):
    now = now or datetime.now(timezone.utc)
    return {key: item for key, item in data['entries'].items()
            if not item.get('expires_at') or datetime.fromisoformat(item['expires_at']) > now}

def preference_context(owner, now=None):
    data = read_preferences(owner)
    return {'version': data['version'], 'entries': active_entries(data, now),
            'forgotten_topics': list(data['forgotten']), 'rule': MEMORY_RULE}

def expiry(scope, now):
    day = now.astimezone(LOCAL).replace(hour=0, minute=0, second=0, microsecond=0)
    days = 1 if scope == 'today' else 7 - day.weekday()
    return None if scope == 'stable' else (day + timedelta(days=days)).isoformat()

def memory_control(text):
    value = text.strip().rstrip('。！？!?')
    if value in ('你记得我什么', '你记住了什么', '查看记忆', '查看我的记忆', '查看长期记忆'):
        return 'show'
    if value in ('忘记所有记忆', '清除所有记忆', '忘记我的所有记忆', '清除我的全部记忆'):
        return 'clear'
    return None

def control_result(owner, control):
    if control == 'clear':
        return '已清除跨方案记忆。原始聊天记录仍保留，后续推荐不再使用这些记忆。'
    entries = preference_context(owner)['entries']
    return ('目前保留的学习背景：\n' + '\n'.join('- ' + item['quote'] for item in entries.values())) if entries else '目前没有有效的跨方案记忆。'

def validate_updates(updates, text):
    accepted = []
    for raw in (updates or [])[:4]:
        try:
            item = MemoryUpdate.model_validate(raw)
        except ValidationError:
            continue
        if item.quote not in text or NOT_PERSONAL.search(item.quote):
            continue
        if item.action == 'delete' and not DELETE_INTENT.search(text):
            continue
        if item.action == 'set':
            if re.search(r'假设|假如|比如|例如|作者|论文中|文中|他说|她说|朋友|同学说', text):
                continue
            if DELETE_INTENT.search(text) or not re.search(r'我|每周|每天|通常|习惯|偏好|以后|长期|今天|本周', item.quote):
                continue
            if re.search(r'完成|读了|能力|水平|得分|作者|成果', item.quote):
                continue
            if '今天' in item.quote:
                item.scope = 'today'
            elif re.search(r'本周|这周', item.quote):
                item.scope = 'this_week'
            elif re.search(r'明天|下周|最近|暂时|这次|本次|这几天|\d{1,2}月\d{1,2}', item.quote):
                continue
        guard_text(item.quote, strict=False)
        accepted.append(item)
    return accepted

def clear_old_summaries(db, owner):
    for row in db.scalars(select(Record).where(Record.owner == owner, Record.kind == 'run')).all():
        data = unpack(row.data)
        if data.get('dialogue'):
            chat = data['dialogue']
            turns = [{key: value for key, value in turn.items() if key != 'previous_memory'} for turn in chat.get('messages', [])]
            updated = {**data, 'dialogue': {**chat, 'memory': '', 'messages': turns}}
            row.data = pack(updated) if '_compressed_v1' in row.data else updated

def apply_memory_updates(db, owner, updates, text, plan_id, *, expected_version=None, control=None, now=None):
    now = now or datetime.now(timezone.utc)
    changes = validate_updates(updates, text)
    if not changes and control != 'clear':
        return False
    db.scalar(select(Record).where(Record.owner == owner, Record.kind == 'user').with_for_update())
    row = db.get(Record, 'long-memory:' + owner, with_for_update=True)
    data = memory_data(row)
    if expected_version is not None and data['version'] != expected_version:
        raise HTTPException(409, '个人记忆已有更新，请重新发送以使用最新情况')
    entries, forgotten = dict(active_entries(data, now)), dict(data['forgotten'])
    if control == 'clear':
        forgotten.update({key: item['quote'] for key, item in data['entries'].items()})
        entries.clear()
    deleted = control == 'clear'
    for item in changes:
        if item.action == 'delete':
            keys = [key for key in entries if key == item.key or key.startswith(item.key + '__')]
            for key in keys:
                forgotten[key] = entries.pop(key)['quote']
            deleted = deleted or bool(keys)
        elif item.quote not in forgotten.values() or '重新记住' in text:
            key = item.key.split('__')[0]
            if item.scope != 'stable':
                key += '__' + item.scope
            if key not in entries and len(entries) >= 12:
                continue
            entries[key] = {'category': item.category, 'quote': item.quote, 'scope': item.scope,
                                 'expires_at': expiry(item.scope, now), 'source_plan_id': plan_id,
                                 'updated_at': now.isoformat()}
            forgotten.pop(key, None)
    if deleted:
        clear_old_summaries(db, owner)
    data = {'version': data['version'] + 1, 'entries': entries, 'forgotten': forgotten, 'updated_at': now.isoformat()}
    if row:
        row.data = data
    else:
        db.add(Record(id='long-memory:' + owner, owner=owner, kind='long-memory', data=data))
    return deleted

def turn_memory_update(db, owner, updates, text, plan_id, version, control):
    before = memory_data(db.get(Record, 'long-memory:' + owner))
    deleted = apply_memory_updates(db, owner, updates, text, plan_id,
                                   expected_version=version, control=control)
    db.flush()
    after = memory_data(db.get(Record, 'long-memory:' + owner))
    metadata = {'memory_before': before, 'memory_version': after['version']} if after['version'] != before['version'] else {}
    return deleted, metadata

def undo_turn_memory(db, owner, turn):
    if 'memory_before' not in turn:
        return
    row = db.get(Record, 'long-memory:' + owner, with_for_update=True)
    if row is None or row.data['version'] != turn['memory_version']:
        raise HTTPException(409, '其他对话已更新个人记忆，请通过对话纠正，避免覆盖新情况')
    row.data = {**turn['memory_before'], 'version': row.data['version'] + 1}

def filter_forgotten(owner, value):
    data = read_preferences(owner)
    active = active_entries(data)
    expired = [item['quote'] for key, item in data['entries'].items() if key not in active]
    quotes = (*data['forgotten'].values(), *expired)
    def clean(item):
        if isinstance(item, str):
            for quote in quotes:
                item = item.replace(quote, '[已忘记的个人信息]')
            return item
        if isinstance(item, list):
            return [clean(part) for part in item]
        if isinstance(item, dict):
            return {key: (part if key in ('本轮消息', '用户长期偏好') else
                          '' if key == '用户长期情况摘要' and expired else clean(part)) for key, part in item.items()}
        return item
    return clean(value)
