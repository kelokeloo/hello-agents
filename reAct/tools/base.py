"""
工具基类定义

所有 reAct agent 工具都应该继承这个基类。
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseTool(ABC):
    """
    工具基类，定义了所有工具必须实现的接口。
    
    子类需要定义:
    - name: 工具名称
    - description: 工具描述
    - parameters: 参数定义
    - execute(): 执行方法
    """
    
    # 工具名称，子类必须定义
    name: str = "base_tool"
    
    # 工具描述，子类必须定义
    description: str = "基础工具"
    
    # 参数定义，子类必须定义
    # 格式: {"param_name": {"type": "string", "description": "...", "required": True}}
    parameters: Dict[str, Dict[str, Any]] = {}
    
    @abstractmethod
    def execute(self, **kwargs) -> str:
        """
        执行工具的核心逻辑。
        
        参数:
            **kwargs: 工具所需的参数
            
        返回:
            str: 工具执行结果
        """
        pass
    
    def to_prompt_string(self) -> str:
        """
        生成工具的提示词描述，用于告诉 LLM 如何使用这个工具。
        
        返回:
            str: 格式化的工具描述
        """
        # 构建参数列表
        param_strs = []
        for param_name, param_info in self.parameters.items():
            param_type = param_info.get('type', 'string')
            param_desc = param_info.get('description', '')
            required = param_info.get('required', False)
            required_tag = " (必需)" if required else " (可选)"
            param_strs.append(f"{param_name}: {param_type}{required_tag} - {param_desc}")
        
        if param_strs:
            params_text = ", ".join(param_strs)
            return f"`{self.name}({params_text})`: {self.description}"
        else:
            return f"`{self.name}()`: {self.description}"
    
    def validate_parameters(self, kwargs: Dict[str, Any]) -> tuple[bool, str]:
        """
        验证传入的参数是否符合要求。
        
        参数:
            kwargs: 传入的参数字典
            
        返回:
            tuple[bool, str]: (是否有效, 错误信息)
        """
        # 检查必需参数
        for param_name, param_info in self.parameters.items():
            if param_info.get('required', False) and param_name not in kwargs:
                return False, f"缺少必需参数: {param_name}"
        
        return True, ""
    
    def __str__(self) -> str:
        """返回工具的字符串表示。"""
        return f"{self.name}: {self.description}"
    
    def __repr__(self) -> str:
        """返回工具的详细表示。"""
        return f"<{self.__class__.__name__}(name='{self.name}')>"


# --- 测试代码 ---
if __name__ == '__main__':
    # 创建一个测试工具
    class TestTool(BaseTool):
        name = "test_tool"
        description = "这是一个测试工具"
        parameters = {
            "query": {
                "type": "string",
                "description": "查询参数",
                "required": True
            },
            "limit": {
                "type": "int",
                "description": "结果数量限制",
                "required": False
            }
        }
        
        def execute(self, **kwargs) -> str:
            return f"执行测试工具，参数: {kwargs}"
    
    tool = TestTool()
    
    print("--- 测试工具基类 ---\n")
    print(f"工具名称: {tool.name}")
    print(f"工具描述: {tool.description}")
    print(f"字符串表示: {str(tool)}")
    print(f"详细表示: {repr(tool)}")
    print(f"\n提示词描述:\n{tool.to_prompt_string()}")
    
    print("\n--- 测试参数验证 ---")
    valid, error = tool.validate_parameters({"query": "test"})
    print(f"有效参数: {valid}, 错误: {error}")
    
    valid, error = tool.validate_parameters({})
    print(f"缺少必需参数: {valid}, 错误: {error}")
    
    print("\n--- 测试执行 ---")
    result = tool.execute(query="test query", limit=10)
    print(f"执行结果: {result}")
