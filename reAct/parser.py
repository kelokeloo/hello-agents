"""
reAct 输出解析器

负责解析 LLM 输出，提取 Thought、Action 和参数等结构化信息。
"""

import re
from typing import Tuple, Dict, Optional


class ReActParser:
    """
    reAct 输出解析器，用于从 LLM 的输出中提取结构化信息。
    """
    
    def parse_thought(self, text: str) -> Optional[str]:
        """
        提取 Thought 部分。
        
        参数:
            text: LLM 输出的完整文本
            
        返回:
            str: Thought 内容，如果未找到则返回 None
        """
        match = re.search(r'Thought:\s*(.*?)(?=\n\s*Action:|\Z)', text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None
    
    def parse_action(self, text: str) -> Tuple[Optional[str], Dict[str, str]]:
        """
        解析 Action 部分，提取工具名称和参数。
        
        支持的格式:
        - Action: search(query="华为手机")
        - Action: finish(answer="最终答案")
        
        参数:
            text: LLM 输出的完整文本
            
        返回:
            Tuple[str, Dict]: (工具名称, 参数字典)
            例如: ("search", {"query": "华为手机"})
        """
        # 1. 提取 Action 行
        action_match = re.search(r'Action:\s*(.*?)(?=\n|$)', text, re.DOTALL | re.IGNORECASE)
        if not action_match:
            return None, {}
        
        action_str = action_match.group(1).strip()
        
        # 2. 提取工具名称
        tool_match = re.search(r'(\w+)\s*\(', action_str)
        if not tool_match:
            return None, {}
        
        tool_name = tool_match.group(1)
        
        # 3. 提取参数
        args_match = re.search(r'\((.*)\)', action_str, re.DOTALL)
        if not args_match:
            return tool_name, {}
        
        args_str = args_match.group(1)
        
        # 4. 解析参数（支持 key="value" 格式）
        kwargs = {}
        # 匹配 key="value" 或 key='value' 格式
        param_pattern = r'(\w+)\s*=\s*["\']([^"\']*)["\']'
        for match in re.finditer(param_pattern, args_str):
            key, value = match.groups()
            kwargs[key] = value
        
        return tool_name, kwargs
    
    def is_final_answer(self, text: str) -> Tuple[bool, Optional[str]]:
        """
        判断是否输出了最终答案。
        
        检测 Action: finish(answer="...") 格式。
        
        参数:
            text: LLM 输出的完整文本
            
        返回:
            Tuple[bool, str]: (是否是最终答案, 答案内容)
        """
        # 检查是否调用了 finish 函数
        if 'finish' in text.lower():
            # 提取 answer 参数（支持多行内容）
            # 使用 [\s\S] 匹配任意字符（包括换行符）
            answer_match = re.search(
                r'finish\s*\(\s*answer\s*=\s*["\']([\s\S]*?)["\']',
                text,
                re.IGNORECASE
            )
            if answer_match:
                answer = answer_match.group(1)
                # 去除首尾空白，但保留内部换行
                return True, answer.strip()
        
        return False, None
    
    def validate_output(self, text: str) -> Tuple[bool, str]:
        """
        验证 LLM 输出是否符合 reAct 格式。
        
        参数:
            text: LLM 输出的完整文本
            
        返回:
            Tuple[bool, str]: (是否有效, 错误信息)
        """
        # 检查是否包含 Action
        if not re.search(r'Action:', text, re.IGNORECASE):
            return False, "输出中未找到 'Action' 部分"
        
        # 检查是否是 finish 动作
        is_finish = 'finish' in text.lower() and re.search(r'Action:.*finish', text, re.IGNORECASE)
        
        # 如果不是 finish 动作，必须包含 Thought
        if not is_finish and not re.search(r'Thought:', text, re.IGNORECASE):
            return False, "输出中未找到 'Thought' 部分"
        
        return True, ""
    
    def truncate_multiple_actions(self, text: str) -> str:
        """
        截断多余的 Thought-Action 对，只保留第一对。
        
        有时 LLM 可能会输出多对 Thought-Action，这个方法确保只保留第一对。
        
        参数:
            text: LLM 输出的完整文本
            
        返回:
            str: 截断后的文本
        """
        # 匹配第一个完整的 Thought-Action 对
        pattern = r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)'
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        
        if match:
            truncated = match.group(1).strip()
            # 如果发生了截断，返回截断后的文本
            if truncated != text.strip():
                return truncated
        
        return text


# --- 测试代码 ---
if __name__ == '__main__':
    parser = ReActParser()
    
    # 测试 1: 标准格式
    test_output1 = """
    Thought: 用户想知道华为最新手机的价格，我需要搜索相关信息。
    Action: search(query="华为最新款手机价格")
    """
    
    print("--- 测试 1: 标准格式 ---")
    thought = parser.parse_thought(test_output1)
    tool_name, kwargs = parser.parse_action(test_output1)
    is_final, answer = parser.is_final_answer(test_output1)
    
    print(f"Thought: {thought}")
    print(f"Tool: {tool_name}")
    print(f"Kwargs: {kwargs}")
    print(f"Is Final: {is_final}")
    
    # 测试 2: finish 格式
    test_output2 = """
    Thought: 我已经有足够的信息来回答用户的问题了。
    Action: finish(answer="华为 Mate 70 Pro 的价格为 6999 元起")
    """
    
    print("\n--- 测试 2: finish 格式 ---")
    is_final, answer = parser.is_final_answer(test_output2)
    print(f"Is Final: {is_final}")
    print(f"Answer: {answer}")
    
    # 测试 3: 多余的 Thought-Action 对
    test_output3 = """
    Thought: 第一个思考
    Action: search(query="test1")
    
    Thought: 第二个思考
    Action: search(query="test2")
    """
    
    print("\n--- 测试 3: 截断多余的 Thought-Action ---")
    truncated = parser.truncate_multiple_actions(test_output3)
    print(f"Truncated:\n{truncated}")
