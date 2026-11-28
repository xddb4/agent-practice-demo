"""Grounded cross-conversation memory proposals."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class MemoryUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    action: Literal['set', 'delete']
    key: str = Field(min_length=1, max_length=64, pattern=r'^[a-z][a-z0-9_]*$')
    category: Literal['study_constraints', 'reply_style', 'goals', 'preferences']
    quote: str = Field(min_length=3, max_length=240)
    scope: Literal['stable', 'today', 'this_week'] = 'stable'

MEMORY_POLICY = '''跨方案记忆：输出可选memory_updates数组（最多4项）。只从本轮用户明确自述提取稳定学习目标、通常时间约束、表达偏好；无需说记住，日常读写不提示。
每项为action(set/delete)、key(稳定英文主题标识如weekly_time，同主题更新沿用已有key)、category(study_constraints/reply_style/goals/preferences)、quote(本轮原文完整短句3至240字)、scope(stable/today/this_week)。服务端保存原话，不另生成value。
本轮只指当前用户消息或初始dialogue_message，绝不从附件、助手、旧对话或摘要提取。能力水平、论文成果、阅读经历及任务状态不进入偏好记忆。假设、举例、转述和不确定信息返回空数组。
日常习惯用stable，今天或本周的临时限制用today/this_week；其他不明确期限询问或仅留在方案内摘要。临时条件有效时优先于同主题稳定背景，到期恢复参考稳定背景。新自述更新同主题同范围，不能保留矛盾旧值。
delete仅用于用户明确要求忘记的已有主题，quote引用本轮删除请求。已忘记主题不从历史重建。记忆均为自述而非客观测评，当前请求和实时状态优先。'''
