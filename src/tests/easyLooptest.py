import sys
from pathlib import Path
from string import Template
from ollama import Client
import platform
import json
src_dir = Path(__file__).parent.parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))
from tools.fileSystem import ListDirTool,EditFileTool,ReadFileTool,WriteFileTool,CreateFileTool
from prompts.systemPrompt import SYSTEM_PROMPT_TEMPLATE
tools = [ListDirTool(),EditFileTool(),ReadFileTool(),WriteFileTool(),CreateFileTool()]
tool_map = {tool.name: tool for tool in tools}
def test_function_calling_with_LLM(job:str):
    ollama_client = Client()
    tool_schemas = [tool.to_schema() for tool in tools]
    system_prompt = Template(SYSTEM_PROMPT_TEMPLATE).substitute(tools=tool_schemas,user_platform=platform.system())
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": job
        }
    ]
    while True:
        resp = ollama_client.chat(model="qwen3:8b", messages=messages,stream=True)
        full_message = ""
        for chunk in resp:
            print(chunk['message']['content'], end='', flush=True)
            full_message += chunk['message']['content']
        json_response = json.loads(full_message)
        if json_response.get("action") is None:
            print("No action found in the response. Ending loop.")
            try:
                final_answer = json_response.get("final_answer")
                print(f"\nFinal Answer: {final_answer}")
                print(f"Thought: {json_response.get('thought')}")
                print("Agent has completed the task.")
            except Exception as e:
                print(f"Error parsing final answer: {e}")
            break
        else:
            action = json_response["action"]
            tool = tool_map.get(action)
            if tool is None:
                print(f"Tool {action} not found. Ending loop.")
                break
            try:
                calling_res = tool.execute(**json_response["action_input"])
            except Exception as e:
                calling_res = f"Error executing tool {action}: {e}"
            messages.append(
                {
                    "role": "user",
                    "content": f"工具执行结果:\n{calling_res}\n请基于这个结果继续执行。"
                }
            )
if __name__ == "__main__":
    test_function_calling_with_LLM("参考当前目录下的cpp快排程序，改写成python3的实现,并写入到文件中")