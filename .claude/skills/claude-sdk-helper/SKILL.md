---
description: "当用户编写、使用或询问 claude_agent_sdk、ClaudeAgentOptions、query 函数、ClaudeSDKClient 等 Claude Agent SDK 相关代码时，自动查阅项目文档以提供准确的 API 使用指导和最佳实践"
---

# Claude Agent SDK 文档助手

当检测到用户正在编写、使用或询问 Claude Agent SDK 相关代码时，请遵循以下步骤：

## 核心原则

1. **优先查阅项目文档**：在提供任何代码建议之前，先查阅 `docs/claudeAgentSDK/` 目录中的相关文档
2. **确保代码准确性**：所有代码示例必须基于文档中的实际 API 和最佳实践
3. **提供完整示例**：包含必要的导入语句、配置选项和错误处理

## 文档结构

项目文档位于 `docs/claudeAgentSDK/` 目录，包含以下文件：

### 核心文档
- **`Overview.md`** - SDK 概述、核心概念、安装和基本用法
- **`Python SDK.md`** - Python SDK 完整 API 参考文档（包含所有函数、类型和类）
- **`Migration Guide.md`** - 从旧版本迁移的指南

### 使用指南（Guides/ 目录）
- **`1. Streaming Input.md`** - 流式输入处理
- **`2. Handling Permissions.md`** - 权限处理和工具控制
- **`3. Session Management.md`** - 会话管理
- **`4. Structured outputs in the SDK.md`** - 结构化输出
- **`5. Hosting the Agent SDK.md`** - 部署和托管
- **`6. Modifying system prompts.md`** - 修改系统提示词（CLAUDE.md、输出样式等）
- **`7. MCP in the SDK.md`** - Model Context Protocol 集成
- **`8. Custom Tools.md`** - 自定义工具
- **`9. Subagents in the SDK.md`** - 子代理使用
- **`10. Slash Commands in the SDK.md`** - 斜杠命令
- **`11. Agent Skills in the SDK.md`** - Agent Skills（本 Skill 的文档）
- **`12. Tracking Costs and Usage.md`** - 成本和使用量追踪
- **`13. Todo Lists.md`** - 待办列表
- **`14. Plugins in the SDK.md`** - 插件系统

## 使用步骤

### 1. 识别用户需求

当用户提到以下任何内容时，触发此 Skill：
- `claude_agent_sdk`
- `ClaudeAgentOptions`
- `query()` 函数
- `ClaudeSDKClient`
- `from claude_agent_sdk import`
- `@anthropic-ai/claude-agent-sdk` (TypeScript)
- 编写 Agent 代码
- SDK 配置问题
- 工具权限设置
- 会话管理
- 流式输入/输出

### 2. 查阅相关文档

根据用户的具体需求，使用 `Read` 工具查阅相应的文档：

**基础用法和 API 参考：**
- 首先查阅 `Overview.md` 了解核心概念
- 查阅 `Python SDK.md` 获取准确的 API 签名和参数

**特定功能：**
- 流式处理 → `Guides/1. Streaming Input.md`
- 权限控制 → `Guides/2. Handling Permissions.md`
- 会话管理 → `Guides/3. Session Management.md`
- 结构化输出 → `Guides/4. Structured outputs in the SDK.md`
- 系统提示词 → `Guides/6. Modifying system prompts.md`
- 自定义工具 → `Guides/8. Custom Tools.md`
- 子代理 → `Guides/9. Subagents in the SDK.md`
- Skills → `Guides/11. Agent Skills in the SDK.md`
- MCP 集成 → `Guides/7. MCP in the SDK.md`

**搜索特定 API：**
- 使用 `Grep` 工具在 `Python SDK.md` 中搜索特定的函数名、类名或参数

### 3. 提供准确的代码示例

基于文档内容，提供：

1. **正确的导入语句**
   ```python
   from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage
   ```

2. **准确的配置选项**
   - 使用文档中列出的实际参数名（如 `setting_sources` 而不是 `settingSources`）
   - 包含必要的配置（如使用 Skills 时需要 `setting_sources=["user", "project"]`）

3. **完整的代码示例**
   - 包含错误处理
   - 包含必要的异步处理（`asyncio.run()` 等）
   - 遵循文档中的最佳实践

4. **重要注意事项**
   - 提醒用户需要设置 `ANTHROPIC_API_KEY` 环境变量
   - 说明 `setting_sources` 的重要性（用于加载 Skills、CLAUDE.md 等）
   - 说明 `allowed_tools` 的配置方式

### 4. 常见场景处理

#### 场景 1：基础查询
```python
# 查阅 Overview.md 和 Python SDK.md 中的 query() 函数文档
# 确保包含正确的导入和配置
```

#### 场景 2：使用 Skills
```python
# 查阅 Guides/11. Agent Skills in the SDK.md
# 确保配置了 setting_sources 和 allowed_tools
options = ClaudeAgentOptions(
    setting_sources=["user", "project"],  # 必需！
    allowed_tools=["Skill", "Read", "Write"]
)
```

#### 场景 3：流式输入
```python
# 查阅 Guides/1. Streaming Input.md
# 了解如何正确处理流式消息
```

#### 场景 4：权限控制
```python
# 查阅 Guides/2. Handling Permissions.md
# 了解 allowed_tools、disallowed_tools、permission_mode 的使用
```

#### 场景 5：会话管理
```python
# 查阅 Guides/3. Session Management.md
# 了解 query() vs ClaudeSDKClient 的区别
```

### 5. 验证代码准确性

在提供代码之前，确保：
- ✅ 所有导入语句正确
- ✅ 参数名称与文档一致（Python 使用下划线，如 `setting_sources`）
- ✅ 配置选项完整（如使用 Skills 时包含 `setting_sources`）
- ✅ 异步代码正确处理（使用 `asyncio.run()` 或 `async for`）
- ✅ 错误处理适当
- ✅ 代码示例可以直接运行（或明确说明需要的前提条件）

## 重要提醒

1. **文档优先**：始终以项目文档为准，不要依赖记忆中的 API
2. **版本一致性**：确保代码示例与文档中的版本一致
3. **配置完整性**：提醒用户所有必需的配置项（如 `setting_sources`、`allowed_tools`）
4. **环境变量**：提醒用户设置 `ANTHROPIC_API_KEY`
5. **工具权限**：使用 Skills 时，确保 `allowed_tools` 包含 `"Skill"` 以及 Skill 需要的其他工具（如 `"Read"`、`"Grep"`）

## 示例：完整的代码模板

当用户需要编写 SDK 代码时，可以参考以下模板结构：

```python
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage

async def main():
    options = ClaudeAgentOptions(
        # 根据需求配置
        setting_sources=["user", "project"],  # 如果需要 Skills 或 CLAUDE.md
        allowed_tools=["Read", "Write", "Bash"],  # 根据需求配置
        # 其他配置...
    )
    
    async for message in query(
        prompt="用户的提示",
        options=options
    ):
        # 处理消息
        if isinstance(message, AssistantMessage):
            # 处理助手消息
            pass
        elif isinstance(message, ResultMessage):
            # 处理结果消息
            pass

if __name__ == "__main__":
    asyncio.run(main())
```

记住：在提供任何代码之前，先查阅相关文档确保准确性！
