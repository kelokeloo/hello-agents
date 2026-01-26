# Project Context

## Purpose

This is a demonstration and educational project showcasing how to build intelligent agents using Claude Agent SDK and various AI agent paradigms. The project contains multiple agent implementations that demonstrate different patterns and architectures for building AI-powered assistants.

**Key Goals:**
- Demonstrate reAct (Reasoning + Acting) paradigm for agent implementation
- Provide modular, extensible agent architecture examples
- Showcase tool-based agent patterns with real-world integrations
- Serve as learning material for building intelligent agents with Claude

## Tech Stack

**Core Language & Frameworks:**
- Python 3.x
- anthropic >= 0.34.0 (Claude Agent SDK)
- OpenAI Python SDK (for OpenAI-compatible APIs)

**Dependencies:**
- requests >= 2.31.0 (HTTP client)
- tavily-python >= 0.3.0 (Travel planning search)
- python-dotenv >= 1.0.0 (Environment management)
- google-search-results >= 2.4.2 (SerpApi integration)

**LLM Providers:**
- Zhipu AI (GLM models: glm-4-plus, glm-4.7)
- OpenAI-compatible APIs

**External Services:**
- SerpApi (Google Search integration)
- Tavily API (Travel/planning search)

## Project Conventions

### Code Style

**General Guidelines:**
- Object-oriented design with clear class hierarchies
- Type hints used throughout for better code clarity
- Chinese language docstrings for main documentation (demonstrates multilingual support)
- Clear separation of concerns across modules

**Naming Conventions:**
- Classes: `PascalCase` (e.g., `ReActAgent`, `BaseTool`, `HelloAgentsLLM`)
- Functions/Methods: `snake_case` (e.g., `execute_step`, `parse_action`)
- Constants: `UPPER_SNAKE_CASE` (environment variables)
- Private methods: prefixed with underscore (e.g., `_execute_tool`)

**File Organization:**
- Each major component gets its own directory (e.g., `reAct/`, `utils/`, `Travel_Planning/`)
- Tools are organized as folders with `__init__.py` for clean imports
- Examples kept in dedicated `examples/` directories

### Architecture Patterns

**reAct Paradigm:**
The project implements the reAct (Reasoning + Acting) pattern with a three-step loop:
1. **Thought**: LLM analyzes current situation and plans next action
2. **Action**: Execute a tool with specific parameters
3. **Observation**: Capture tool result and feed back to LLM

**Key Architectural Components:**

1. **Modular Agent Structure** (`reAct/`):
   - `agent.py`: Core ReActAgent class orchestrating the thought-action-observation loop
   - `parser.py`: ReActParser for extracting structured data from LLM output
   - `memory.py`: ConversationMemory for managing dialogue history
   - `prompt.py`: PromptTemplate for dynamic prompt generation
   - `tools/`: Extensible tool system with BaseTool abstraction

2. **Tool Abstraction**:
   ```python
   class BaseTool(ABC):
       name: str
       description: str
       parameters: Dict[str, Dict]
       def execute(**kwargs) -> str
   ```

3. **LLM Abstraction Layer**:
   - `HelloAgentsLLM`: Unified interface for OpenAI-compatible APIs
   - Supports streaming responses
   - Configurable via environment variables

**Design Principles:**
- Modularity: Each component has a single responsibility
- Extensibility: New tools added by inheriting BaseTool
- Loose coupling: Components interact through interfaces
- Testability: Each module can be tested independently

### Testing Strategy

**Current Approach:**
- Test files included (e.g., `reAct/test_modules.py`)
- `if __name__ == '__main__'` blocks in modules for manual testing
- Verbose mode for debugging and development

**Testing Conventions:**
- Modules include test code at the bottom of files
- Agent supports `verbose=True` parameter for detailed execution logs
- Example code in `examples/` directories for validation

### Git Workflow

**Branching:**
- Main branch: `main`
- Feature branches: Descriptive names (e.g., `kelokeloo/plan-and-resolve`)
- Target branch for PRs: `main`

**Commit Convention:**
- Uses conventional commits format (observed from history):
  - `feat:` for new features
  - `build:` for build/config changes
  - `skills:` for skill-related changes

## Domain Context

**Intelligent Agents & AI Assistants:**
This project operates in the domain of AI agent development, specifically:
- **reAct Agents**: Agents that combine reasoning and acting in a loop
- **Tool Use**: Agents that can call external tools/APIs to accomplish tasks
- **Travel Planning**: Domain-specific application for travel assistance
- **Web Search**: Integration with search APIs for information retrieval

**Key Concepts:**
- **Thought-Action-Observation Loop**: The core reAct pattern
- **Tool Calling**: The ability to invoke external functions
- **Conversation Memory**: Maintaining context across interactions
- **Prompt Engineering**: Designing effective prompts for agent behavior

## Important Constraints

**API Requirements:**
- Zhipu AI API key (or compatible OpenAI-style endpoint) required
- SerpApi key required for search functionality
- Tavily API key required for travel planning features

**Configuration:**
- Environment variables must be set via `export` for some components
- `.env` file supported via `python-dotenv`
- Timeout configuration (default: 60 seconds)

**Runtime Constraints:**
- Maximum iterations limit (default: 10) to prevent infinite loops
- Token limits (default: 2048 max_tokens)
- No `.env` file support for Claude Agent SDK components (must use export)

**Language:**
- Primary documentation in Chinese (reflects target audience)
- Code comments and docstrings support multilingual content

## External Dependencies

**LLM Services:**
- **Zhipu AI (智谱AI)**: Primary LLM provider
  - Base URL: `https://open.bigmodel.cn/api/paas/v4/`
  - Models: `glm-4-plus`, `glm-4.7`
  - Env vars: `ZAI_API_KEY`, `ZAI_BASE_URL`, `ZAI_MODEL`, `ZAI_TIMEOUT`

- **Anthropic API**: For Claude Agent SDK examples
  - Env vars: `ANTHROPIC_AUTH_TOKEN`/`ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL`
  - Model: `GLM-4.7` (when using compatible endpoint)

**Search & Data Services:**
- **SerpApi**: Google Search results
  - Env var: `SERP_API_KEY`
  - Used by: `reAct/tools/search_tool/`
  - Free tier: 100 searches/month

- **Tavily API**: Travel and planning search
  - Env var: `TAVILY_API_KEY`
  - Used by: `Travel_Planning/` module

**Project Structure:**
```
harrisburg/
├── reAct/              # Modular reAct Agent (recommended)
├── Travel_Planning/    # Travel assistant (single file)
├── claude_agent_sdk_hello/  # Claude SDK examples
├── utils/              # Shared utilities
│   └── model/model.py  # HelloAgentsLLM client
└── docs/               # Additional documentation
```
