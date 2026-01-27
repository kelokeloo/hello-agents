"""
Plan-and-Resolve Agent

一个基于规划-执行范式的智能 Agent 实现。

使用示例:
    from plan_resolve import PlanAgent
    from utils.model.model import HelloAgentsLLM
    from reAct.tools.search_tool.tool import SearchTool

    # 初始化
    llm = HelloAgentsLLM()
    tools = [SearchTool()]
    agent = PlanAgent(llm=llm, tools=tools, verbose=True)

    # 执行任务
    answer = agent.run("华为最新款手机多少钱？")
    print(answer)
"""

from .agent import PlanAgent
from .schemas import ExecutionPlan, PlanStep, ExecutionResult, StepStatus
from .planner import Planner
from .executor import Executor
from .memory import PlanMemory
from .parser import PlanParser
from .prompt import PlannerPromptTemplate

__all__ = [
    "PlanAgent",
    "ExecutionPlan",
    "PlanStep",
    "ExecutionResult",
    "StepStatus",
    "Planner",
    "Executor",
    "PlanMemory",
    "PlanParser",
    "PlannerPromptTemplate",
]

__version__ = "0.1.0"
