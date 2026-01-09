"""
提示词模板管理模块

负责生成和管理 reAct agent 的系统提示词。
"""

from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from .tools.base import BaseTool


class PromptTemplate:
    """
    提示词模板管理器，用于动态生成 reAct agent 的系统提示词。
    """
    
    def __init__(self, tools: List['BaseTool']):
        """
        初始化提示词模板。
        
        参数:
            tools: 可用工具列表
        """
        self.tools = tools
    
    def build_system_prompt(self) -> str:
        """
        构建完整的系统提示词，包含工具描述和工作规范。
        
        返回:
            str: 完整的系统提示词
        """
        # 1. 基础角色定义
        prompt_parts = [
            "你是一个智能助手。你的任务是通过思考（Thought）和行动（Action）来一步步解决用户的问题。",
            ""
        ]
        
        # 2. 工具列表
        if self.tools:
            prompt_parts.append("# 可用工具:")
            for tool in self.tools:
                tool_desc = tool.to_prompt_string()
                prompt_parts.append(f"- {tool_desc}")
            prompt_parts.append("")
        
        # 3. 工作模式说明
        prompt_parts.extend([
            "# 工作模式:",
            "你必须严格按照以下格式输出，每次只输出一对 Thought-Action：",
            "",
            "Thought: [这里是你的思考过程：分析当前情况、制定下一步计划、或反思上一步结果]",
            "Action: [这里是你要执行的具体动作，格式为 tool_name(param_name=\"param_value\")]",
            "",
            "**重要提示：**",
            "- 每次只输出一个 Thought 和一个 Action",
            "- 不要预测或输出 Observation，它会由系统自动提供",
            "- 不要输出多个 Thought-Action 对",
            ""
        ])
        
        # 4. 任务完成说明
        prompt_parts.extend([
            "# 任务完成:",
            "当你收集到足够的信息，能够完整回答用户的问题时，你必须使用 finish 函数来输出最终答案：",
            "",
            "Action: finish(answer=\"这里是你的完整答案\")",
            ""
        ])
        
        # 5. 示例（可选）
        prompt_parts.extend([
            "# 示例:",
            "",
            "用户: 华为最新款手机多少钱？",
            "",
            "Thought: 用户想知道华为最新款手机的价格。我需要先搜索华为最新款手机的信息。",
            "Action: search(query=\"华为最新款手机价格\")",
            "",
            "Observation: 华为 Mate 70 Pro 是目前的最新款，售价 6999 元起...",
            "",
            "Thought: 我已经获取到华为最新款手机的价格信息，现在可以回答用户的问题了。",
            "Action: finish(answer=\"华为最新款手机是 Mate 70 Pro，价格为 6999 元起。\")",
            "",
            "---",
            "",
            "现在，请开始回答用户的问题！"
        ])
        
        return "\n".join(prompt_parts)
    
    def format_history(self, history: List[str]) -> str:
        """
        格式化对话历史。
        
        参数:
            history: 历史记录列表
            
        返回:
            str: 格式化后的历史记录
        """
        return "\n\n".join(history)
    
    def build_user_prompt(self, history_text: str) -> str:
        """
        构建用户提示词（包含历史记录）。
        
        参数:
            history_text: 格式化的历史记录
            
        返回:
            str: 完整的用户提示词
        """
        return history_text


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
                param_strs.append(f"{param_name}: {param_type} - {param_desc}")
            
            params_text = ", ".join(param_strs)
            return f"{self.name}({params_text}): {self.description}"
    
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
    print("--- 测试系统提示词生成 ---\n")
    prompt_template = PromptTemplate(tools=[search_tool, calculator_tool])
    system_prompt = prompt_template.build_system_prompt()
    
    print(system_prompt)
    print("\n" + "=" * 60)
    print(f"提示词长度: {len(system_prompt)} 字符")
