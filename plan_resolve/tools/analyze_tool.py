"""
分析工具

对数据进行深入分析。
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from reAct.tools.base import BaseTool


class AnalyzeTool(BaseTool):
    """
    分析工具 - 对数据进行深入分析
    """

    name = "analyze"
    description = "对前面步骤收集的信息进行深入分析，提取关键洞察"
    parameters = {
        "focus": {
            "type": "string",
            "description": "分析重点，如：'市场趋势'、'技术优势'、'用户评价'等",
            "required": True
        },
        "depth": {
            "type": "string",
            "description": "分析深度：'简要'、'详细'、'深度'（默认：详细）",
            "required": False
        }
    }

    def __init__(self, llm=None):
        """
        初始化分析工具

        参数:
            llm: LLM 实例（可选，如果不提供则使用默认）
        """
        super().__init__()
        if llm:
            self.llm = llm
        else:
            from utils.model.model import HelloAgentsLLM
            self.llm = HelloAgentsLLM()

    def execute(self, **kwargs) -> str:
        """
        执行分析

        参数:
            focus: 分析重点
            depth: 分析深度（可选）

        返回:
            str: 分析结果
        """
        focus = kwargs.get('focus', '')
        depth = kwargs.get('depth', '详细')

        if not focus:
            return "错误：未指定分析重点"

        # 构建分析提示词
        prompt = f"""请对前面步骤收集到的信息进行深入分析。

分析重点：{focus}
分析深度：{depth}

请提供：
1. 核心信息提取
2. 关键洞察和发现
3. 趋势或模式识别
4. 结论和建议

注意：
- 请基于前面步骤的搜索结果进行分析，不要编造信息
- 分析要深入、有洞察力
- 如果数据不足，请说明限制
"""

        try:
            result = self.llm.chat(
                user_message=prompt,
                system_message="你是一个专业的分析助手，擅长从大量信息中提取关键洞察并进行深入分析。",
                temperature=0,
                stream=False,
                verbose=False
            )

            return result or "分析完成，但未生成具体结果。"

        except Exception as e:
            return f"分析失败：{str(e)}"


# --- 测试代码 ---
if __name__ == '__main__':
    tool = AnalyzeTool()
    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print(f"参数定义: {tool.parameters}")

    # 测试执行
    print("\n=== 测试分析工具 ===")
    result = tool.execute(
        focus='技术优势和劣势',
        depth='深度'
    )
    print(result)
