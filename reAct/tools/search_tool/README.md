# 搜索工具（Search Tool）

## 简介

搜索工具使用 **SerpApi** 为 reAct agent 提供真实的互联网搜索能力，可以查询最新信息、产品价格、天气、新闻等。

## 功能特性

- **真实搜索结果**：使用 SerpApi 获取 Google 搜索结果
- **自然语言查询**：直接使用自然语言描述搜索需求
- **结构化输出**：自动格式化搜索结果，包含标题、摘要、来源链接
- **多类型结果**：支持直接答案、知识图谱、有机搜索结果、相关问题等
- **中文优化**：默认使用中文界面和中国地区搜索

## 当前实现

**状态：** ✅ 生产就绪

使用 SerpApi 提供真实的搜索能力，支持：
- 📌 直接答案框（answer_box）
- 📚 知识图谱（knowledge_graph）
- 🔍 有机搜索结果（organic_results）
- 💡 相关问题（related_questions）

## 快速开始

### 1. 获取 API Key

访问 [SerpApi 官网](https://serpapi.com/users/sign_up) 注册账号，获取 API key。

**免费计划**：每月 100 次搜索（足够开发和测试使用）

### 2. 配置环境变量

在项目根目录的 `.env` 文件中添加：

```bash
SERP_API_KEY=your-serp-api-key-here
```

### 3. 安装依赖

```bash
pip install google-search-results
```

### 4. 使用搜索工具

```python
from dotenv import load_dotenv
from reAct.tools.search_tool import SearchTool

# 加载环境变量
load_dotenv()

# 创建搜索工具实例（自动从环境变量读取 API key）
try:
    search_tool = SearchTool()
    
    # 执行搜索
    result = search_tool.execute(query="华为最新款手机价格")
    print(result)
    
except ValueError as e:
    print(f"配置错误: {e}")
```

## 参数说明

| 参数名 | 类型 | 必需 | 描述 |
|--------|------|------|------|
| query | string | 是 | 搜索查询词 |

## 返回格式

返回 `str` 类型的搜索结果，包含：
- 相关信息摘要
- 具体数据（如价格、规格）
- 来源说明

## 使用示例

### 示例 1：基础搜索

```python
from reAct.tools.search_tool import SearchTool

search_tool = SearchTool()
result = search_tool.execute(query="人工智能发展趋势")
print(result)
```

**输出示例：**
```
📚 知识图谱:
【人工智能】
类型: 技术领域
人工智能（AI）是计算机科学的一个分支，致力于创建能够执行通常需要人类智能的任务的系统...

🔍 搜索结果:

1. 2024年人工智能发展趋势报告
   根据最新研究，2024年AI领域呈现出大模型普及化、多模态融合、行业深度应用等主要趋势...
   来源: https://example.com/ai-trends-2024

2. 人工智能技术突破与应用前景
   从ChatGPT到Sora，生成式AI正在改变各个行业的工作方式...
   来源: https://example.com/ai-breakthrough

💡 相关问题:
• 人工智能的应用领域有哪些？
• 人工智能会取代人类工作吗？
• 如何学习人工智能技术？
```

### 示例 2：查询实时信息

```python
result = search_tool.execute(query="今日沪深300指数")
print(result)
```

### 示例 3：获取原始数据

```python
# 高级用户可以获取原始的 JSON 数据
raw_data = search_tool.get_raw_results(query="Python 编程")
print(raw_data)
```

## 高级配置

### 自定义搜索参数

如果需要更多控制，可以直接使用 SerpApi：

```python
from serpapi import GoogleSearch

search = GoogleSearch({
    "q": "your query",
    "api_key": "your-key",
    "num": 10,           # 结果数量
    "hl": "zh-cn",       # 界面语言
    "gl": "cn",          # 地区
    "location": "Beijing, China",  # 具体位置
    "tbm": "nws"         # 搜索类型：nws=新闻, isch=图片, shop=购物
})

results = search.get_dict()
```

### 搜索类型说明

SerpApi 支持多种搜索类型，通过 `tbm` 参数控制：

| 参数值 | 搜索类型 | 说明 |
|--------|----------|------|
| (默认) | 网页搜索 | 常规 Google 搜索 |
| `nws` | 新闻搜索 | Google News |
| `isch` | 图片搜索 | Google Images |
| `shop` | 购物搜索 | Google Shopping |
| `vid` | 视频搜索 | Google Videos |

### 错误处理

```python
try:
    search_tool = SearchTool()
    result = search_tool.execute(query="test")
except ValueError as e:
    # API key 未配置
    print(f"配置错误: {e}")
except Exception as e:
    # 其他错误
    print(f"搜索失败: {e}")
```

## 测试工具

### 运行测试代码

```bash
cd reAct/tools/search_tool
python tool.py
```

这会执行几个测试查询，验证搜索功能是否正常。

### 在 reAct Agent 中测试

```bash
cd reAct
python quick_start.py
```

然后输入问题测试搜索功能：
- "华为最新款手机多少钱？"
- "今天北京的天气怎么样？"
- "人工智能最新进展"

## API 使用说明

### 免费额度

SerpApi 免费计划提供：
- ✅ 每月 100 次搜索
- ✅ 完整功能访问
- ✅ 适合开发和测试

### 付费计划

如需更多搜索次数，可升级付费计划：
- **开发者计划**：$50/月，5000 次搜索
- **生产计划**：$250/月，30000 次搜索

查看详情：https://serpapi.com/pricing

### 使用建议

1. **缓存结果**：对于相同查询，缓存结果避免重复调用
2. **限制频率**：避免短时间内大量请求
3. **错误处理**：妥善处理 API 限额和网络错误
4. **监控用量**：定期检查 API 使用情况

## 参考资源

- [SerpApi 官网](https://serpapi.com/)
- [SerpApi Python 文档](https://serpapi.com/integrations/python)
- [SerpApi API 文档](https://serpapi.com/search-api)
- [价格与计划](https://serpapi.com/pricing)
- [获取 API Key](https://serpapi.com/users/sign_up)

## 常见问题

### Q1: 没有 API key 能使用吗？

A: 不能。搜索工具需要 SerpApi 的 API key 才能工作。不过注册免费账号即可获得每月 100 次搜索额度。

### Q2: 如何查看剩余搜索次数？

A: 登录 [SerpApi Dashboard](https://serpapi.com/dashboard) 查看当前用量。

### Q3: 搜索失败怎么办？

A: 检查以下几点：
1. API key 是否正确配置
2. 是否安装了 `google-search-results` 包
3. 是否超过 API 使用限额
4. 网络连接是否正常

### Q4: 支持其他搜索引擎吗？

A: 当前使用 Google 搜索。SerpApi 也支持 Bing、Yahoo、DuckDuckGo 等，可以根据需要修改代码。

### Q5: 搜索结果是实时的吗？

A: 是的。SerpApi 提供的是 Google 的实时搜索结果。

## 更新日志

### v2.0.0 (2024-01-08)
- ✅ 集成 SerpApi 真实搜索
- ✅ 支持多种结果类型（答案框、知识图谱等）
- ✅ 优化输出格式，添加表情符号
- ✅ 完善错误处理
- ✅ 更新文档和示例
- ❌ 移除 Demo 模拟数据

### v1.0.0 (2024-01-08)
- ✅ 实现基础 Demo 版本
- ✅ 支持模拟搜索结果
