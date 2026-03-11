from abc import ABC, abstractmethod
from prompts.systemPrompt import SYSTEM_PROMPT_TEMPLATE
from typing import List
from tools.base import Tool
from string import Template
import platform
class LlmClient(ABC):
    def __init__(self,memory:List,tools:List[Tool],model:str):
        self.memory = memory
        self.tools = tools
        self.model = model
        self.platform =platform.system()
        self.system_prompt = SYSTEM_PROMPT_TEMPLATE

    @abstractmethod
    def chat(self,message,stream = False):
        pass
    @abstractmethod
    def _clear_session_memory(self):
        pass
    def _render_system_prompt(self):
        tools_desc = [tool.to_schema() for tool in self.tools]
        self.render_system_prompt = Template(self.system_prompt).substitute(tools=tools_desc,user_platform=self.platform)