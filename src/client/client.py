from .base import LlmClient
from ollama import Client
from typing import List
from tools.base import Tool
from tools import ToolRegistry
from string import Template
from openai import OpenAI
import platform
class OllamaClient(LlmClient):
    def __init__(self,memory : List,tools:ToolRegistry,client:Client,model:str="qwen3:8b"):
        super().__init__(memory=memory,tools=tools,model=model)
        self.client = Client()
        self.tools = tools
        self.platform = platform.system()

    def chat(self,msg:str,stream = False):
        message = {
            "role":"user",
            "content":msg
        }
        self.memory.append(message)
        resp = self.client.chat(model=self.model,messages=self.memory,stream=stream)
        full_resp = ""
        if stream:
            for chunk in resp:
                full_resp += chunk["message"]["content"]
                print(chunk["message"]["content"],end='',flush=True)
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
        super().__init__(memory,tools)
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
        # ----------------------
        # stream 模式
        # ----------------------
        if stream:
            for chunk in resp:
                delta = chunk.choices[0].delta

                if delta.content:
                    print(delta.content, end="", flush=True)
                    full_resp += delta.content

            print()
        # ----------------------
        # 非 stream 模式
        # ----------------------
        else:
            full_resp = resp.choices[0].message.content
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