"""
Plan-and-Resolve Agent 主协调器

协调 Planner 和 Executor，实现完整的 Plan-and-Resolve 流程。
"""

from typing import List
from .planner import Planner
from .executor import Executor
from .memory import PlanMemory


class PlanAgent:
    """
    Plan-and-Resolve Agent

    核心流程:
    1. Planning: LLM 一次性生成完整的执行计划
    2. Execution: 按顺序执行计划中的每个步骤
    3. Resolution: 汇总所有步骤的结果，生成最终答案
    """

    def __init__(
        self,
        llm,
        tools: List['BaseTool'],
        max_planning_retries: int = 3,
        verbose: bool = True
    ):
        """
        初始化 PlanAgent

        参数:
            llm: LLM 客户端实例
            tools: 可用工具列表
            max_planning_retries: 计划生成的最大重试次数
            verbose: 是否打印详细信息
        """
        self.llm = llm
        self.tools = tools
        self.max_planning_retries = max_planning_retries
        self.verbose = verbose

        # 初始化组件
        # 对于分析工具，传递 LLM 实例
        for tool in tools:
            if hasattr(tool, 'llm') and tool.llm is None:
                tool.llm = llm

        self.planner = Planner(llm, tools, verbose)
        self.executor = Executor({tool.name: tool for tool in tools}, llm, verbose)
        self.memory = PlanMemory()

        if self.verbose:
            print(f"✅ Plan-and-Resolve Agent 初始化完成")
            print(f"📦 已加载 {len(tools)} 个工具: {[t.name for t in tools]}")
            print(f"🔄 最大规划重试次数: {max_planning_retries}")
            print("=" * 60)

    def run(self, user_query: str) -> str:
        """
        执行完整的 Plan-and-Resolve 流程

        参数:
            user_query: 用户的问题或任务

        返回:
            str: 最终答案
        """
        try:
            # 1. Planning - 生成执行计划
            plan = self.planner.generate_plan(
                objective=user_query,
                max_retries=self.max_planning_retries
            )

            # 保存计划到历史
            self.memory.add_plan(plan)

            # 2. Execution - 执行计划
            result = self.executor.execute_plan(plan)

            # 3. Resolution - 返回最终答案
            if result.success:
                return result.final_answer
            else:
                # 部分失败的情况
                if result.final_answer:
                    return result.final_answer
                else:
                    return f"执行过程中有 {result.failed_steps} 个步骤失败，无法生成完整答案。"

        except ValueError as e:
            error_msg = f"计划生成失败: {str(e)}"
            if self.verbose:
                print(f"\n❌ {error_msg}")
            return error_msg

        except Exception as e:
            error_msg = f"执行过程中发生错误: {str(e)}"
            if self.verbose:
                print(f"\n❌ {error_msg}")
            return error_msg

    def reset(self):
        """重置 agent 状态"""
        self.memory.clear()
        if self.verbose:
            print("🔄 Agent 状态已重置")

    def __repr__(self) -> str:
        return (
            f"<PlanAgent("
            f"tools={[t.name for t in self.tools]}, "
            f"max_planning_retries={self.max_planning_retries}, "
            f"verbose={self.verbose}"
            f")>"
        )
