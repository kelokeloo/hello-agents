# Plan-and-Resolve Agent

一个基于**规划-执行（Plan-and-Resolve）**范式的智能 Agent 实现。

## 概述

Plan-and-Resolve Agent 采用了"先规划，后执行"的策略，与传统的 reAct 范式（逐步思考和行动）不同，它会在一开始就生成完整的执行计划，然后按顺序执行每个步骤。

### 核心特点

- **一次性规划**：使用 LLM 生成完整的执行计划（JSON 格式）
- **顺序执行**：按计划逐步执行，每个步骤调用一个工具
- **结果综合**：汇总所有步骤的执行结果，生成最终答案
- **工具复用**：完全兼容 reAct 的工具系统

### 与 reAct 的对比

| 特性 | reAct | Plan-and-Resolve |
|------|-------|------------------|
| 决策方式 | 迭代式思考-行动 | 一次性规划 + 顺序执行 |
| LLM 调用次数 | N 次（每步一次） | 2 次（Plan + Synthesize） |
| 灵活性 | 高 - 可动态调整 | 低 - 按计划执行 |
| 可预测性 | 低 - 每步都不确定 | 高 - 计划可见 |
| 适用场景 | 探索性、不确定的任务 | 结构化、步骤明确的任务 |

## 安装

确保已安装项目依赖：

```bash
pip install -r requirements.txt
```

**注意**：需要安装 `pydantic` 库用于数据验证。

## 快速开始

### 基础使用

```python
from plan_resolve import PlanAgent
from utils.model.model import HelloAgentsLLM
from reAct.tools.search_tool.tool import SearchTool

# 初始化
llm = HelloAgentsLLM()
tools = [SearchTool()]
agent = PlanAgent(llm=llm, tools=tools, verbose=True)

# 执行任务
answer = agent.run("华为最新款手机多少钱？")
print(answer)
```

### 运行示例

```bash
cd plan_resolve/examples
python basic_usage.py
```

## 工作流程

Plan-and-Resolve Agent 的工作流程分为三个阶段：

### 1. Planning（规划阶段）

使用 LLM 生成结构化的执行计划：

```json
{
  "steps": [
    {
      "step_id": 1,
      "thought": "需要搜索华为最新款手机的信息",
      "tool_name": "search",
      "parameters": {"query": "华为最新款手机价格"},
      "depends_on": []
    }
  ]
}
```

**计划格式说明：**
- `step_id`: 步骤编号（从 1 开始）
- `thought`: 步骤的思考过程
- `tool_name`: 要使用的工具名称
- `parameters`: 工具参数（可选）
- `depends_on`: 依赖的步骤 ID 列表（可选）

### 2. Execution（执行阶段）

按顺序执行计划中的每个步骤：

```
步骤 1: search
  思考: 需要搜索华为最新款手机的信息
  参数: {'query': '华为最新款手机价格'}
  结果: 华为 Mate 70 Pro 是目前的最新款...
✅ 步骤 1 执行成功
```

### 3. Resolution（综合阶段）

使用 LLM 汇总所有步骤的执行结果，生成最终答案：

```
华为最新款手机是 Mate 70 Pro，价格为 6999 元起...
```

## 架构设计

### 核心组件

```
plan_resolve/
├── agent.py          # PlanAgent - 主协调器
├── planner.py        # Planner - 计划生成器
├── executor.py       # Executor - 计划执行器
├── parser.py         # PlanParser - JSON 解析器
├── prompt.py         # PlannerPromptTemplate - 提示词模板
├── schemas.py        # 数据结构定义
├── memory.py         # PlanMemory - 执行历史管理
└── examples/         # 使用示例
```

### 核心类

#### PlanAgent

主协调器，协调整个 Plan-and-Resolve 流程。

```python
agent = PlanAgent(
    llm=HelloAgentsLLM(),
    tools=[SearchTool()],
    max_planning_retries=3,  # 最大规划重试次数
    verbose=True             # 是否打印详细信息
)

# 执行任务
answer = agent.run("用户问题")

# 重置状态
agent.reset()
```

#### Planner

使用 LLM 生成执行计划。

```python
from plan_resolve import Planner

planner = Planner(llm, tools, verbose=True)
plan = planner.generate_plan("用户目标", max_retries=3)
```

#### Executor

按顺序执行计划中的每个步骤。

```python
from plan_resolve import Executor

executor = Executor(tools, llm, verbose=True)
result = executor.execute_plan(plan)
```

#### 数据结构

```python
from plan_resolve import ExecutionPlan, PlanStep, ExecutionResult, StepStatus

# 计划步骤
step = PlanStep(
    step_id=1,
    thought="需要搜索信息",
    tool_name="search",
    parameters={"query": "华为手机"}
)

# 执行计划
plan = ExecutionPlan(
    objective="查询华为手机价格",
    steps=[step]
)

# 执行结果
result = ExecutionResult(
    success=True,
    plan=plan,
    final_answer="华为最新款手机...",
    total_steps=1,
    completed_steps=1,
    failed_steps=0
)
```

## 工具开发

Plan-and-Resolve 完全复用 reAct 的 `BaseTool` 接口，现有工具无需修改即可使用。

### 创建自定义工具

```python
from reAct.tools.base import BaseTool

class MyCustomTool(BaseTool):
    name = "my_tool"
    description = "我的自定义工具"
    parameters = {
        "input": {
            "type": "string",
            "description": "输入参数",
            "required": True
        }
    }

    def execute(self, **kwargs) -> str:
        # 实现工具逻辑
        return f"执行结果: {kwargs['input']}"

# 使用工具
tool = MyCustomTool()
agent = PlanAgent(llm, tools=[tool], verbose=True)
```

## 错误处理

Plan-and-Resolve Agent 具有完善的错误处理机制：

### 1. 计划生成失败

- 自动重试（最多 3 次）
- 提供错误信息给 LLM 重新生成
- 如果所有尝试都失败，返回明确的错误信息

### 2. 工具执行失败

- 标记步骤为 FAILED
- 记录错误信息
- 继续执行后续步骤
- 在最终答案中说明失败情况

### 3. 工具不存在

- 立即标记步骤为 FAILED
- 返回明确的错误信息

## 适用场景

### 推荐使用 Plan-and-Resolve

- 任务结构清晰，步骤明确
- 需要提前向用户展示执行计划
- 批量处理多个独立任务
- 注重执行效率

### 推荐使用 reAct

- 任务不明确，需要边做边调整
- 需要根据中间结果改变策略
- 探索性任务，如调试、诊断
- 用户希望看到完整的思考过程

## 测试

测试各个模块：

```bash
# 测试数据结构
python -m plan_resolve.schemas

# 测试解析器
python -m plan_resolve.parser

# 测试提示词模板
python -m plan_resolve.prompt

# 测试记忆管理
python -m plan_resolve.memory
```

## 进阶使用

### 查看执行历史

```python
agent = PlanAgent(llm, tools, verbose=True)
agent.run("任务1")
agent.run("任务2")

# 获取所有计划
all_plans = agent.memory.get_all_plans()

# 获取最新计划
latest_plan = agent.memory.get_latest_plan()
```

### 自定义提示词模板

```python
from plan_resolve.prompt import PlannerPromptTemplate

# 创建自定义模板
template = PlannerPromptTemplate(tools)
system_prompt = template.build_system_prompt()
user_prompt = template.build_user_prompt("用户目标")
```

### 直接使用组件

```python
from plan_resolve import Planner, Executor

# 只生成计划，不执行
planner = Planner(llm, tools, verbose=True)
plan = planner.generate_plan("用户目标")

# 手动执行计划
executor = Executor({t.name: t for t in tools}, llm, verbose=True)
result = executor.execute_plan(plan)
```

## 常见问题

### Q: 如何调整计划生成的重试次数？

A: 在创建 PlanAgent 时设置 `max_planning_retries` 参数：

```python
agent = PlanAgent(llm, tools, max_planning_retries=5)
```

### Q: 如何关闭详细日志？

A: 设置 `verbose=False`：

```python
agent = PlanAgent(llm, tools, verbose=False)
```

### Q: 计划生成失败怎么办？

A: PlanAgent 会自动重试。如果所有尝试都失败，会返回明确的错误信息。可以尝试：
1. 简化任务描述
2. 增加重试次数
3. 检查工具描述是否清晰

### Q: 如何处理步骤依赖？

A: 在计划的 `depends_on` 字段中指定依赖的步骤 ID：

```json
{
  "step_id": 2,
  "thought": "分析步骤1的结果",
  "tool_name": "analyze",
  "depends_on": [1]
}
```

## 许可证

本项目遵循项目根目录的许可证。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 相关资源

- [reAct Agent](../reAct/) - 基于 reAct 范式的 Agent 实现
- [Claude Agent SDK 文档](../docs/claudeAgentSDK/) - Claude Agent SDK 使用指南
- [HelloAgentsLLM](../utils/model/model.py) - LLM 客户端实现
- [BaseTool 接口](../reAct/tools/base.py) - 工具基类定义
