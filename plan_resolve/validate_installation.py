"""
Plan-and-Resolve Agent 安装验证脚本

验证所有模块是否正常工作。
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


def test_imports():
    """测试所有模块是否能正常导入"""
    print("=" * 60)
    print("测试 1: 模块导入")
    print("=" * 60)

    try:
        from plan_resolve import (
            PlanAgent,
            ExecutionPlan,
            PlanStep,
            ExecutionResult,
            StepStatus,
            Planner,
            Executor,
            PlanMemory,
            PlanParser,
            PlannerPromptTemplate
        )
        print("✅ 所有核心模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False


def test_schemas():
    """测试数据结构"""
    print("\n" + "=" * 60)
    print("测试 2: 数据结构")
    print("=" * 60)

    try:
        from plan_resolve import PlanStep, ExecutionPlan, StepStatus

        # 创建 PlanStep
        step = PlanStep(
            step_id=1,
            thought="测试步骤",
            tool_name="search",
            parameters={"query": "test"}
        )
        print(f"✅ PlanStep 创建成功: {step.tool_name}")

        # 创建 ExecutionPlan
        plan = ExecutionPlan(
            objective="测试目标",
            steps=[step]
        )
        print(f"✅ ExecutionPlan 创建成功: {plan.objective}")

        # 测试方法
        print(f"✅ 可执行步骤: {plan.can_execute_step(step)}")

        return True
    except Exception as e:
        print(f"❌ 数据结构测试失败: {e}")
        return False


def test_parser():
    """测试解析器"""
    print("\n" + "=" * 60)
    print("测试 3: JSON 解析器")
    print("=" * 60)

    try:
        from plan_resolve import PlanParser

        parser = PlanParser()

        # 测试 JSON
        json_str = '''
        {
          "steps": [
            {
              "step_id": 1,
              "thought": "测试步骤",
              "tool_name": "search",
              "parameters": {"query": "test"}
            }
          ]
        }
        '''

        plan, error = parser.parse_plan(json_str, "测试目标")

        if plan:
            print(f"✅ 计划解析成功: {len(plan.steps)} 个步骤")
            return True
        else:
            print(f"❌ 计划解析失败: {error}")
            return False

    except Exception as e:
        print(f"❌ 解析器测试失败: {e}")
        return False


def test_memory():
    """测试记忆管理"""
    print("\n" + "=" * 60)
    print("测试 4: 记忆管理")
    print("=" * 60)

    try:
        from plan_resolve import PlanMemory, ExecutionPlan, PlanStep

        memory = PlanMemory(max_history=3)

        # 创建测试计划
        plan = ExecutionPlan(
            objective="测试目标",
            steps=[
                PlanStep(
                    step_id=1,
                    thought="测试",
                    tool_name="search"
                )
            ]
        )

        memory.add_plan(plan)
        print(f"✅ 添加计划成功")

        latest = memory.get_latest_plan()
        if latest:
            print(f"✅ 获取最新计划成功: {latest.objective}")

        return True
    except Exception as e:
        print(f"❌ 记忆管理测试失败: {e}")
        return False


def test_prompt_template():
    """测试提示词模板"""
    print("\n" + "=" * 60)
    print("测试 5: 提示词模板")
    print("=" * 60)

    try:
        from plan_resolve.prompt import PlannerPromptTemplate

        # 创建模拟工具
        class MockTool:
            def __init__(self):
                self.name = "test_tool"
                self.description = "测试工具"
                self.parameters = {}

            def to_prompt_string(self):
                return "`test_tool()`: 测试工具"

        template = PlannerPromptTemplate([MockTool()])
        system_prompt = template.build_system_prompt()
        user_prompt = template.build_user_prompt("测试目标")

        print(f"✅ 系统提示词生成成功 (长度: {len(system_prompt)})")
        print(f"✅ 用户提示词生成成功 (长度: {len(user_prompt)})")

        return True
    except Exception as e:
        print(f"❌ 提示词模板测试失败: {e}")
        return False


def test_pydantic():
    """测试 Pydantic 是否安装"""
    print("\n" + "=" * 60)
    print("测试 6: Pydantic 依赖")
    print("=" * 60)

    try:
        import pydantic
        print(f"✅ Pydantic 已安装 (版本: {pydantic.__version__})")
        return True
    except ImportError:
        print("❌ Pydantic 未安装")
        print("   请运行: pip install pydantic")
        return False


def main():
    """运行所有测试"""
    print("\n🔍 Plan-and-Resolve Agent 安装验证")
    print("=" * 60)

    tests = [
        ("Pydantic 依赖", test_pydantic),
        ("模块导入", test_imports),
        ("数据结构", test_schemas),
        ("JSON 解析器", test_parser),
        ("记忆管理", test_memory),
        ("提示词模板", test_prompt_template),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} 测试异常: {e}")
            results.append((name, False))

    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status}: {name}")

    print("\n" + "=" * 60)
    print(f"总计: {passed}/{total} 测试通过")
    print("=" * 60)

    if passed == total:
        print("\n🎉 所有测试通过！Plan-and-Resolve Agent 已准备就绪。")
        print("\n💡 快速开始:")
        print("   python plan_resolve/quick_start.py")
        print("   或")
        print("   python plan_resolve/examples/basic_usage.py")
    else:
        print("\n⚠️  部分测试失败，请检查错误信息并修复。")
        print("\n💡 提示:")
        print("   1. 确保已安装所有依赖: pip install -r requirements.txt")
        print("   2. 确保 .env 文件配置正确")


if __name__ == '__main__':
    main()
