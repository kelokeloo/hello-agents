#!/usr/bin/env python3
"""
reAct Agent 测试脚本

用于测试各个模块的功能是否正常。
"""

import sys
import os

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)


def test_parser():
    """测试解析器"""
    print("\n" + "=" * 60)
    print("测试 1: ReActParser")
    print("=" * 60)
    
    from reAct.parser import ReActParser
    
    parser = ReActParser()
    
    # 测试文本
    test_text = """
    Thought: 用户想知道华为最新手机的价格，我需要搜索相关信息。
    Action: search(query="华为最新款手机价格")
    """
    
    thought = parser.parse_thought(test_text)
    tool_name, kwargs = parser.parse_action(test_text)
    is_final, answer = parser.is_final_answer(test_text)
    
    print(f"✅ Thought: {thought}")
    print(f"✅ Tool: {tool_name}")
    print(f"✅ Kwargs: {kwargs}")
    print(f"✅ Is Final: {is_final}")
    
    return True


def test_memory():
    """测试对话历史管理"""
    print("\n" + "=" * 60)
    print("测试 2: ConversationMemory")
    print("=" * 60)
    
    from reAct.memory import ConversationMemory
    
    memory = ConversationMemory(max_history=5)
    
    memory.add_user_message("华为最新款手机多少钱？")
    memory.add_thought_action("Thought: 需要搜索\nAction: search(query=\"test\")")
    memory.add_observation("搜索结果：华为 Mate 70 Pro 6999元")
    
    print(f"✅ 记录数: {memory.count()}")
    print(f"✅ 历史记录:\n{memory}")
    
    return True


def test_prompt():
    """测试提示词模板"""
    print("\n" + "=" * 60)
    print("测试 3: PromptTemplate")
    print("=" * 60)
    
    from reAct.prompt import PromptTemplate
    from reAct.tools.search_tool import SearchTool
    
    tools = [SearchTool()]
    template = PromptTemplate(tools)
    system_prompt = template.build_system_prompt()
    
    print(f"✅ 提示词长度: {len(system_prompt)} 字符")
    print(f"✅ 包含工具描述: {'search' in system_prompt}")
    
    return True


def test_tool():
    """测试搜索工具"""
    print("\n" + "=" * 60)
    print("测试 4: SearchTool")
    print("=" * 60)
    
    from reAct.tools.search_tool import SearchTool
    
    tool = SearchTool()
    result = tool.execute(query="华为最新款手机价格")
    
    print(f"✅ 工具名称: {tool.name}")
    print(f"✅ 工具描述: {tool.description}")
    print(f"✅ 执行结果长度: {len(result)} 字符")
    print(f"✅ 提示词描述: {tool.to_prompt_string()}")
    
    return True


def test_agent_initialization():
    """测试 Agent 初始化"""
    print("\n" + "=" * 60)
    print("测试 5: ReActAgent 初始化")
    print("=" * 60)
    
    from dotenv import load_dotenv
    load_dotenv()
    
    # 检查环境变量
    if not os.getenv("ZAI_API_KEY") or not os.getenv("ZAI_BASE_URL"):
        print("⚠️  跳过：未配置 LLM 环境变量")
        return True
    
    from reAct.agent import ReActAgent
    from reAct.tools.search_tool import SearchTool
    from utils.model.model import HelloAgentsLLM
    
    llm = HelloAgentsLLM()
    tools = [SearchTool()]
    agent = ReActAgent(llm=llm, tools=tools, max_iterations=5, verbose=False)
    
    print(f"✅ Agent 创建成功")
    print(f"✅ 工具数量: {len(agent.tools)}")
    print(f"✅ 最大迭代: {agent.max_iterations}")
    print(f"✅ Agent 表示: {repr(agent)}")
    
    return True


def main():
    """运行所有测试"""
    print("=" * 60)
    print(" " * 15 + "reAct Agent 模块测试")
    print("=" * 60)
    
    tests = [
        ("解析器", test_parser),
        ("对话历史", test_memory),
        ("提示词模板", test_prompt),
        ("搜索工具", test_tool),
        ("Agent 初始化", test_agent_initialization),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"❌ {name} 测试失败")
        except Exception as e:
            failed += 1
            print(f"❌ {name} 测试出错: {e}")
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"✅ 通过: {passed}/{len(tests)}")
    print(f"❌ 失败: {failed}/{len(tests)}")
    
    if failed == 0:
        print("\n🎉 所有测试通过！")
    else:
        print(f"\n⚠️  有 {failed} 个测试失败")
    
    print("=" * 60)


if __name__ == '__main__':
    main()
