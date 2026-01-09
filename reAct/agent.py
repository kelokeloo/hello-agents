"""
reAct Agent 核心实现

这是 reAct agent 的核心类，协调所有模块实现完整的 Thought-Action-Observation 循环。
"""

import sys
from typing import List, Optional
from .tools.base import BaseTool
from .parser import ReActParser
from .memory import ConversationMemory
from .prompt import PromptTemplate

# 导入 HelloAgentsLLM
sys.path.append('..')
from utils.model.model import HelloAgentsLLM


class ReActAgent:
    """
    reAct Agent - 基于 Reasoning + Acting 范式的智能体。
    
    核心流程:
    1. Thought: LLM 分析当前情况，制定计划
    2. Action: 执行具体的工具调用
    3. Observation: 获取工具返回结果，反馈给 LLM
    4. 循环直到任务完成
    """
    
    def __init__(
        self,
        llm: HelloAgentsLLM,
        tools: List[BaseTool],
        max_iterations: int = 10,
        verbose: bool = True
    ):
        """
        初始化 reAct Agent。
        
        参数:
            llm: LLM 客户端实例（HelloAgentsLLM）
            tools: 可用工具列表
            max_iterations: 最大循环次数，防止无限循环
            verbose: 是否打印详细执行过程
        """
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}
        self.max_iterations = max_iterations
        self.verbose = verbose
        
        # 初始化各个组件
        self.parser = ReActParser()
        self.memory = ConversationMemory()
        self.prompt_template = PromptTemplate(tools)
        
        # 构建系统提示词
        self.system_prompt = self.prompt_template.build_system_prompt()
        
        if self.verbose:
            print(f"✅ reAct Agent 初始化完成")
            print(f"📦 已加载 {len(self.tools)} 个工具: {list(self.tools.keys())}")
            print(f"🔄 最大迭代次数: {self.max_iterations}")
            print("=" * 60)
    
    def run(self, user_query: str) -> str:
        """
        执行完整的 reAct 推理流程。
        
        参数:
            user_query: 用户的问题或任务
            
        返回:
            str: 最终答案
        """
        # 1. 初始化
        self.memory.clear()
        self.memory.add_user_message(user_query)
        
        if self.verbose:
            print(f"\n💬 用户输入: {user_query}")
            print("=" * 60)
        
        # 2. 主循环
        for iteration in range(1, self.max_iterations + 1):
            if self.verbose:
                print(f"\n🔄 --- 循环 {iteration}/{self.max_iterations} ---\n")
            
            # 执行一步 Thought-Action-Observation
            is_finished, result = self._execute_step()
            
            if is_finished:
                if self.verbose:
                    print("\n" + "=" * 60)
                    print("✅ 任务完成！")
                    print("=" * 60)
                return result
        
        # 达到最大迭代次数
        error_msg = f"抱歉，达到最大迭代次数（{self.max_iterations}），未能完成任务。"
        if self.verbose:
            print(f"\n⚠️  {error_msg}")
        return error_msg
    
    def _execute_step(self) -> tuple[bool, Optional[str]]:
        """
        执行一步 Thought-Action-Observation。
        
        返回:
            tuple[bool, str]: (是否完成, 结果/None)
        """
        # 1. 准备输入
        history_text = self.memory.get_formatted_history()
        
        # 2. 调用 LLM 进行思考（Thought + Action）
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": history_text}
        ]
        
        llm_output = self.llm.think(
            messages=messages,
            temperature=0,
            stream=True,
            verbose=self.verbose
        )
        
        if not llm_output:
            return True, "错误：LLM 调用失败"
        
        # 3. 截断多余的 Thought-Action 对
        llm_output = self.parser.truncate_multiple_actions(llm_output)
        
        if self.verbose:
            print()  # 换行，让输出更清晰
        
        # 4. 验证输出格式
        is_valid, error = self.parser.validate_output(llm_output)
        if not is_valid:
            if self.verbose:
                print(f"⚠️  格式验证失败: {error}")
            return True, f"错误：{error}"
        
        # 5. 保存到历史
        self.memory.add_thought_action(llm_output)
        
        # 6. 检查是否是最终答案
        is_final, final_answer = self.parser.is_final_answer(llm_output)
        if is_final:
            return True, final_answer
        
        # 7. 解析并执行 Action
        tool_name, kwargs = self.parser.parse_action(llm_output)
        
        if not tool_name:
            error_msg = "错误：无法解析 Action"
            if self.verbose:
                print(f"⚠️  {error_msg}")
            return True, error_msg
        
        # 8. 执行工具
        observation = self._execute_tool(tool_name, kwargs)
        
        # 9. 保存观察结果
        self.memory.add_observation(observation)
        
        if self.verbose:
            print(f"📊 Observation: {observation}")
            print("=" * 60)
        
        return False, None
    
    def _execute_tool(self, tool_name: str, kwargs: dict) -> str:
        """
        执行指定的工具。
        
        参数:
            tool_name: 工具名称
            kwargs: 工具参数
            
        返回:
            str: 工具执行结果
        """
        if self.verbose:
            print(f"🔧 执行工具: {tool_name}")
            print(f"📥 参数: {kwargs}")
        
        # 检查工具是否存在
        if tool_name not in self.tools:
            error_msg = f"错误：未知工具 '{tool_name}'"
            if self.verbose:
                print(f"❌ {error_msg}")
            return error_msg
        
        # 执行工具
        try:
            tool = self.tools[tool_name]
            result = tool.execute(**kwargs)
            
            if self.verbose:
                print(f"✅ 工具执行成功")
            
            return result
        
        except Exception as e:
            error_msg = f"错误：工具执行失败 - {str(e)}"
            if self.verbose:
                print(f"❌ {error_msg}")
            return error_msg
    
    def get_conversation_history(self) -> List[str]:
        """
        获取当前的对话历史。
        
        返回:
            List[str]: 历史记录列表
        """
        return self.memory.get_history_list()
    
    def reset(self):
        """重置 agent 状态，清空对话历史。"""
        self.memory.clear()
        if self.verbose:
            print("🔄 Agent 状态已重置")
    
    def __repr__(self) -> str:
        """返回 agent 的字符串表示。"""
        return (
            f"<ReActAgent("
            f"tools={list(self.tools.keys())}, "
            f"max_iterations={self.max_iterations}, "
            f"verbose={self.verbose}"
            f")>"
        )


# --- 测试代码 ---
if __name__ == '__main__':
    import os
    from dotenv import load_dotenv
    
    # 加载环境变量
    load_dotenv()
    
    # 检查环境变量
    if not os.getenv("ZAI_API_KEY") or not os.getenv("ZAI_BASE_URL"):
        print("❌ 错误：未设置 ZAI_API_KEY 或 ZAI_BASE_URL 环境变量")
        print("请在 .env 文件中配置：")
        print("  ZAI_API_KEY=your-api-key")
        print("  ZAI_BASE_URL=https://your-api-base-url")
        exit(1)
    
    # 导入工具
    from tools.search_tool import SearchTool
    
    print("=" * 60)
    print("reAct Agent 测试")
    print("=" * 60)
    
    # 1. 初始化 LLM
    llm = HelloAgentsLLM()
    
    # 2. 创建工具
    tools = [SearchTool()]
    
    # 3. 创建 Agent
    agent = ReActAgent(
        llm=llm,
        tools=tools,
        max_iterations=10,
        verbose=True
    )
    
    # 4. 测试查询
    test_queries = [
        "华为最新款手机多少钱？",
        # "北京今天天气怎么样？适合去哪里玩？",
    ]
    
    for query in test_queries:
        print(f"\n\n{'=' * 60}")
        print(f"测试查询: {query}")
        print("=" * 60)
        
        answer = agent.run(query)
        
        print(f"\n\n🎯 最终答案:")
        print(answer)
        
        # 重置状态准备下一次测试
        agent.reset()
        
        print("\n" + "=" * 60)
        input("\n按回车键继续下一个测试...\n")
