"""
Plan-and-Resolve Agent 数据结构定义

定义了执行计划、步骤和结果的数据模型。
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class StepStatus(Enum):
    """步骤执行状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class PlanStep(BaseModel):
    """计划的单个步骤"""
    step_id: int = Field(..., description="步骤编号")
    thought: str = Field(..., description="步骤的思考过程")
    tool_name: str = Field(..., description="要使用的工具名称")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="工具参数")
    depends_on: List[int] = Field(default_factory=list, description="依赖的步骤ID列表")
    status: StepStatus = Field(default=StepStatus.PENDING, description="执行状态")
    result: Optional[str] = Field(default=None, description="执行结果")
    error: Optional[str] = Field(default=None, description="错误信息")

    class Config:
        use_enum_values = True


class ExecutionPlan(BaseModel):
    """完整的执行计划"""
    objective: str = Field(..., description="计划目标")
    steps: List[PlanStep] = Field(..., description="执行步骤列表")
    final_answer_template: Optional[str] = Field(
        default=None,
        description="最终答案模板(可选)"
    )

    def get_pending_steps(self) -> List[PlanStep]:
        """获取待执行的步骤"""
        return [s for s in self.steps if s.status == StepStatus.PENDING]

    def get_step_by_id(self, step_id: int) -> Optional[PlanStep]:
        """根据ID获取步骤"""
        for step in self.steps:
            if step.step_id == step_id:
                return step
        return None

    def can_execute_step(self, step: PlanStep) -> bool:
        """检查步骤是否可以执行(所有依赖都已完成)"""
        for dep_id in step.depends_on:
            dep_step = self.get_step_by_id(dep_id)
            if not dep_step or dep_step.status != StepStatus.COMPLETED:
                return False
        return True


class ExecutionResult(BaseModel):
    """执行结果"""
    success: bool = Field(..., description="是否成功")
    plan: ExecutionPlan = Field(..., description="执行的计划")
    final_answer: Optional[str] = Field(default=None, description="最终答案")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    total_steps: int = Field(..., description="总步骤数")
    completed_steps: int = Field(default=0, description="已完成步骤数")
    failed_steps: int = Field(default=0, description="失败步骤数")


# --- 测试代码 ---
if __name__ == '__main__':
    # 测试 PlanStep
    print("=== 测试 PlanStep ===")
    step = PlanStep(
        step_id=1,
        thought="需要搜索华为最新款手机的信息",
        tool_name="search",
        parameters={"query": "华为最新款手机价格"},
        depends_on=[]
    )
    print(f"步骤: {step.step_id}")
    print(f"思考: {step.thought}")
    print(f"工具: {step.tool_name}")
    print(f"参数: {step.parameters}")
    print(f"状态: {step.status}")

    # 测试 ExecutionPlan
    print("\n=== 测试 ExecutionPlan ===")
    plan = ExecutionPlan(
        objective="查询华为最新款手机价格",
        steps=[step]
    )
    print(f"目标: {plan.objective}")
    print(f"步骤数: {len(plan.steps)}")
    print(f"可执行步骤1: {plan.can_execute_step(step)}")

    # 测试 ExecutionResult
    print("\n=== 测试 ExecutionResult ===")
    result = ExecutionResult(
        success=True,
        plan=plan,
        final_answer="华为最新款手机是 Mate 70 Pro，价格为 6999 元起。",
        total_steps=1,
        completed_steps=1,
        failed_steps=0
    )
    print(f"执行成功: {result.success}")
    print(f"最终答案: {result.final_answer}")
    print(f"完成步骤: {result.completed_steps}/{result.total_steps}")
