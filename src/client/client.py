from .base import LlmClient
from ollama import Client
from typing import List
from tools.base import Tool
from tools import ToolRegistry
from string import Template
from openai import OpenAI
import platform
import json

class OllamaClient(LlmClient):
    def __init__(self,memory : List,tools:ToolRegistry,model:str="qwen3:8b"):
        super().__init__(memory=memory,tools=tools,model=model)
        self.client = Client()
        self.tools = tools
        self.platform = platform.system()

    def _try_print_thought_stream(self, response: str, last_thought_len: list):
        """Try to extract and stream print thought from partial JSON response."""
        try:
            resp_json = json.loads(response)
            thought = resp_json.get("thought", "")
            if thought and len(thought) > last_thought_len[0]:
                new_thought = thought[last_thought_len[0]:]
                print(new_thought, end="", flush=True)
                last_thought_len[0] = len(thought)
        except json.JSONDecodeError:
            pass

    def chat(self,msg:str,stream = False):
        message = {
            "role":"user",
            "content":msg
        }
        self.memory.append(message)
        resp = self.client.chat(model=self.model,messages=self.memory,stream=stream)
        full_resp = ""
        last_thought_len = [0]  # Use list to allow modification in nested function
        thought_printed = False

        if stream:
            for chunk in resp:
                content = chunk["message"]["content"]
                full_resp += content

                # Try to stream print thought
                if not thought_printed:
                    try:
                        resp_json = json.loads(full_resp)
                        thought = resp_json.get("thought", "")
                        if thought:
                            print(f"\n💭 ", end="", flush=True)
                            print(thought, end="", flush=True)
                            thought_printed = True
                    except json.JSONDecodeError:
                        # Try partial JSON to find thought while streaming
                        if '"thought"' in full_resp:
                            import re
                            match = re.search(r'"thought"\s*:\s*"([^"]*)"', full_resp)
                            if match:
                                print(f"\n💭 {match.group(1)}", end="", flush=True)
                                thought_printed = True

            if not thought_printed:
                # Try once more at the end
                try:
                    resp_json = json.loads(full_resp)
                    thought = resp_json.get("thought", "")
                    if thought:
                        print(f"\n💭 {thought}")
                except:
                    pass

            print()
            # 我得考虑full_resp是加入memory还是
            self.memory.append({
                "role":"assistant",
                "content":full_resp
            })
            return full_resp
        else:
            self.memory.append({
                "role":"assistant",
                "content":resp['message']['content']
            })
            return resp['message']['content']
    def _clear_session_memory(self):
        self.memory.clear()
        self._render_system_prompt()
        self.memory.append({
            "role":"system",
            "content":self.render_system_prompt
        })
class OpenAiClient(LlmClient):
    def __init__(self,memory : List,tools:ToolRegistry,model,base_url,api_key):
        super().__init__(memory,tools,model)
        self.client = OpenAI(api_key=api_key,base_url=base_url)
        self.model = model
        self.tools = tools

    def chat(self, msg: str, stream=False):
        message = {
            "role": "user",
            "content": msg
        }
        self.memory.append(message)
        resp = self.client.chat.completions.create(model=self.model, messages=self.memory,stream=stream)
        full_resp = ""
        thought_printed = False

        # ----------------------
        # stream 模式
        # ----------------------
        if stream:
            for chunk in resp:
                delta = chunk.choices[0].delta

                if delta.content:
                    full_resp += delta.content

                    # Try to stream print thought
                    if not thought_printed:
                        import re
                        match = re.search(r'"thought"\s*:\s*"([^"]*)"', full_resp)
                        if match:
                            print(f"\n💭 {match.group(1)}", end="", flush=True)
                            thought_printed = True

            if not thought_printed:
                # Try once more at the end
                try:
                    resp_json = json.loads(full_resp)
                    thought = resp_json.get("thought", "")
                    if thought:
                        print(f"\n💭 {thought}")
                except:
                    pass

            print()
        # ----------------------
        # 非 stream 模式
        # ----------------------
        else:
            full_resp = resp.choices[0].message.content
            try:
                resp_json = json.loads(full_resp)
                thought = resp_json.get("thought", "")
                if thought:
                    print(f"\n💭 {thought}")
            except:
                pass
            print(full_resp)

        # ----------------------
        # 写入 assistant memory
        # ----------------------
        assistant_msg = {
            "role": "assistant",
            "content": full_resp
        }

        self.memory.append(assistant_msg)
        return full_resp
    def _clear_session_memory(self):
        self.memory.clear()
        self._render_system_prompt()
        self.memory.append({
            "role":"system",
            "content":self.render_system_prompt
        })