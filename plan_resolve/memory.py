"""
Plan 执行历史管理模块

管理执行过的计划和结果。
"""

from typing import List, Optional
from .schemas import ExecutionPlan


class PlanMemory:
    """
    Plan 执行历史管理器
    """

    def __init__(self, max_history: int = 10):
        """
        初始化记忆管理器

        参数:
            max_history: 最大保留的计划数量
        """
        self.plans: List[ExecutionPlan] = []
        self.max_history = max_history

    def add_plan(self, plan: ExecutionPlan):
        """添加一个计划"""
        self.plans.append(plan)
        self._trim_history()

    def get_latest_plan(self) -> Optional[ExecutionPlan]:
        """获取最新的计划"""
        return self.plans[-1] if self.plans else None

    def get_all_plans(self) -> List[ExecutionPlan]:
        """获取所有计划"""
        return self.plans.copy()

    def clear(self):
        """清空所有历史"""
        self.plans.clear()

    def _trim_history(self):
        """修剪历史记录"""
        if len(self.plans) > self.max_history:
            self.plans = self.plans[-self.max_history:]


# --- 测试代码 ---
if __name__ == '__main__':
    from .schemas import PlanStep, StepStatus

    print("=== 测试 PlanMemory ===\n")

    memory = PlanMemory(max_history=3)

    # 创建测试计划
    plan1 = ExecutionPlan(
        objective="测试目标1",
        steps=[
            PlanStep(
                step_id=1,
                thought="测试步骤1",
                tool_name="search",
                parameters={"query": "test"}
            )
        ]
    )

    plan2 = ExecutionPlan(
        objective="测试目标2",
        steps=[
            PlanStep(
                step_id=1,
                thought="测试步骤1",
                tool_name="search",
                parameters={"query": "test2"}
            )
        ]
    )

    # 添加计划
    print("添加计划1...")
    memory.add_plan(plan1)
    print(f"当前计划数: {len(memory.plans)}")

    print("\n添加计划2...")
    memory.add_plan(plan2)
    print(f"当前计划数: {len(memory.plans)}")

    # 获取最新计划
    print("\n获取最新计划:")
    latest = memory.get_latest_plan()
    if latest:
        print(f"最新计划目标: {latest.objective}")

    # 获取所有计划
    print("\n获取所有计划:")
    all_plans = memory.get_all_plans()
    for i, plan in enumerate(all_plans):
        print(f"计划 {i+1}: {plan.objective}")

    # 测试历史修剪
    print("\n=== 测试历史修剪（max_history=3）===")
    for i in range(3, 6):
        plan = ExecutionPlan(
            objective=f"测试目标{i}",
            steps=[
                PlanStep(
                    step_id=1,
                    thought=f"测试步骤{i}",
                    tool_name="search",
                    parameters={"query": f"test{i}"}
                )
            ]
        )
        memory.add_plan(plan)
        print(f"添加计划 {i}, 当前计划数: {len(memory.plans)}")

    print(f"\n最终保留的计划数: {len(memory.plans)}")
    print(f"计划列表: {[p.objective for p in memory.plans]}")
