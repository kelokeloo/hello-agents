# reAct Agent 智能体

本模块实现了一个模块化、可扩展的 reAct（Reasoning + Acting）范式智能体。

## 📋 目录

- [核心概念](#核心概念)
- [架构设计](#架构设计)
- [工作流程](#工作流程)
- [模块说明](#模块说明)
- [快速开始](#快速开始)
- [扩展开发](#扩展开发)

---

## 🎯 核心概念

reAct 是一种将**推理（Reasoning）**与**行动（Acting）**相结合的智能体范式。它通过循环执行以下三个步骤来解决复杂任务：

### 1. **Thought（思考）**
智能体分析当前情况，制定下一步计划，或反思上一步结果。

**示例：**
```
Thought: 用户想知道华为最新手机的价格，我需要先搜索华为最新款手机的信息。
```

### 2. **Action（行动）**
智能体决定调用哪个工具，以及传递什么参数。

**示例：**
```
Action: search(query="华为最新款手机价格")
```

### 3. **Observation（观察）**
执行工具后获得的结果，作为下一轮思考的输入。

**示例：**
```
Observation: 华为 Mate 70 Pro 最新价格为 6999 元起，搭载麒麟 9100 芯片...
```

---

## 🏗️ 架构设计

### 模块结构

```
reAct/
├── __init__.py                 # 模块初始化，导出核心类
├── README.md                   # 本文档
├── agent.py                    # 核心 Agent 类，实现 reAct 循环
├── parser.py                   # 输出解析器，提取 Thought/Action
├── prompt.py                   # 提示词模板管理
├── memory.py                   # 对话历史管理
├── tools/                      # 工具模块目录
│   ├── __init__.py            # 工具模块初始化
│   ├── base.py                # 工具基类定义
│   └── search_tool/           # 搜索工具（文件夹形式）
│       ├── __init__.py
│       ├── tool.py            # 搜索工具实现
│       └── README.md          # 搜索工具文档
└── examples/                   # 示例代码
    └── basic_usage.py         # 基础使用示例
```

### 设计原则

1. **模块化**：每个功能独立成模块，便于测试和维护
2. **可扩展**：新增工具只需继承 `BaseTool` 类
3. **松耦合**：模块之间通过接口交互，降低依赖
4. **易用性**：提供简洁的 API，降低使用门槛

---

## 🔄 工作流程

```
┌─────────────────────────────────────────────────────────────┐
│                     1. 初始化阶段                             │
│  - 加载 LLM 客户端 (HelloAgentsLLM)                          │
│  - 注册工具函数 (SearchTool)                                 │
│  - 设置系统提示词                                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   2. 接收用户输入                             │
│  user_query = "华为最新款手机多少钱？"                        │
└─────────────────────────────────────────────────────────────┘
                            ↓
        ┌───────────────────────────────────────┐
        │        3. 主循环（最大 N 次）          │
        └───────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 1: Thought（思考阶段）                                  │
│  ────────────────────────────────────────────────────────   │
│  - 将历史对话发送给 LLM                                       │
│  - LLM 输出：                                                 │
│    Thought: 用户想查询手机价格，我需要先搜索华为最新手机      │
│    Action: search(query="华为最新款手机")                     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 2: Action（行动阶段）                                   │
│  ────────────────────────────────────────────────────────   │
│  - 解析 Action 字符串                                         │
│  - 提取工具名称：search                                       │
│  - 提取参数：query="华为最新款手机"                           │
│  - 执行工具：result = search_tool.execute(...)               │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Step 3: Observation（观察阶段）                              │
│  ────────────────────────────────────────────────────────   │
│  - 获取工具执行结果                                           │
│  - 格式化为：Observation: "华为 Mate 70 Pro..."              │
│  - 将观察结果添加到对话历史                                   │
└─────────────────────────────────────────────────────────────┘
                            ↓
                    ┌──────────────┐
                    │ 判断是否完成？│
                    └──────────────┘
                      /            \
                 否 /                \ 是
                   /                  \
                  ↓                    ↓
        ┌─────────────┐      ┌──────────────────┐
        │  继续循环    │      │  输出最终答案     │
        │  回到 Step 1 │      │  finish(answer)  │
        └─────────────┘      └──────────────────┘
```

---

## 📦 模块说明

### 1. `agent.py` - 核心 Agent 类

**职责：** 协调所有模块，实现 reAct 主循环

**核心方法：**
- `__init__(llm, tools, max_iterations)`: 初始化 agent
- `run(user_query)`: 执行完整的 reAct 推理流程
- `_execute_step()`: 执行单步 Thought-Action-Observation

**示例：**
```python
agent = ReActAgent(
    llm=HelloAgentsLLM(),
    tools=[SearchTool()],
    max_iterations=10
)
answer = agent.run("华为最新款手机多少钱？")
```

### 2. `parser.py` - 输出解析器

**职责：** 解析 LLM 输出，提取结构化信息

**核心方法：**
- `parse_thought(text)`: 提取 Thought 部分
- `parse_action(text)`: 提取 Action 和参数，返回 `(tool_name, kwargs)`
- `is_final_answer(text)`: 判断是否输出最终答案

**解析规则：**
```python
# 输入：
"""
Thought: 我需要搜索信息
Action: search(query="华为手机")
"""

# 输出：
thought = "我需要搜索信息"
tool_name, kwargs = "search", {"query": "华为手机"}
```

### 3. `prompt.py` - 提示词模板

**职责：** 管理系统提示词和历史格式化

**核心方法：**
- `build_system_prompt(tools)`: 动态生成系统提示词
- `format_history(history)`: 格式化对话历史

**提示词结构：**
```
你是一个智能助手，通过思考和行动解决问题。

# 可用工具：
- search(query: str): 在互联网上搜索信息

# 工作模式：
Thought: [你的思考]
Action: [tool_name(param="value")]

# 完成任务：
Action: finish(answer="最终答案")
```

### 4. `memory.py` - 对话历史管理

**职责：** 管理对话历史，支持增删改查

**核心方法：**
- `add_user_message(content)`: 添加用户消息
- `add_thought_action(thought, action)`: 添加思考和行动
- `add_observation(observation)`: 添加观察结果
- `get_formatted_history()`: 获取格式化历史
- `clear()`: 清空历史

**历史格式：**
```
用户: 华为最新款手机多少钱？

Thought: 需要搜索信息
Action: search(query="华为手机")

Observation: 华为 Mate 70 Pro...
```

### 5. `tools/base.py` - 工具基类

**职责：** 定义工具的统一接口

**核心属性：**
- `name`: 工具名称
- `description`: 工具描述
- `parameters`: 参数定义

**核心方法：**
- `execute(**kwargs)`: 执行工具，返回结果
- `to_prompt_string()`: 生成工具的提示词描述

**示例：**
```python
class SearchTool(BaseTool):
    name = "search"
    description = "在互联网上搜索信息"
    parameters = {
        "query": {
            "type": "string",
            "description": "搜索查询词",
            "required": True
        }
    }
    
    def execute(self, query: str) -> str:
        # 实现搜索逻辑
        return f"搜索结果：{query}"
```

### 6. `tools/search_tool/` - 搜索工具

**职责：** 提供互联网搜索能力

**当前实现：** ✅ 已集成 SerpApi，提供真实的 Google 搜索结果

**支持的结果类型：**
- 📌 直接答案框（answer_box）
- 📚 知识图谱（knowledge_graph）
- 🔍 有机搜索结果（organic_results）
- 💡 相关问题（related_questions）

**配置要求：** 需要设置 `SERP_API_KEY` 环境变量

---

## 🚀 快速开始

### 1. 环境配置

在 `.env` 文件中配置：

```bash
# 智谱AI配置（或其他兼容OpenAI接口的服务）
ZAI_API_KEY=your-api-key-here
ZAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
ZAI_MODEL=glm-4-plus
ZAI_TIMEOUT=60

# SerpApi 配置（搜索工具必需）
SERP_API_KEY=your-serp-api-key-here
```

**获取 API Keys:**
- **ZAI_API_KEY**: 智谱AI或其他兼容 OpenAI 的服务
- **SERP_API_KEY**: [SerpApi 免费注册](https://serpapi.com/users/sign_up)（每月 100 次搜索）

### 2. 基础使用

```python
import sys
sys.path.append('..')

from reAct.agent import ReActAgent
from reAct.tools.search_tool import SearchTool
from utils.model.model import HelloAgentsLLM

# 1. 初始化 LLM
llm = HelloAgentsLLM()

# 2. 创建工具
tools = [SearchTool()]

# 3. 创建 Agent
agent = ReActAgent(
    llm=llm,
    tools=tools,
    max_iterations=10
)

# 4. 运行
answer = agent.run("华为最新款手机多少钱？")
print(f"\n最终答案: {answer}")
```

### 3. 运行示例

```bash
cd reAct
python examples/basic_usage.py
```

---

## 🔧 扩展开发

### 添加新工具

#### Step 1: 创建工具文件夹

```bash
mkdir -p tools/calculator_tool
```

#### Step 2: 实现工具类

创建 `tools/calculator_tool/tool.py`：

```python
from ..base import BaseTool

class CalculatorTool(BaseTool):
    name = "calculator"
    description = "执行数学计算"
    parameters = {
        "expression": {
            "type": "string",
            "description": "数学表达式，如 '2 + 3 * 4'",
            "required": True
        }
    }
    
    def execute(self, expression: str) -> str:
        try:
            result = eval(expression)
            return f"计算结果: {expression} = {result}"
        except Exception as e:
            return f"计算错误: {e}"
```

#### Step 3: 导出工具

在 `tools/calculator_tool/__init__.py` 中：

```python
from .tool import CalculatorTool

__all__ = ['CalculatorTool']
```

#### Step 4: 使用新工具

```python
from reAct.tools.calculator_tool import CalculatorTool

agent = ReActAgent(
    llm=llm,
    tools=[SearchTool(), CalculatorTool()],
    max_iterations=10
)

answer = agent.run("计算 123 * 456 等于多少？")
```

---

## 📝 设计对比

### 与 Travel_Planning 的对比

| 方面 | Travel_Planning | 新 reAct 设计 |
|------|----------------|---------------|
| 结构 | 单文件（228行） | 多模块，职责清晰 |
| 工具管理 | 字典映射 | 面向对象，统一接口 |
| 提示词 | 硬编码字符串 | 动态生成，模板化 |
| 历史管理 | 简单列表 | 专门的 Memory 类 |
| LLM 集成 | 自定义 AnthropicClient | 使用项目统一的 HelloAgentsLLM |
| 扩展性 | 需修改主循环 | 只需添加新工具类 |
| 可测试性 | 低（耦合度高） | 高（模块独立） |
| 文档 | 无 | 完整的 README + 工具文档 |

---

## 🎓 核心优势

### 1. **模块化设计**
- 每个模块职责单一，易于理解和维护
- 可独立测试和调试

### 2. **高可扩展性**
- 新增工具只需继承 `BaseTool`
- 不需要修改核心 Agent 代码

### 3. **统一 LLM 接口**
- 使用项目统一的 `HelloAgentsLLM`
- 支持流式输出和详细日志

### 4. **工具文件夹组织**
- 每个工具一个文件夹
- 可存放工具文档、配置、测试

### 5. **完善的文档**
- 详细的 README
- 每个模块都有清晰的说明
- 丰富的使用示例

---

## 📊 执行流程示例

### 输入
```
用户: 华为最新款手机多少钱？如果打8折，价格是多少？
```

### 执行过程

```
--- 循环 1 ---
🧠 正在调用 glm-4-plus 模型...
✅ 大语言模型响应成功:
Thought: 用户想知道华为最新款手机的价格，以及打8折后的价格。首先我需要搜索华为最新款手机的信息和价格。
Action: search(query="华为最新款手机价格")

🔧 执行工具: search
📥 参数: {'query': '华为最新款手机价格'}
Observation: 华为 Mate 70 Pro 最新价格为 6999 元起...
==========================================

--- 循环 2 ---
🧠 正在调用 glm-4-plus 模型...
✅ 大语言模型响应成功:
Thought: 我已经知道华为 Mate 70 Pro 的价格是 6999 元。现在需要计算打8折后的价格：6999 × 0.8 = 5599.2 元。
Action: finish(answer="华为最新款手机 Mate 70 Pro 的价格为 6999 元起。如果打8折，价格约为 5599 元。")

✅ 任务完成！
==========================================

最终答案: 华为最新款手机 Mate 70 Pro 的价格为 6999 元起。如果打8折，价格约为 5599 元。
```

---

## 🔮 未来扩展

### 计划添加的功能

1. **更多工具**
   - Calculator（计算器）
   - Weather（天气查询）
   - Database（数据库查询）
   - API（REST API 调用）

2. **高级特性**
   - 工具链（多个工具组合使用）
   - 并行工具调用
   - 工具结果缓存
   - 错误重试机制

3. **性能优化**
   - 异步执行
   - 流式输出优化
   - Token 使用统计

4. **可观测性**
   - 详细的执行日志
   - 性能指标统计
   - 可视化执行轨迹

---

## 📄 许可证

本项目遵循 MIT 许可证。

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

如有问题，请参考：
- [基础使用示例](examples/basic_usage.py)
- [工具开发指南](#添加新工具)
