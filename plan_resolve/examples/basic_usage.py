"""
Plan-and-Resolve Agent 基础使用示例

演示如何使用 Plan-and-Resolve Agent 执行任务。
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from plan_resolve import PlanAgent
from utils.model.model import HelloAgentsLLM

# 导入 reAct 的搜索工具
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../reAct')))
from tools.search_tool.tool import SearchTool

# 导入分析工具
from plan_resolve.tools import CompareTool, ScoreTool, AnalyzeTool


def main():
    """主函数"""
    print("=" * 60)
    print("Plan-and-Resolve Agent 基础使用示例")
    print("=" * 60)

    # 1. 初始化 LLM
    print("\n📌 步骤 1: 初始化 LLM...")
    llm = HelloAgentsLLM()

    # 2. 准备工具
    print("📌 步骤 2: 准备工具...")
    tools = [
        SearchTool(),
        CompareTool(llm=llm),
        ScoreTool(llm=llm),
        AnalyzeTool(llm=llm)
    ]
    print(f"已加载工具: {[tool.name for tool in tools]}")

    # 3. 创建 Agent
    print("\n📌 步骤 3: 创建 Plan-and-Resolve Agent...")
    agent = PlanAgent(
        llm=llm,
        tools=tools,
        max_planning_retries=3,
        verbose=True
    )

    # 4. 执行任务
    print("\n📌 步骤 4: 执行任务...")
    print("-" * 60)

    user_query = "华为最新款手机多少钱？"

    print(f"\n用户问题: {user_query}\n")

    answer = agent.run(user_query)

    # 5. 输出结果
    print("\n" + "=" * 60)
    print("最终答案:")
    print("=" * 60)
    print(answer)
    print("=" * 60)

    # 6. 查看执行历史
    print("\n📌 执行历史:")
    latest_plan = agent.memory.get_latest_plan()
    if latest_plan:
        print(f"计划目标: {latest_plan.objective}")
        print(f"总步骤数: {len(latest_plan.steps)}")
        for step in latest_plan.steps:
            print(f"  - 步骤 {step.step_id}: {step.tool_name} [{step.status.value}]")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
