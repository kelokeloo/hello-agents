"""
对话历史管理模块

负责管理 reAct agent 的对话历史，包括用户消息、Thought、Action、Observation 等。
"""

from typing import List, Dict, Optional


class ConversationMemory:
    """
    对话历史管理器，用于存储和格式化 reAct 循环中的所有交互记录。
    """
    
    def __init__(self, max_history: int = 20):
        """
        初始化对话历史管理器。
        
        参数:
            max_history: 最大保留的历史记录条数（防止上下文过长）
        """
        self.history: List[str] = []
        self.max_history = max_history
    
    def add_user_message(self, content: str):
        """
        添加用户消息。
        
        参数:
            content: 用户输入的内容
        """
        self.history.append(f"用户: {content}")
        self._trim_history()
    
    def add_thought_action(self, llm_output: str):
        """
        添加 LLM 输出的 Thought 和 Action。
        
        参数:
            llm_output: LLM 的完整输出（包含 Thought 和 Action）
        """
        self.history.append(llm_output)
        self._trim_history()
    
    def add_observation(self, observation: str):
        """
        添加工具执行后的观察结果。
        
        参数:
            observation: 工具返回的结果
        """
        self.history.append(f"Observation: {observation}")
        self._trim_history()
    
    def get_formatted_history(self) -> str:
        """
        获取格式化的完整历史记录。
        
        返回:
            str: 格式化后的历史记录，用换行符连接
        """
        return "\n\n".join(self.history)
    
    def get_history_list(self) -> List[str]:
        """
        获取历史记录列表。
        
        返回:
            List[str]: 历史记录列表
        """
        return self.history.copy()
    
    def clear(self):
        """清空所有历史记录。"""
        self.history.clear()
    
    def _trim_history(self):
        """
        修剪历史记录，确保不超过最大长度。
        
        保留最新的记录，删除最早的记录。
        """
        if len(self.history) > self.max_history:
            # 保留用户的初始消息
            first_message = self.history[0] if self.history[0].startswith("用户:") else None
            
            # 删除最早的记录
            self.history = self.history[-self.max_history:]
            
            # 如果初始消息被删除了，重新添加
            if first_message and not self.history[0].startswith("用户:"):
                self.history.insert(0, first_message)
    
    def get_last_n_entries(self, n: int) -> List[str]:
        """
        获取最后 N 条记录。
        
        参数:
            n: 要获取的记录数量
            
        返回:
            List[str]: 最后 N 条记录
        """
        return self.history[-n:] if n <= len(self.history) else self.history.copy()
    
    def count(self) -> int:
        """
        获取历史记录的数量。
        
        返回:
            int: 历史记录条数
        """
        return len(self.history)
    
    def __str__(self) -> str:
        """返回格式化的历史记录字符串。"""
        return self.get_formatted_history()
    
    def __repr__(self) -> str:
        """返回对象的字符串表示。"""
        return f"ConversationMemory(entries={self.count()}, max_history={self.max_history})"


# --- 测试代码 ---
if __name__ == '__main__':
    memory = ConversationMemory(max_history=5)
    
    # 模拟一次完整的对话
    print("--- 测试对话历史管理 ---\n")
    
    memory.add_user_message("华为最新款手机多少钱？")
    print("添加用户消息后:")
    print(memory)
    print(f"\n记录数: {memory.count()}\n")
    print("=" * 50)
    
    memory.add_thought_action(
        "Thought: 需要搜索华为最新手机信息\n"
        "Action: search(query=\"华为最新款手机\")"
    )
    print("\n添加 Thought-Action 后:")
    print(memory)
    print(f"\n记录数: {memory.count()}\n")
    print("=" * 50)
    
    memory.add_observation("华为 Mate 70 Pro 最新价格为 6999 元起")
    print("\n添加 Observation 后:")
    print(memory)
    print(f"\n记录数: {memory.count()}\n")
    print("=" * 50)
    
    memory.add_thought_action(
        "Thought: 我已经获取到价格信息\n"
        "Action: finish(answer=\"华为 Mate 70 Pro 的价格为 6999 元起\")"
    )
    print("\n添加最终 Thought-Action 后:")
    print(memory)
    print(f"\n记录数: {memory.count()}\n")
    print("=" * 50)
    
    # 测试历史记录修剪
    print("\n--- 测试历史记录修剪（max_history=5）---\n")
    memory.add_observation("额外的观察 1")
    memory.add_observation("额外的观察 2")
    memory.add_observation("额外的观察 3")
    
    print("添加多条记录后（应该触发修剪）:")
    print(memory)
    print(f"\n记录数: {memory.count()}")
    print(f"表示: {repr(memory)}")
