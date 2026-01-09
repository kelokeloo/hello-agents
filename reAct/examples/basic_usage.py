"""
reAct Agent 基础使用示例

演示如何使用 reAct agent 进行智能问答。
"""

import sys
import os

# 添加父目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from reAct.agent import ReActAgent
from reAct.tools.search_tool import SearchTool
from utils.model.model import HelloAgentsLLM


def main():
    """主函数"""
    # 加载环境变量
    load_dotenv()
    
    # 检查环境变量
    if not os.getenv("ZAI_API_KEY") or not os.getenv("ZAI_BASE_URL"):
        print("❌ 错误：未设置必需的环境变量")
        print("\n请在 .env 文件中配置：")
        print("  ZAI_API_KEY=your-api-key")
        print("  ZAI_BASE_URL=https://your-api-base-url")
        print("  ZAI_MODEL=glm-4-plus (可选)")
        return
    
    print("=" * 70)
    print(" " * 20 + "reAct Agent 基础示例")
    print("=" * 70)
    
    # 1. 初始化 LLM 客户端
    print("\n🚀 初始化 LLM 客户端...")
    llm = HelloAgentsLLM()
    print(f"✅ LLM 模型: {llm.model}")
    
    # 2. 创建工具
    print("\n🔧 注册工具...")
    tools = [
        SearchTool(),  # 搜索工具
    ]
    print(f"✅ 已注册 {len(tools)} 个工具")
    
    # 3. 创建 Agent
    print("\n🤖 创建 reAct Agent...")
    agent = ReActAgent(
        llm=llm,
        tools=tools,
        max_iterations=10,  # 最大循环 10 次
        verbose=True  # 打印详细过程
    )
    
    # 4. 交互式问答
    print("\n" + "=" * 70)
    print("💡 提示：输入 'quit' 或 'exit' 退出，输入 'reset' 重置对话")
    print("=" * 70)
    
    # 预设的示例问题
    example_questions = [
        "华为最新款手机多少钱？",
        "小米和华为的旗舰手机哪个性价比更高？",
        "北京今天天气怎么样？",
    ]
    
    print("\n📝 示例问题：")
    for i, q in enumerate(example_questions, 1):
        print(f"  {i}. {q}")
    print()
    
    while True:
        try:
            # 获取用户输入
            user_input = input("🙋 您的问题: ").strip()
            
            # 处理特殊命令
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 再见！")
                break
            
            if user_input.lower() == 'reset':
                agent.reset()
                print("✅ 对话已重置\n")
                continue
            
            if not user_input:
                print("⚠️  请输入问题\n")
                continue
            
            # 执行查询
            print()
            answer = agent.run(user_input)
            
            # 显示最终答案
            print("\n" + "=" * 70)
            print("🎯 最终答案:")
            print("-" * 70)
            print(answer)
            print("=" * 70)
            print()
            
            # 重置对话历史，准备下一个问题
            agent.reset()
        
        except KeyboardInterrupt:
            print("\n\n👋 检测到中断，退出程序")
            break
        
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            print("请重试或输入 'quit' 退出\n")


def run_batch_test():
    """批量测试模式"""
    # 加载环境变量
    load_dotenv()
    
    # 初始化
    llm = HelloAgentsLLM()
    tools = [SearchTool()]
    agent = ReActAgent(llm=llm, tools=tools, max_iterations=10, verbose=True)
    
    # 测试问题列表
    test_queries = [
        "华为最新款手机多少钱？",
        "小米14 Ultra 和 iPhone 15 Pro Max 哪个性价比更高？",
        "北京今天天气怎么样？适合户外活动吗？",
    ]
    
    print("=" * 70)
    print(" " * 20 + "reAct Agent 批量测试")
    print("=" * 70)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n\n{'=' * 70}")
        print(f"测试 {i}/{len(test_queries)}: {query}")
        print("=" * 70)
        
        answer = agent.run(query)
        
        print(f"\n🎯 最终答案:")
        print("-" * 70)
        print(answer)
        print("=" * 70)
        
        # 重置状态
        agent.reset()
        
        # 不是最后一个问题时，等待用户确认
        if i < len(test_queries):
            input("\n按回车键继续下一个测试...\n")


if __name__ == '__main__':
    # 选择运行模式
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--batch':
        # 批量测试模式
        run_batch_test()
    else:
        # 交互式模式（默认）
        main()
