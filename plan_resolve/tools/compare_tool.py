"""
对比工具

用于对比两个或多个事物的差异。
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from reAct.tools.base import BaseTool


class CompareTool(BaseTool):
    """
    对比工具 - 对比两个或多个事物的差异
    """

    name = "compare"
    description = "对比两个或多个事物在指定方面的差异"
    parameters = {
        "aspects": {
            "type": "list",
            "description": "需要对比的方面列表，如：['价格', '性能', '性价比']",
            "required": True
        },
        "context": {
            "type": "string",
            "description": "额外的上下文信息（可选）",
            "required": False
        }
    }

    def __init__(self, llm=None):
        """
        初始化对比工具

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
        执行对比分析

        参数:
            aspects: 需要对比的方面列表
            context: 额外的上下文信息（可选）

        返回:
            str: 对比结果
        """
        aspects = kwargs.get('aspects', [])
        context = kwargs.get('context', '')

        if not aspects:
            return "错误：未指定对比方面"

        # 构建对比提示词
        prompt = f"""请对前面步骤收集到的信息进行对比分析。

对比方面：{', '.join(aspects)}
"""

        if context:
            prompt += f"\n额外信息：{context}\n"

        prompt += """
请提供：
1. 每个方面的详细对比
2. 优势和劣势分析
3. 总结性结论

注意：请基于前面步骤的搜索结果进行对比，不要编造信息。
"""

        try:
            result = self.llm.chat(
                user_message=prompt,
                system_message="你是一个专业的分析助手，擅长对比分析不同产品、服务或方案的差异。",
                temperature=0,
                stream=False,
                verbose=False
            )

            return result or "对比分析完成，但未生成具体结果。"

        except Exception as e:
            return f"对比分析失败：{str(e)}"


# --- 测试代码 ---
if __name__ == '__main__':
    tool = CompareTool()
    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print(f"参数定义: {tool.parameters}")

    # 测试执行
    print("\n=== 测试对比工具 ===")
    result = tool.execute(
        aspects=['价格', '性能', '性价比']
    )
    print(result)
