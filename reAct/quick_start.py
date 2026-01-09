#!/usr/bin/env python3
"""
reAct Agent 快速开始脚本

这个脚本提供一个简单的命令行界面来运行 reAct agent。
"""

import sys
import os

# 添加项目根目录到 Python 路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from dotenv import load_dotenv
from reAct.agent import ReActAgent
from reAct.tools.search_tool import SearchTool
from utils.model.model import HelloAgentsLLM


def check_environment():
    """检查环境配置"""
    required_vars = ['ZAI_API_KEY', 'ZAI_BASE_URL']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print("❌ 错误：缺少必需的环境变量")
        print("\n缺少的变量：")
        for var in missing_vars:
            print(f"  - {var}")
        print("\n请在项目根目录的 .env 文件中配置这些变量。")
        print("\n示例配置：")
        print("  ZAI_API_KEY=your-api-key")
        print("  ZAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4/")
        print("  ZAI_MODEL=glm-4-plus")
        return False
    
    return True


def main():
    """主函数"""
    # 加载环境变量
    load_dotenv()
    
    # 检查环境
    if not check_environment():
        return
    
    print("=" * 70)
    print(" " * 25 + "reAct Agent")
    print("=" * 70)
    
    try:
        # 初始化组件
        print("\n🚀 正在初始化...")
        llm = HelloAgentsLLM()
        tools = [SearchTool()]
        agent = ReActAgent(llm=llm, tools=tools, max_iterations=10, verbose=True)
        
        print("\n💡 提示：")
        print("  - 输入问题后按回车")
        print("  - 输入 'quit' 或 'exit' 退出")
        print("  - 输入 'reset' 重置对话")
        print("=" * 70)
        
        # 主循环
        while True:
            try:
                user_input = input("\n🙋 您的问题: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 再见！")
                    break
                
                if user_input.lower() == 'reset':
                    agent.reset()
                    print("✅ 对话已重置")
                    continue
                
                if not user_input:
                    continue
                
                # 执行查询
                print()
                answer = agent.run(user_input)
                
                # 显示结果
                print("\n" + "=" * 70)
                print("🎯 最终答案:")
                print("-" * 70)
                print(answer)
                print("=" * 70)
                
                # 重置状态
                agent.reset()
            
            except KeyboardInterrupt:
                print("\n\n👋 检测到中断，退出程序")
                break
    
    except Exception as e:
        print(f"\n❌ 初始化失败: {e}")
        return


if __name__ == '__main__':
    main()
