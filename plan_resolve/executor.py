"""
计划执行器模块

按顺序执行计划中的每个步骤。
"""

from typing import Dict, List
from .schemas import ExecutionPlan, PlanStep, StepStatus, ExecutionResult


class Executor:
    """
    计划执行器 - 按顺序执行计划中的每个步骤
    """

    def __init__(
        self,
        tools: Dict[str, 'BaseTool'],
        llm,
        verbose: bool = True
    ):
        """
        初始化 Executor

        参数:
            tools: 可用工具字典 {tool_name: tool_instance}
            llm: LLM 实例（用于生成最终答案）
            verbose: 是否打印详细信息
        """
        self.tools = tools
        self.llm = llm
        self.verbose = verbose

    def execute_plan(self, plan: ExecutionPlan) -> ExecutionResult:
        """
        执行完整的计划

        参数:
            plan: 要执行的计划

        返回:
            ExecutionResult: 执行结果
        """
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"🚀 开始执行计划")
            print(f"{'='*60}\n")

        completed_count = 0
        failed_count = 0

        # 按顺序执行每个步骤
        for step in plan.steps:
            # 检查是否可以执行(依赖是否满足)
            if not plan.can_execute_step(step):
                if self.verbose:
                    print(f"⏭️  步骤 {step.step_id}: 依赖未满足，跳过")
                step.status = StepStatus.SKIPPED
                continue

            # 执行步骤
            success, result = self._execute_step(step, plan)

            if success:
                step.status = StepStatus.COMPLETED
                step.result = result
                completed_count += 1

                if self.verbose:
                    print(f"✅ 步骤 {step.step_id} 执行成功\n")
            else:
                step.status = StepStatus.FAILED
                step.error = result
                failed_count += 1

                if self.verbose:
                    print(f"❌ 步骤 {step.step_id} 执行失败: {result}\n")

                # 继续执行后续步骤
                continue

        # 生成最终答案
        final_answer = self._generate_final_answer(plan)

        # 构建结果
        result = ExecutionResult(
            success=failed_count == 0,
            plan=plan,
            final_answer=final_answer,
            total_steps=len(plan.steps),
            completed_steps=completed_count,
            failed_steps=failed_count
        )

        if self.verbose:
            print(f"{'='*60}")
            print(f"📊 执行完成:")
            print(f"   总步骤: {result.total_steps}")
            print(f"   成功: {result.completed_steps}")
            print(f"   失败: {result.failed_steps}")
            print(f"{'='*60}\n")

        return result

    def _execute_step(self, step: PlanStep, plan: ExecutionPlan) -> tuple[bool, str]:
        """
        执行单个步骤

        返回:
            tuple[bool, str]: (是否成功, 结果/错误信息)
        """
        if self.verbose:
            print(f"🔧 步骤 {step.step_id}: {step.tool_name}")
            print(f"   💭 思考: {step.thought}")
            if step.parameters:
                print(f"   📥 参数: {step.parameters}")

        # 检查工具是否存在
        if step.tool_name not in self.tools:
            return False, f"未知工具: {step.tool_name}"

        # 准备执行参数
        exec_params = step.parameters.copy()

        # 对于分析类工具，自动附加前面步骤的结果作为上下文
        if step.tool_name in ['compare', 'score', 'analyze']:
            context = self._collect_context(plan, step)
            if context and 'context' not in exec_params:
                exec_params['context'] = context
                if self.verbose:
                    print(f"   📎 上下文: 已附加 {len(step.depends_on)} 个步骤的结果")

        # 执行工具
        try:
            tool = self.tools[step.tool_name]
            result = tool.execute(**exec_params)

            if self.verbose:
                print(f"   📤 结果: {result[:200]}..." if len(result) > 200 else f"   📤 结果: {result}")

            return True, result

        except Exception as e:
            return False, f"工具执行异常: {str(e)}"

    def _collect_context(self, plan: ExecutionPlan, step: PlanStep) -> str:
        """
        收集步骤依赖的前置步骤的结果

        参数:
            plan: 执行计划
            step: 当前步骤

        返回:
            str: 拼接的上下文信息
        """
        if not step.depends_on:
            return ""

        context_parts = []
        for dep_id in step.depends_on:
            dep_step = plan.get_step_by_id(dep_id)
            if dep_step and dep_step.result:
                context_parts.append(f"步骤 {dep_id} ({dep_step.tool_name}):\n{dep_step.result}")

        return "\n\n".join(context_parts)

    def _generate_final_answer(self, plan: ExecutionPlan) -> str:
        """
        根据所有步骤的结果生成最终答案
        """
        # 收集所有成功步骤的结果
        results = []
        for step in plan.steps:
            if step.status == StepStatus.COMPLETED and step.result:
                results.append(f"步骤 {step.step_id}: {step.result}")

        if not results:
            return "抱歉，所有步骤执行失败，无法生成答案。"

        # 使用 LLM 生成最终答案
        if self.verbose:
            print(f"\n📝 正在综合 {len(results)} 个步骤的结果...")

        return self._synthesize_answer(plan, results)

    def _synthesize_answer(self, plan: ExecutionPlan, results: List[str]) -> str:
        """
        使用 LLM 综合所有步骤的结果，生成最终答案
        """
        # 构建综合提示词
        prompt = f"""# 目标
{plan.objective}

# 执行步骤及结果
{chr(10).join(results)}

# 任务
请基于以上所有步骤的执行结果，为用户提供一个完整、准确、友好的最终答案。

要求:
1. 综合所有相关信息
2. 简洁明了地回答用户的原始问题
3. 如果某些步骤失败，说明情况
4. 使用友好的语气
"""

        answer = self.llm.chat(
            user_message=prompt,
            system_message="你是一个专业助手，负责汇总执行结果并提供最终答案。",
            temperature=0,
            stream=False,
            verbose=False
        )

        return answer or "\n".join(results)
