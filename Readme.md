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

本项目基于 Anthropic Claude API，使用 `anthropic` Python SDK 和 Claude Agent SDK 构建智能体应用。

主要技术栈：
- **LLM 客户端**：`anthropic` Python SDK
- **API 调用**：Anthropic Messages API 格式
- **Agent SDK**：Claude Agent SDK
