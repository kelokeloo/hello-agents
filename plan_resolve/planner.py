"""
计划生成器模块

使用 LLM 生成结构化的执行计划。
"""

from typing import List
from .schemas import ExecutionPlan
from .parser import PlanParser
from .prompt import PlannerPromptTemplate


class Planner:
    """
    计划生成器 - 使用 LLM 生成结构化的执行计划
    """

    def __init__(self, llm, tools: List['BaseTool'], verbose: bool = True):
        """
        初始化 Planner

        参数:
            llm: HelloAgentsLLM 实例
            tools: 可用工具列表
            verbose: 是否打印详细信息
        """
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}
        self.parser = PlanParser()
        self.verbose = verbose
        self.prompt_template = PlannerPromptTemplate(tools)

    def generate_plan(self, objective: str, max_retries: int = 3) -> ExecutionPlan:
        """
        生成执行计划

        参数:
            objective: 用户的目标/问题
            max_retries: 最大重试次数

        返回:
            ExecutionPlan: 执行计划

        异常:
            ValueError: 如果生成计划失败
        """
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"🎯 目标: {objective}")
            print(f"{'='*60}\n")
            print("📋 正在生成执行计划...")

        # 构建提示词
        system_prompt = self.prompt_template.build_system_prompt()
        user_prompt = self.prompt_template.build_user_prompt(objective)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        # 尝试生成计划(带重试)
        for attempt in range(1, max_retries + 1):
            if self.verbose and attempt > 1:
                print(f"\n🔄 第 {attempt} 次尝试生成计划...")

            # 调用 LLM
            llm_output = self.llm.think(
                messages=messages,
                temperature=0,
                stream=True,
                verbose=self.verbose
            )

            if not llm_output:
                continue

            # 解析计划
            plan, error = self.parser.parse_plan(llm_output, objective)

            if plan:
                if self.verbose:
                    print(f"\n✅ 计划生成成功！共 {len(plan.steps)} 个步骤\n")
                    self._print_plan_summary(plan)
                return plan
            else:
                if self.verbose:
                    print(f"\n⚠️  计划解析失败: {error}")

                # 如果不是最后一次尝试，添加错误信息到提示词重试
                if attempt < max_retries:
                    messages.append({
                        "role": "assistant",
                        "content": llm_output
                    })
                    messages.append({
                        "role": "user",
                        "content": f"你的计划格式有误: {error}\n请重新生成符合要求的 JSON 格式计划。"
                    })

        # 所有尝试都失败
        raise ValueError(f"无法生成有效的执行计划(已尝试 {max_retries} 次)")

    def _print_plan_summary(self, plan: ExecutionPlan):
        """打印计划摘要"""
        print(f"📝 执行计划概览:")
        print(f"   总步骤数: {len(plan.steps)}")

        for step in plan.steps:
            deps = f" (依赖: {step.depends_on})" if step.depends_on else ""
            params = f" 参数: {step.parameters}" if step.parameters else ""
            print(f"   步骤 {step.step_id}: {step.tool_name}{deps}")
            print(f"      思考: {step.thought[:80]}...{params}")

        print()
