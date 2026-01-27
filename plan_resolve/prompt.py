"""
Planner 提示词模板管理模块

负责生成规划阶段的系统提示词。
"""

from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from ..reAct.tools.base import BaseTool


class PlannerPromptTemplate:
    """
    Planner 的提示词模板管理器
    """

    def __init__(self, tools: List['BaseTool']):
        """
        初始化提示词模板

        参数:
            tools: 可用工具列表
        """
        self.tools = tools

    def build_system_prompt(self) -> str:
        """
        构建系统提示词

        返回:
            str: 完整的系统提示词
        """
        prompt_parts = [
            "# 角色定义",
            "你是一个专业的任务规划专家。你的职责是分析用户的目标，并生成详细、可执行的步骤计划。",
            "",
            "# 工作模式",
            "你需要生成一个结构化的 JSON 格式执行计划，包含以下内容:",
            "",
            "```json",
            "{",
            '  "steps": [',
            "    {",
            '      "step_id": 1,',
            '      "thought": "这一步的思考过程，说明为什么要执行这个操作",',
            '      "tool_name": "工具名称",',
            '      "parameters": {"参数名": "参数值"},',
            '      "depends_on": []',
            "    }",
            "  ]",
            "}",
            "```",
            "",
            "# 字段说明:",
            "- step_id: 步骤编号(从1开始，递增)",
            "- thought: 这一步的思考过程，解释为什么需要这个操作",
            "- tool_name: 要使用的工具名称(必须从可用工具中选择)",
            "- parameters: 工具所需的参数(可选，无参数时省略)",
            "- depends_on: 依赖的步骤ID列表(可选，无依赖时为空数组)",
            "",
            "# 工作流程:",
            "1. Planning: 生成执行计划",
            "2. Execution: 按计划执行每个步骤",
            "3. Resolution: 汇总所有步骤结果，生成最终答案",
            "",
            "# 规划原则:",
            "1. 将复杂任务分解为3-8个清晰的步骤",
            "2. 步骤类型包括：数据收集(search) → 数据分析(compare/analyze) → 结果评分(score)",
            "3. 步骤之间要逻辑清晰、循序渐进",
            "4. 如果步骤B依赖步骤A的结果，必须设置 depends_on: [A的step_id]",
            "5. 对于对比、评分任务，应该明确规划对比步骤和评分步骤",
            "",
        ]

        # 添加可用工具
        if self.tools:
            prompt_parts.extend([
                "# 可用工具:",
                ""
            ])
            for tool in self.tools:
                tool_desc = tool.to_prompt_string()
                prompt_parts.append(f"- {tool_desc}")
            prompt_parts.append("")

        # 添加示例
        prompt_parts.extend([
            "# 示例:",
            "",
            "用户问题: 华为最新款手机多少钱？",
            "",
            "```json",
            "{",
            '  "steps": [',
            "    {",
            '      "step_id": 1,',
            '      "thought": "需要搜索华为最新款手机的信息，获取价格数据",',
            '      "tool_name": "search",',
            '      "parameters": {"query": "华为最新款手机价格"}',
            "    }",
            "  ]",
            "}",
            "```",
            "",
            "用户问题: 比较华为和苹果最新款手机的价格，并进行评分",
            "",
            "```json",
            "{",
            '  "steps": [',
            "    {",
            '      "step_id": 1,',
            '      "thought": "首先搜索华为最新款手机的价格信息",',
            '      "tool_name": "search",',
            '      "parameters": {"query": "华为最新款手机价格"}',
            "    },",
            "    {",
            '      "step_id": 2,',
            '      "thought": "然后搜索苹果最新款手机的价格信息",',
            '      "tool_name": "search",',
            '      "parameters": {"query": "苹果最新款手机价格"}',
            "    },",
            "    {",
            '      "step_id": 3,',
            '      "thought": "对比两款手机的价格差异，给出性价比分析",',
            '      "tool_name": "compare",',
            '      "parameters": {"aspects": ["价格", "性价比"]},',
            '      "depends_on": [1, 2]',
            "    },",
            "    {",
            '      "step_id": 4,',
            '      "thought": "基于对比结果，对两款手机进行综合评分",',
            '      "tool_name": "score",',
            '      "parameters": {"criteria": ["价格", "性能", "性价比"]},',
            '      "depends_on": [3]',
            "    }",
            "  ]",
            "}",
            "```",
            "",
            "# 注意事项:",
            "- 只输出 JSON 格式的计划，不要包含其他文字说明",
            "- 确保工具名称拼写正确",
            "- 确保参数符合工具的要求",
            "- 计划要简洁高效，避免不必要的步骤",
            "- 所有步骤的 depends_on 都应该是已存在的 step_id",
        ])

        return "\n".join(prompt_parts)

    def build_user_prompt(self, objective: str) -> str:
        """
        构建用户提示词

        参数:
            objective: 用户的目标/问题

        返回:
            str: 完整的用户提示词
        """
        return f"请为以下目标生成执行计划:\n\n{objective}"


# --- 测试代码 ---
if __name__ == '__main__':
    # 模拟工具类
    class MockTool:
        def __init__(self, name, description, params):
            self.name = name
            self.description = description
            self.parameters = params

        def to_prompt_string(self):
            param_strs = []
            for param_name, param_info in self.parameters.items():
                param_type = param_info.get('type', 'string')
                param_desc = param_info.get('description', '')
                required = param_info.get('required', False)
                required_tag = " (必需)" if required else " (可选)"
                param_strs.append(f"{param_name}: {param_type}{required_tag} - {param_desc}")

            if param_strs:
                params_text = ", ".join(param_strs)
                return f"`{self.name}({params_text})`: {self.description}"
            else:
                return f"`{self.name}()`: {self.description}"

    # 创建模拟工具
    search_tool = MockTool(
        name="search",
        description="在互联网上搜索信息",
        parameters={
            "query": {
                "type": "string",
                "description": "搜索查询词",
                "required": True
            }
        }
    )

    calculator_tool = MockTool(
        name="calculator",
        description="执行数学计算",
        parameters={
            "expression": {
                "type": "string",
                "description": "数学表达式",
                "required": True
            }
        }
    )

    # 测试提示词生成
    print("=== 测试系统提示词生成 ===\n")
    prompt_template = PlannerPromptTemplate(tools=[search_tool, calculator_tool])
    system_prompt = prompt_template.build_system_prompt()

    print(system_prompt)
    print("\n" + "=" * 60)
    print(f"提示词长度: {len(system_prompt)} 字符")

    print("\n=== 测试用户提示词生成 ===\n")
    user_prompt = prompt_template.build_user_prompt("华为最新款手机多少钱？")
    print(user_prompt)
