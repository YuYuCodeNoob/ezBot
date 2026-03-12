from typing import List
from client import LlmClient
from tools import ToolRegistry,Tool
import json
class AgentLoop:
    def __init__(self, llmClient:LlmClient, tools: ToolRegistry = None, max_tokens=4096, max_iterations=40):
        self.client = llmClient
        self.max_tokens = max_tokens
        self.max_iterations = max_iterations
        if tools is None:
            self.tools = ToolRegistry()
            self.__register_tools()
        else:
            self.tools = tools
        self.client.update_tools(self.tools)
    def __register_tools(self):
        tool_subclasses = Tool.__subclasses__()
        for tool_class in tool_subclasses:
            tool_instance = tool_class()
            self.tools.register_tool(tool_instance)
    def __run_loop(self,user_input:str):
        for _ in range(self.max_iterations):
            response = self.client.chat(user_input,stream=True)
            resp_json = json.loads(response)
            if resp_json.get("final_answer"):
                print(f"\nFinal answer: {resp_json['final_answer']}")
                print("The task Done")
                break
            elif resp_json.get("action"):
                tool_name = resp_json["action"]
                action_input = resp_json["action_input"]
                user_input = self.tools.execute(tool_name,**action_input)
        print("Agent loop ended. The task may be not finished")
    def process(self,user_input:str):
        self.__run_loop(user_input)