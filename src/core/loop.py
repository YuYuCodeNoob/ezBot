from typing import List
from client import LlmClient
from tools import ToolRegistry,Tool
import json
class AgentLoop:
    def __init__(self, llmClient:LlmClient, tools: ToolRegistry = None, max_tokens=4096, max_iterations=40):
        self.client = llmClient
        self.max_tokens = max_tokens
        self.max_iterations = max_iterations
        if tools is None or len(tools) == 0:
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
    def _parse_json_response(self, response: str):
        """Parse JSON from response.

        Supports:
        1. Single action: {"action": "...", "action_input": {...}}
        2. Multiple actions: {"actions": [{"action": "...", "action_input": {...}}, ...]}
        3. Final answer: {"final_answer": "..."}
        """
        return json.loads(response)

    def __run_loop(self,user_input:str):
        for _ in range(self.max_iterations):
            response = self.client.chat(user_input,stream=True)
            try:
                resp_json = self._parse_json_response(response)
            except json.JSONDecodeError as e:
                print(f"\nError parsing JSON: {e}")
                print("Response was:", response[:500])
                print("Retrying...")
                user_input = "Previous response was invalid JSON. Please respond with ONLY a valid JSON object."
                continue

            # Handle multiple actions
            if resp_json.get("actions"):
                results = []
                for action_item in resp_json["actions"]:
                    if action_item.get("final_answer"):
                        print(f"\nFinal answer: {action_item['final_answer']}")
                        print("The task Done")
                        return
                    tool_name = action_item.get("action")
                    action_input = action_item.get("action_input", {})
                    if tool_name:
                        result = self.tools.execute(tool_name, **action_input)
                        results.append(result)
                        print(f"\n[Tool: {tool_name}] {result[:200] if len(result) > 200 else result}")
                user_input = "\n".join(results)
                continue

            # Handle single action
            if resp_json.get("action"):
                tool_name = resp_json["action"]
                action_input = resp_json.get("action_input", {})
                user_input = self.tools.execute(tool_name, **action_input)
                continue

            # Handle final answer
            if resp_json.get("final_answer"):
                print(f"\nFinal answer: {resp_json['final_answer']}")
                print("The task Done")
                break

        print("Agent loop ended. The task may be not finished")
    def process(self,user_input:str):
        self.__run_loop(user_input)