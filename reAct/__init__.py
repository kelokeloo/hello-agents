"""
reAct Agent 模块

这是一个模块化、可扩展的 reAct（Reasoning + Acting）范式智能体实现。

核心组件:
- ReActAgent: 主 Agent 类
- BaseTool: 工具基类
- ReActParser: 输出解析器
- ConversationMemory: 对话历史管理
- PromptTemplate: 提示词模板
"""

from .agent import ReActAgent
from .parser import ReActParser
from .memory import ConversationMemory
from .prompt import PromptTemplate

__version__ = "1.0.0"

__all__ = [
    'ReActAgent',
    'ReActParser',
    'ConversationMemory',
    'PromptTemplate',
]
