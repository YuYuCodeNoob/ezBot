# MiniAgent CLI 设计文档

## 一、需求概述

- 实现类似Claude Code的命令行交互Agent
- 使用Python实现，代码控制在5000行以内
- 基于现有代码基础扩展

## 二、文件结构

```
src/
├── __init__.py              # 包入口，版本信息
├── main.py                  # CLI入口脚本
├── core/                    # 核心层
│   ├── __init__.py
│   ├── llm/                 # LLM客户端
│   │   ├── __init__.py
│   │   ├── base.py         # 抽象基类
│   │   ├── ollama_client.py
│   │   ├── openai_client.py
│   │   └── factory.py
│   ├── agent/              # Agent引擎
│   │   ├── __init__.py
│   │   └── engine.py
│   └── session/            # 会话管理
│       ├── __init__.py
│       └── manager.py
├── tools/                   # Tools层
│   ├── __init__.py
│   ├── base.py            # Tool基类
│   ├── registry.py        # 工具注册表
│   └── fileSystem.py      # 文件系统工具
├── prompts/                 # Prompts层
│   ├── __init__.py
│   └── systemPrompt.py    # 系统提示词
└── cli/                    # CLI层
    ├── __init__.py
    └── interface.py       # CLI接口
```

## 三、核心模块接口设计

### 3.1 LLM客户端抽象 (`src/core/llm/`)

#### base.py - 抽象基类和数据类

```python
# 数据类
@dataclass
class Message:
    role: str           # "system", "user", "assistant", "tool"
    content: str
    tool_call_id: Optional[str] = None
    tool_name: Optional[str] = None

@dataclass
class ToolCall:
    id: str
    name: str
    arguments: Dict[str, Any]

@dataclass
class Response:
    content: str
    tool_calls: Optional[List[ToolCall]] = None

# 抽象基类
class LLMClient(ABC):
    @abstractmethod
    def chat(self, messages: List[Message], tools: Optional[List[Dict]] = None,
             model: Optional[str] = None, stream: bool = False) -> Response:
        pass

    @abstractmethod
    def chat_stream(self, messages: List[Message], tools: Optional[List[Dict]] = None):
        """流式响应生成器"""
        pass
```

#### ollama_client.py - Ollama实现

```python
class OllamaClient(LLMClient):
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen3:8b")
    def chat(self, messages, tools=None, model=None, stream=False) -> Response
    def chat_stream(self, messages, tools=None) -> Generator[Response, None, None]
```

#### openai_client.py - OpenAI实现

```python
class OpenAIClient(LLMClient):
    def __init__(self, api_key: str, base_url: Optional[str] = None, model: str = "gpt-4")
    def chat(self, messages, tools=None, model=None, stream=False) -> Response
    def chat_stream(self, messages, tools=None) -> Generator[Response, None, None]
```

#### factory.py - 工厂类

```python
class LLMFactory:
    @staticmethod
    def create(provider: str, **kwargs) -> LLMClient:
        """创建LLM客户端"""
        # provider: "ollama" | "openai"
```

---

### 3.2 Agent引擎 (`src/core/agent/`)

#### engine.py - 核心引擎

```python
@dataclass
class AgentConfig:
    max_iterations: int = 100           # 最大迭代次数
    max_tool_calls_per_iteration: int = 10
    tool_call_timeout: int = 60         # 工具调用超时(秒)
    system_prompt: str = ""              # 系统提示词
    model: str = "qwen3:8b"             # 模型名称

@dataclass
class AgentContext:
    """Agent执行上下文"""
    user_input: str
    messages: List[Message] = field(default_factory=list)
    tool_results: List[Dict[str, Any]] = field(default_factory=list)
    iteration: int = 0

class AgentEngine:
    def __init__(self, llm_client: LLMClient, tools: List[Tool], config: AgentConfig)

    def run(self, user_input: str) -> str:
        """
        执行单轮对话
        返回: 最终答案字符串
        """

    def run_stream(self, user_input: str) -> Generator[str, None, None]:
        """
        流式执行对话
        生成: 逐步输出的字符串
        """

    # 内部方法
    def _call_llm(self, context: AgentContext) -> Response
    def _is_final_answer(self, response: Response) -> bool
    def _extract_final_answer(self, response: Response) -> str
    def _execute_tools(self, tool_calls: List[ToolCall]) -> List[Dict]
```

---

### 3.3 会话管理 (`src/core/session/`)

#### manager.py - 会话管理器

```python
@dataclass
class Session:
    id: str
    created_at: datetime
    updated_at: datetime
    messages: List[Message]
    metadata: Dict[str, Any]

    def add_message(self, role: str, content: str, **kwargs)
    def to_dict(self) -> Dict

class SessionManager:
    def create_session(self, session_id: Optional[str] = None) -> Session
    def get_session(self, session_id: str) -> Optional[Session]
    def delete_session(self, session_id: str) -> bool
    def list_sessions(self) -> List[Dict]
    def get_current_session(self) -> Optional[Session]
    def set_current_session(self, session_id: str)
```

---

### 3.4 工具系统 (`src/tools/`)

#### base.py - 工具基类（现有）

```python
class Tool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """工具名称"""

    @property
    @abstractmethod
    def description(self) -> str:
        """工具描述"""

    @property
    @abstractmethod
    def parameters(self) -> Dict:
        """JSON Schema参数定义"""

    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """执行工具"""

    def to_schema(self) -> Dict:
        """转换为函数调用schema"""
```

#### registry.py - 工具注册表

```python
class ToolRegistry:
    def register(self, tool: Tool)
    def register_all(self, tools: List[Tool])
    def get(self, name: str) -> Tool
    def list_tools(self) -> List[Tool]
    def get_schemas(self) -> List[Dict]
    def clear(self)

# 全局注册表
_global_registry: ToolRegistry

def get_registry() -> ToolRegistry
def register_tool(tool: Tool)
```

#### fileSystem.py - 文件系统工具（现有扩展）

```python
class ListDirTool(Tool):      # 列出目录
class ReadFileTool(Tool):    # 读取文件
class WriteFileTool(Tool):   # 写入文件
class EditFileTool(Tool):    # 编辑文件
class CreateFileTool(Tool):  # 创建文件
```

---

### 3.5 提示词 (`src/prompts/`)

#### systemPrompt.py - 系统提示词（现有）

```python
SYSTEM_PROMPT_TEMPLATE: str  # 模板字符串

def get_system_prompt(**kwargs) -> str:
    """填充模板获取系统提示词"""
```

---

### 3.6 CLI接口 (`src/cli/`)

#### interface.py - CLI主入口

```python
@click.group()
@click.option('--provider', default='ollama', help='LLM provider (ollama/openai)')
@click.option('--model', default='qwen3:8b', help='Model name')
@click.pass_context
def cli(ctx, provider, model):
    """MiniAgent - Claude-like AI Agent CLI"""
    # 初始化LLM客户端、Agent引擎、工具注册表

@cli.command()
@click.argument('prompt')
@click.option('--stream/--no-stream', default=False, help='Enable streaming output')
@click.pass_context
def chat(ctx, prompt, stream):
    """Send a prompt to the agent"""
    # 调用agent.run()或agent.run_stream()，输出结果

@cli.command()
@click.option('--system', '-s', help='Set system prompt')
@click.pass_context
def repl(ctx, system):
    """Start interactive REPL mode"""
    # 交互式对话循环
    # 支持 Ctrl+C 退出
    # 支持多行输入（空行结束）

@cli.command()
def session():
    """Session management"""
    # 子命令: session list, session new, session delete, session show

@cli.command()
def tools():
    """List available tools"""
    # 列出所有已注册工具及其描述
```

---

## 四、主入口

### main.py - 程序入口

```python
#!/usr/bin/env python
"""MiniAgent CLI Entry Point"""

from cli import cli

if __name__ == "__main__":
    cli()
```

---

## 五、使用方式

```bash
# 安装依赖
pip install click ollama openai

# 交互式对话
python -m src.main repl

# 单次对话
python -m src.main chat "列出当前目录文件"

# 指定模型
python -m src.main --model llama3 chat "hello"

# 使用OpenAI
python -m src.main --provider openai --model gpt-4 chat "hello"
```

---

## 六、代码行数估算

| 模块 | 文件 | 行数 |
|------|------|------|
| **LLM层** | | ~250 |
| | base.py | 60 |
| | ollama_client.py | 70 |
| | openai_client.py | 70 |
| | factory.py | 30 |
| | __init__.py | 20 |
| **Agent引擎** | | ~150 |
| | engine.py | 140 |
| | __init__.py | 10 |
| **会话管理** | | ~100 |
| | manager.py | 90 |
| | __init__.py | 10 |
| **Tools层** | | ~300 |
| | base.py | 28 |
| | fileSystem.py | 168 |
| | registry.py | 60 |
| | __init__.py | 30 |
| **Prompts** | | ~60 |
| | systemPrompt.py | 55 |
| | __init__.py | 5 |
| **CLI** | | ~100 |
| | interface.py | 90 |
| | __init__.py | 10 |
| **入口** | main.py | 20 |
| **总计** | | **~980行** |
