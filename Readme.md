# Hello Agents

本项目包含多个智能体（Agent）演示案例，展示如何使用 Claude Agent SDK 构建智能助手应用。

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

使用 `export` 命令设置环境变量（**注意**：需要在运行程序前设置，不支持 `.env` 文件）：

```bash
# Anthropic API 配置
export ANTHROPIC_BASE_URL=https://open.bigmodel.cn/api/anthropic
export ANTHROPIC_AUTH_TOKEN=your-anthropic-api-key-here
export ANTHROPIC_MODEL=GLM-4.7
export ANTHROPIC_DEFAULT_OPUS_MODEL=GLM-4.7
export ANTHROPIC_DEFAULT_SONNET_MODEL=GLM-4.7
export ANTHROPIC_DEFAULT_HAIKU_MODEL=GLM-4.7
export CLAUDE_CODE_SUBAGENT_MODEL=GLM-4.7
```

**注意**：
- 所有环境变量必须通过 `export` 命令设置，不支持 `.env` 文件
- 代码优先使用 `ANTHROPIC_AUTH_TOKEN`，也支持 `ANTHROPIC_API_KEY` 作为备选环境变量名

### 3. 运行各个 Demo

#### reAct - 模块化 reAct Agent 智能体 ⭐ 推荐

基于 reAct（Reasoning + Acting）范式的模块化智能体，具有完善的架构设计。

**特性：**
- 🎯 模块化设计，易于扩展
- 🔧 支持自定义工具
- 📝 完整的文档和示例
- 🚀 使用项目统一的 HelloAgentsLLM

**环境变量配置**（在 `.env` 文件中）：
```bash
ZAI_API_KEY=your-api-key
ZAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
ZAI_MODEL=glm-4-plus
```

**快速开始**：
```bash
cd reAct
python quick_start.py
```

**详细文档**：
```bash
# 查看完整文档
cat reAct/README.md

# 运行示例
python reAct/examples/basic_usage.py
```

#### Travel_Planning - 智能旅行助手

**环境变量配置**（运行前需要设置）：
```bash
# Tavily API 配置（用于景点搜索）
export TAVILY_API_KEY=your-tavily-api-key-here
```

**运行**：
```bash
cd Travel_Planning
python main.py
```

#### claude_agent_adk_hello - Claude Agent SDK 基础示例

```bash
cd claude_agent_adk_hello
python main.py
```

## 项目说明

本项目包含多个智能体实现方案，展示不同的架构和设计模式。

### 项目结构

```
hello_agents/
├── reAct/                      # ⭐ 模块化 reAct Agent（推荐）
│   ├── agent.py               # 核心 Agent 类
│   ├── parser.py              # 输出解析器
│   ├── memory.py              # 对话历史管理
│   ├── prompt.py              # 提示词模板
│   ├── tools/                 # 工具模块
│   │   ├── base.py           # 工具基类
│   │   └── search_tool/      # 搜索工具
│   ├── examples/             # 使用示例
│   └── README.md             # 详细文档
├── Travel_Planning/           # 旅行助手（单文件实现）
├── claude_agent_sdk_hello/   # Claude Agent SDK 示例
└── utils/                     # 通用工具
    └── model/                # LLM 客户端
        └── model.py          # HelloAgentsLLM 类
```

### 主要技术栈

- **LLM 客户端**：
  - `HelloAgentsLLM`：统一的 LLM 接口，兼容 OpenAI API
  - `anthropic` Python SDK：用于 Claude Agent SDK 示例
- **Agent 范式**：
  - reAct（Reasoning + Acting）：推理与行动结合
  - Tool Use：工具调用能力
- **开发框架**：
  - 模块化设计，易于扩展
  - 面向对象编程
  - 完善的类型提示

### 推荐学习路径

1. **入门**：先运行 `claude_agent_sdk_hello` 了解基本概念
2. **进阶**：学习 `Travel_Planning` 了解 reAct 范式的单文件实现
3. **深入**：研究 `reAct/` 目录下的模块化实现，这是生产级的架构设计
