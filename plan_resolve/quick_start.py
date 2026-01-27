"""
Plan-and-Resolve Agent 快速开始脚本

这是一个简化的快速开始示例，让你快速体验 Plan-and-Resolve Agent 的功能。
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from plan_resolve import PlanAgent
from utils.model.model import HelloAgentsLLM
from reAct.tools.search_tool.tool import SearchTool
from plan_resolve.tools import CompareTool, ScoreTool, AnalyzeTool


def quick_start():
    """快速开始示例"""
    print("=" * 70)
    print("🚀 Plan-and-Resolve Agent 快速开始".center(70))
    print("=" * 70)

    # 初始化
    llm = HelloAgentsLLM()
    tools = [
        SearchTool(),
        CompareTool(llm=llm),
        ScoreTool(llm=llm),
        AnalyzeTool(llm=llm)
    ]
    agent = PlanAgent(llm=llm, tools=tools, verbose=True)

    # 示例问题列表
    examples = [
        "华为最新款手机多少钱？",
        "今天北京天气怎么样？",
        "比较一下 ChatGPT 和 Claude 的区别",
    ]

    print("\n📝 示例问题:")
    for i, q in enumerate(examples, 1):
        print(f"  {i}. {q}")

    print("\n" + "-" * 70)

    # 让用户选择或输入自定义问题
    choice = input("\n请选择示例问题（输入数字）或输入自定义问题: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(examples):
        user_query = examples[int(choice) - 1]
    else:
        user_query = choice

    print(f"\n❓ 用户问题: {user_query}")
    print("=" * 70)

    # 执行任务
    answer = agent.run(user_query)

    # 输出结果
    print("\n" + "=" * 70)
    print("📋 最终答案:")
    print("=" * 70)
    print(answer)
    print("=" * 70)


if __name__ == '__main__':
    try:
        quick_start()
    except KeyboardInterrupt:
        print("\n\n👋 程序被用户中断")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        print("\n提示: 请确保已配置 .env 文件中的环境变量（ZAI_API_KEY, ZAI_BASE_URL）")
        import traceback
        traceback.print_exc()
