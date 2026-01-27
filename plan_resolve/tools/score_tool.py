"""
评分工具

对事物进行综合评分。
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from reAct.tools.base import BaseTool


class ScoreTool(BaseTool):
    """
    评分工具 - 对事物进行综合评分
    """

    name = "score"
    description = "对前面收集的信息进行综合评分，给出量化评分结果"
    parameters = {
        "criteria": {
            "type": "list",
            "description": "评分标准列表，如：['价格', '性能', '性价比', '用户体验']",
            "required": True
        },
        "scale": {
            "type": "int",
            "description": "评分量表（默认10分制）",
            "required": False
        }
    }

    def __init__(self, llm=None):
        """
        初始化评分工具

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
        执行评分

        参数:
            criteria: 评分标准列表
            scale: 评分量表（可选）

        返回:
            str: 评分结果
        """
        criteria = kwargs.get('criteria', [])
        scale = kwargs.get('scale', 10)

        if not criteria:
            return "错误：未指定评分标准"

        # 构建评分提示词
        prompt = f"""请对前面步骤收集到的信息进行综合评分。

评分标准：{', '.join(criteria)}
评分量表：{scale}分制

请提供：
1. 每个标准的评分（1-{scale}分）
2. 评分理由
3. 总分或加权总分
4. 综合评价和建议

注意：
- 请基于前面步骤的搜索结果进行评分，不要编造信息
- 评分要客观、公正
- 如果某些信息缺失，请说明
"""

        try:
            result = self.llm.chat(
                user_message=prompt,
                system_message="你是一个专业的评估助手，擅长对产品、服务或方案进行综合评分。",
                temperature=0,
                stream=False,
                verbose=False
            )

            return result or "评分完成，但未生成具体结果。"

        except Exception as e:
            return f"评分失败：{str(e)}"


# --- 测试代码 ---
if __name__ == '__main__':
    tool = ScoreTool()
    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print(f"参数定义: {tool.parameters}")

    # 测试执行
    print("\n=== 测试评分工具 ===")
    result = tool.execute(
        criteria=['价格', '性能', '性价比', '用户体验'],
        scale=10
    )
    print(result)
