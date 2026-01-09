"""
搜索工具实现

使用 SerpApi 提供真实的互联网搜索能力。
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径（支持直接运行此文件）
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 使用绝对导入
from reAct.tools.base import BaseTool


class SearchTool(BaseTool):
    """
    搜索工具 - 使用 SerpApi 在互联网上搜索信息。
    
    需要配置环境变量: SERP_API_KEY
    获取 API key: https://serpapi.com/users/sign_up
    """
    
    name = "search"
    description = "在互联网上搜索最新信息"
    parameters = {
        "query": {
            "type": "string",
            "description": "搜索查询词",
            "required": True
        }
    }
    
    def __init__(self, api_key: str = None):
        """
        初始化搜索工具。
        
        参数:
            api_key: SerpApi 密钥（如果不提供，从环境变量 SERP_API_KEY 读取）
            
        异常:
            ValueError: 如果 API key 未设置
        """
        self.api_key = api_key or os.getenv("SERP_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "SerpApi API key 未设置！\n"
                "请通过以下方式之一配置：\n"
                "1. 在 .env 文件中添加: SERP_API_KEY=your-key\n"
                "2. 设置环境变量: export SERP_API_KEY=your-key\n"
                "3. 初始化时传入: SearchTool(api_key='your-key')\n"
                "\n"
                "获取免费 API key: https://serpapi.com/users/sign_up\n"
                "免费计划: 每月 100 次搜索"
            )
    
    def execute(self, query: str) -> str:
        """
        执行搜索。
        
        参数:
            query: 搜索查询词
            
        返回:
            str: 格式化的搜索结果
        """
        # 参数验证
        valid, error = self.validate_parameters({"query": query})
        if not valid:
            return f"参数错误: {error}"
        
        # 检查 serpapi 包是否已安装
        try:
            from serpapi import GoogleSearch
        except ImportError:
            return (
                "❌ 错误：SerpApi Python 包未安装\n"
                "请运行: pip install google-search-results"
            )
        
        # 执行搜索
        try:
            search = GoogleSearch({
                "q": query,
                "api_key": self.api_key,
                "num": 5,       # 返回 5 条结果
                "hl": "zh-cn",  # 中文界面
                "gl": "cn"      # 中国地区
            })
            
            results = search.get_dict()
            
            # 检查是否有错误
            if "error" in results:
                return f"搜索失败: {results['error']}"
            
            # 格式化结果
            return self._format_results(results)
            
        except Exception as e:
            return f"搜索失败: {str(e)}"
    
    def _format_results(self, results: dict) -> str:
        """
        格式化 SerpApi 返回的结果。
        
        参数:
            results: SerpApi 返回的字典
            
        返回:
            str: 格式化后的文本结果
        """
        formatted_parts = []
        
        # 1. 答案框（answer_box）- 直接答案
        if "answer_box" in results:
            answer_box = results["answer_box"]
            formatted_parts.append("📌 直接答案:")
            
            if "answer" in answer_box:
                formatted_parts.append(f"{answer_box['answer']}\n")
            
            if "snippet" in answer_box:
                formatted_parts.append(f"{answer_box['snippet']}\n")
            
            if "list" in answer_box:
                # 处理列表类型的答案
                for item in answer_box["list"][:3]:  # 最多显示3项
                    formatted_parts.append(f"• {item}")
                formatted_parts.append("")
        
        # 2. 知识图谱（knowledge_graph）
        if "knowledge_graph" in results:
            kg = results["knowledge_graph"]
            formatted_parts.append("📚 知识图谱:")
            
            if "title" in kg:
                formatted_parts.append(f"【{kg['title']}】")
            
            if "type" in kg:
                formatted_parts.append(f"类型: {kg['type']}")
            
            if "description" in kg:
                description = kg["description"]
                # 截断过长的描述
                if len(description) > 300:
                    description = description[:300] + "..."
                formatted_parts.append(f"{description}\n")
        
        # 3. 有机搜索结果（organic_results）
        if "organic_results" in results:
            organic = results["organic_results"][:5]  # 取前5条
            
            if organic:
                formatted_parts.append("🔍 搜索结果:\n")
                
                for i, result in enumerate(organic, 1):
                    title = result.get("title", "")
                    snippet = result.get("snippet", "")
                    link = result.get("link", "")
                    
                    formatted_parts.append(f"{i}. {title}")
                    
                    if snippet:
                        # 截断过长的摘要
                        if len(snippet) > 200:
                            snippet = snippet[:200] + "..."
                        formatted_parts.append(f"   {snippet}")
                    
                    if link:
                        formatted_parts.append(f"   来源: {link}\n")
        
        # 4. 相关问题（related_questions）
        if "related_questions" in results and formatted_parts:
            questions = results["related_questions"][:3]  # 最多3个相关问题
            if questions:
                formatted_parts.append("\n💡 相关问题:")
                for q in questions:
                    if "question" in q:
                        formatted_parts.append(f"• {q['question']}")
        
        # 如果没有任何结果
        if not formatted_parts:
            return "未找到相关搜索结果。请尝试使用不同的关键词。"
        
        return "\n".join(formatted_parts)
    
    def get_raw_results(self, query: str) -> dict:
        """
        获取原始的 SerpApi 搜索结果（用于高级用户或调试）。
        
        参数:
            query: 搜索查询词
            
        返回:
            dict: SerpApi 返回的原始字典
        """
        try:
            from serpapi import GoogleSearch
            
            search = GoogleSearch({
                "q": query,
                "api_key": self.api_key,
                "num": 5,
                "hl": "zh-cn",
                "gl": "cn"
            })
            
            return search.get_dict()
            
        except Exception as e:
            return {"error": str(e)}



# --- 测试代码 ---
if __name__ == '__main__':
    import sys
    from pathlib import Path
    
    # 添加项目根目录到 Python 路径
    # 从当前文件向上找到项目根目录
    current_file = Path(__file__).resolve()
    project_root = current_file.parent.parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    
    # 现在可以使用绝对导入
    from dotenv import load_dotenv
    from reAct.tools.search_tool import SearchTool
    
    # 加载环境变量
    load_dotenv()
    
    print("=" * 70)
    print(" " * 20 + "SerpApi 搜索工具测试")
    print("=" * 70)
    
    # 初始化工具
    try:
        tool = SearchTool()
        print(f"✅ 搜索工具初始化成功")
        print(f"📝 工具描述: {tool.to_prompt_string()}\n")
    except ValueError as e:
        print(f"❌ 初始化失败:\n{e}")
        exit(1)
    
    # 测试查询列表
    test_queries = [
        "华为最新款手机价格",
        "Python 编程语言",
        "北京今天天气",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'=' * 70}")
        print(f"测试 {i}/{len(test_queries)}: {query}")
        print("=" * 70)
        
        result = tool.execute(query=query)
        print(result)
        
        if i < len(test_queries):
            input("\n按回车键继续下一个测试...")
    
    print(f"\n{'=' * 70}")
    print("✅ 所有测试完成！")
    print("=" * 70)
