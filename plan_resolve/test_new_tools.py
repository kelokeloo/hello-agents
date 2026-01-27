"""
测试新的分析工具

验证 CompareTool, ScoreTool, AnalyzeTool 是否正常工作。
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from plan_resolve.tools import CompareTool, ScoreTool, AnalyzeTool
from utils.model.model import HelloAgentsLLM


def test_compare_tool():
    """测试对比工具"""
    print("=" * 60)
    print("测试 CompareTool")
    print("=" * 60)

    llm = HelloAgentsLLM()
    tool = CompareTool(llm=llm)

    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print(f"参数定义: {tool.parameters}")
    print()

    # 模拟测试
    print("执行对比（模拟）...")
    print("注意：实际执行需要前面步骤的上下文\n")


def test_score_tool():
    """测试评分工具"""
    print("=" * 60)
    print("测试 ScoreTool")
    print("=" * 60)

    llm = HelloAgentsLLM()
    tool = ScoreTool(llm=llm)

    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print(f"参数定义: {tool.parameters}")
    print()

    # 模拟测试
    print("执行评分（模拟）...")
    print("注意：实际执行需要前面步骤的上下文\n")


def test_analyze_tool():
    """测试分析工具"""
    print("=" * 60)
    print("测试 AnalyzeTool")
    print("=" * 60)

    llm = HelloAgentsLLM()
    tool = AnalyzeTool(llm=llm)

    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print(f"参数定义: {tool.parameters}")
    print()

    # 模拟测试
    print("执行分析（模拟）...")
    print("注意：实际执行需要前面步骤的上下文\n")


def main():
    """运行所有测试"""
    print("\n🧪 测试新的分析工具\n")

    test_compare_tool()
    test_score_tool()
    test_analyze_tool()

    print("=" * 60)
    print("✅ 所有工具初始化成功！")
    print("=" * 60)
    print("\n💡 提示：")
    print("1. 这些工具需要与搜索工具配合使用")
    print("2. 执行时会自动收集前面步骤的结果作为上下文")
    print("3. 可以运行 quick_start.py 或 basic_usage.py 测试完整流程")


if __name__ == '__main__':
    main()
