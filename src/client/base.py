from abc import ABC, abstractmethod
from prompts.systemPrompt import SYSTEM_PROMPT_TEMPLATE
from typing import List
from tools import ToolRegistry
from string import Template
import platform
import os

class LlmClient(ABC):
    def __init__(self,memory:List,tools:ToolRegistry,model:str):
        self.memory = memory
        self.tools = tools
        self.model = model
        self.platform = platform.system()
        self.system_prompt = SYSTEM_PROMPT_TEMPLATE
        self.working_dir = os.getcwd()

    @abstractmethod
    def chat(self,message,stream = False):
        pass
    @abstractmethod
    def _clear_session_memory(self):
        pass
    def _render_system_prompt(self):
        tools_desc = self.tools.get_definitions()
        self.render_system_prompt = Template(self.system_prompt).substitute(
            tools=tools_desc,
            user_platform=self.platform,
            working_dir=self.working_dir
        )
    def update_tools(self,tools:ToolRegistry):
        self.tools = tools
        self._render_system_prompt()
    def set_working_dir(self, working_dir: str):
        """Set the working directory for this session."""
        self.working_dir = working_dir
        self._render_system_prompt()
    def load_conversation(self, conversation_history: List[dict]):
        """Load conversation history from session."""
        # Keep system prompt, add conversation history
        system_msg = self.memory[0] if self.memory and self.memory[0].get("role") == "system" else None
        self.memory.clear()
        if system_msg:
            self.memory.append(system_msg)
        self.memory.extend(conversation_history)