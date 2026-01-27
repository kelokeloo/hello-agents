"""
计划解析器模块

负责解析 LLM 输出的 JSON 格式执行计划。
"""

import json
import re
from typing import Optional, Tuple
from .schemas import ExecutionPlan, PlanStep


class PlanParser:
    """
    计划解析器 - 解析 LLM 输出的 JSON 格式计划

    支持两种格式:
    1. 纯 JSON 格式
    2. Markdown 代码块包裹的 JSON
    """

    def parse_plan(self, llm_output: str, objective: str) -> Tuple[Optional[ExecutionPlan], str]:
        """
        解析 LLM 输出，生成执行计划

        参数:
            llm_output: LLM 的原始输出
            objective: 用户的目标/问题

        返回:
            Tuple[ExecutionPlan, str]: (解析的计划, 错误信息)
        """
        # 1. 提取 JSON
        json_str = self._extract_json(llm_output)
        if not json_str:
            return None, "无法从 LLM 输出中提取 JSON 格式的计划"

        # 2. 解析 JSON
        try:
            plan_dict = json.loads(json_str)
        except json.JSONDecodeError as e:
            return None, f"JSON 解析失败: {str(e)}"

        # 3. 验证结构
        is_valid, error = self._validate_plan_structure(plan_dict)
        if not is_valid:
            return None, f"计划结构验证失败: {error}"

        # 4. 构建 ExecutionPlan 对象
        try:
            plan = self._build_plan(plan_dict, objective)
            return plan, ""
        except Exception as e:
            return None, f"构建计划对象失败: {str(e)}"

    def _extract_json(self, text: str) -> Optional[str]:
        """
        从文本中提取 JSON

        支持格式:
        1. ```json ... ```
        2. ``` ... ```
        3. 纯 JSON
        """
        # 尝试提取 markdown 代码块
        patterns = [
            r'```json\s*([\s\S]*?)\s*```',  # ```json ... ```
            r'```\s*([\s\S]*?)\s*```',       # ``` ... ```
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()

        # 如果没有代码块，尝试直接解析整个文本
        text = text.strip()
        if text.startswith('{') and text.endswith('}'):
            return text

        return None

    def _validate_plan_structure(self, plan_dict: dict) -> Tuple[bool, str]:
        """
        验证计划的结构是否符合要求

        必需字段:
        - steps: list of step objects
        - 每个步骤必须有: step_id, thought, tool_name

        可选字段:
        - parameters: dict
        - depends_on: list of int
        - final_answer_template: str
        """
        if "steps" not in plan_dict:
            return False, "缺少 'steps' 字段"

        if not isinstance(plan_dict["steps"], list):
            return False, "'steps' 必须是列表"

        if len(plan_dict["steps"]) == 0:
            return False, "步骤列表不能为空"

        # 验证每个步骤
        for i, step in enumerate(plan_dict["steps"]):
            if not isinstance(step, dict):
                return False, f"步骤 {i} 必须是对象"

            if "step_id" not in step:
                return False, f"步骤 {i} 缺少 'step_id' 字段"

            if "thought" not in step:
                return False, f"步骤 {i} 缺少 'thought' 字段"

            if "tool_name" not in step:
                return False, f"步骤 {i} 缺少 'tool_name' 字段"

            # 验证 parameters
            if "parameters" in step and not isinstance(step["parameters"], dict):
                return False, f"步骤 {i} 的 'parameters' 必须是对象"

            # 验证 depends_on
            if "depends_on" in step:
                if not isinstance(step["depends_on"], list):
                    return False, f"步骤 {i} 的 'depends_on' 必须是列表"

                if not all(isinstance(d, int) for d in step["depends_on"]):
                    return False, f"步骤 {i} 的 'depends_on' 必须全是整数"

        return True, ""

    def _build_plan(self, plan_dict: dict, objective: str) -> ExecutionPlan:
        """
        根据解析的字典构建 ExecutionPlan 对象
        """
        steps = []
        for step_dict in plan_dict["steps"]:
            step = PlanStep(
                step_id=step_dict["step_id"],
                thought=step_dict["thought"],
                tool_name=step_dict["tool_name"],
                parameters=step_dict.get("parameters", {}),
                depends_on=step_dict.get("depends_on", [])
            )
            steps.append(step)

        return ExecutionPlan(
            objective=objective,
            steps=steps,
            final_answer_template=plan_dict.get("final_answer_template")
        )


# --- 测试代码 ---
if __name__ == '__main__':
    parser = PlanParser()

    # 测试用例 1: 纯 JSON 格式
    print("=== 测试用例 1: 纯 JSON 格式 ===")
    json_output1 = '''
{
  "steps": [
    {
      "step_id": 1,
      "thought": "需要搜索华为最新款手机的信息",
      "tool_name": "search",
      "parameters": {"query": "华为最新款手机价格"},
      "depends_on": []
    }
  ]
}
'''
    plan1, error1 = parser.parse_plan(json_output1, "查询华为手机价格")
    if plan1:
        print(f"✓ 解析成功")
        print(f"  目标: {plan1.objective}")
        print(f"  步骤数: {len(plan1.steps)}")
        print(f"  步骤1: {plan1.steps[0].tool_name}")
    else:
        print(f"✗ 解析失败: {error1}")

    # 测试用例 2: Markdown 代码块格式
    print("\n=== 测试用例 2: Markdown 代码块格式 ===")
    json_output2 = '''
```json
{
  "steps": [
    {
      "step_id": 1,
      "thought": "搜索华为手机价格",
      "tool_name": "search",
      "parameters": {"query": "华为手机"}
    },
    {
      "step_id": 2,
      "thought": "搜索苹果手机价格",
      "tool_name": "search",
      "parameters": {"query": "苹果手机"},
      "depends_on": []
    }
  ]
}
```
'''
    plan2, error2 = parser.parse_plan(json_output2, "比较手机价格")
    if plan2:
        print(f"✓ 解析成功")
        print(f"  目标: {plan2.objective}")
        print(f"  步骤数: {len(plan2.steps)}")
        for step in plan2.steps:
            print(f"  步骤{step.step_id}: {step.tool_name} - {step.thought}")
    else:
        print(f"✗ 解析失败: {error2}")

    # 测试用例 3: 错误格式
    print("\n=== 测试用例 3: 错误格式（缺少必需字段） ===")
    json_output3 = '''
{
  "steps": [
    {
      "step_id": 1,
      "tool_name": "search"
    }
  ]
}
'''
    plan3, error3 = parser.parse_plan(json_output3, "测试")
    if plan3:
        print(f"✓ 解析成功")
    else:
        print(f"✗ 解析失败（预期）: {error3}")

    # 测试用例 4: 无效 JSON
    print("\n=== 测试用例 4: 无效 JSON ===")
    json_output4 = '这不是一个有效的 JSON 格式'
    plan4, error4 = parser.parse_plan(json_output4, "测试")
    if plan4:
        print(f"✓ 解析成功")
    else:
        print(f"✗ 解析失败（预期）: {error4}")
