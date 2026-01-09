import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict, Optional

# 加载 .env 文件中的环境变量
load_dotenv()


class HelloAgentsLLM:
    """
    为本书 "Hello Agents" 定制的LLM客户端。
    它用于调用任何兼容OpenAI接口的服务，并默认使用流式响应。
    """
    
    def __init__(
        self, 
        model: Optional[str] = None, 
        apiKey: Optional[str] = None, 
        baseUrl: Optional[str] = None, 
        timeout: Optional[int] = None
    ):
        """
        初始化客户端。优先使用传入参数，如果未提供，则从环境变量加载。
        
        参数:
            model: 模型名称
            apiKey: API密钥
            baseUrl: API服务地址
            timeout: 超时时间（秒）
        
        环境变量：
        - ZAI_API_KEY: 智谱AI的API密钥
        - ZAI_BASE_URL: 智谱AI的服务地址
        - ZAI_MODEL: 模型名称（默认glm-4.7）
        - ZAI_TIMEOUT: 超时时间（默认60秒）
        """
        apiKey = apiKey or os.getenv("ZAI_API_KEY")
        baseUrl = baseUrl or os.getenv("ZAI_BASE_URL")
        self.model = model or os.getenv("ZAI_MODEL", "glm-4.7")
        timeout = timeout or int(os.getenv("ZAI_TIMEOUT", 60))
        
        if not all([apiKey, baseUrl]):
            raise ValueError("ZAI_API_KEY和ZAI_BASE_URL必须被提供或在.env文件中定义。")

        self.client = OpenAI(api_key=apiKey, base_url=baseUrl, timeout=timeout)

    def think(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0,
        stream: bool = True,
        verbose: bool = True,
        max_tokens: int = 2048
    ) -> str:
        """
        调用大语言模型进行思考，并返回其响应。
        
        参数:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            temperature: 温度参数，控制输出的随机性（0-1）
            stream: 是否使用流式响应
            verbose: 是否打印详细信息
            max_tokens: 最大生成 token 数（默认 2048）
        
        返回:
            str: 模型的响应文本，如果失败则返回 None
        """
        if verbose:
            print(f"🧠 正在调用 {self.model} 模型...")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                stream=stream,
                max_tokens=max_tokens
            )
            
            if stream:
                # 处理流式响应
                if verbose:
                    print("✅ 大语言模型响应成功:")
                collected_content = []
                for chunk in response:
                    content = chunk.choices[0].delta.content or ""
                    if verbose:
                        print(content, end="", flush=True)
                    collected_content.append(content)
                if verbose:
                    print()  # 在流式输出结束后换行
                return "".join(collected_content)
            else:
                # 非流式响应
                result = response.choices[0].message.content
                if verbose:
                    print("✅ 大语言模型响应成功:")
                    print(result)
                return result

        except Exception as e:
            if verbose:
                print(f"❌ 调用LLM API时发生错误: {e}")
            return None

    def chat(
        self,
        user_message: str,
        system_message: Optional[str] = None,
        temperature: float = 0,
        stream: bool = True,
        verbose: bool = True
    ) -> str:
        """
        简化的聊天接口，快速发送单条消息。
        
        参数:
            user_message: 用户消息
            system_message: 系统消息（可选）
            temperature: 温度参数
            stream: 是否使用流式响应
            verbose: 是否打印详细信息
        
        返回:
            str: 模型的响应文本
        """
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": user_message})
        
        return self.think(messages, temperature=temperature, stream=stream, verbose=verbose)


# --- 使用示例 ---
if __name__ == '__main__':
    try:
        # 示例1: 使用完整的消息格式
        llmClient = HelloAgentsLLM()
        
        exampleMessages = [
            {"role": "system", "content": "You are a helpful assistant that writes Python code."},
            {"role": "user", "content": "写一个快速排序算法"}
        ]
        
        print("--- 示例1: 使用 think 方法 ---")
        responseText = llmClient.think(exampleMessages)
        
        # 示例2: 使用简化的 chat 方法
        print("\n\n--- 示例2: 使用 chat 方法 ---")
        response = llmClient.chat(
            user_message="用Python写一个冒泡排序",
            system_message="You are a helpful coding assistant."
        )

    except ValueError as e:
        print(e)
