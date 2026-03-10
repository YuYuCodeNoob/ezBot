import sys
from pathlib import Path
from string import Template
from ollama import Client
import json
src_dir = Path(__file__).parent.parent
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))
from prompts import systemPrompt
from tools.fileSystem import ListDirTool
def test_system_prompt():
    tools = []
    list_dir_tool = ListDirTool()
    tools.append(list_dir_tool.to_schema())
    prompt = Template(systemPrompt.SYSTEM_PROMPT_TEMPLATE).substitute(tools=tools)
    return prompt
def test_llm_response():
    ollama_client = Client()
    tool_map = {}
    list_dir_tool = ListDirTool()
    tool_map[list_dir_tool.name] = list_dir_tool
    messages = [
        {
            "role": "system", 
            "content": test_system_prompt()
        }
    ]
    messages.append({
        "role": "user",
        "content": "请列出当前目录下的所有文件和文件夹。"
    })
    resp = ollama_client.chat(
        model = "qwen3:8b",
        messages=messages,
        stream=True
    )
    full_content = ""
    for chunk in resp:
        print(chunk['message']['content'], end='', flush=True)
        full_content += chunk['message']['content']
    result = test_function_calling(full_content)
    messages.append(
        {
            "role": "user",
            "content": f"工具执行结果:\n{result}\n请基于这个结果给出最终答案。"
        }
    )
    resp = ollama_client.chat(
        model = "qwen3:8b",
        messages = messages,
        stream=True
    )
    for chunk in resp:
        print(chunk['message']['content'], end='', flush=True)
def test_function_calling(resp:str):
    # This is a placeholder for testing the function calling based on the LLM response
    # You would parse the LLM response, identify the tool to call, and execute it with the provided parameters
    json_response = json.loads(resp)
    tool_name = json_response.get("action")
    action_input = json_response.get("action_input")
    tool_map = {}
    list_dir_tool = ListDirTool()
    tool_map[list_dir_tool.name] = list_dir_tool
    if tool_name in tool_map:
        tool = tool_map[tool_name]
        result = tool.execute(**action_input)
        print(f"\n\nTool execution result:\n{result}")
        return result
    else:
        print(f"Tool {tool_name} not found in tool map.")
if __name__ == "__main__":
    prompt = test_system_prompt()
    print(prompt)
    print("\n\nTesting LLM response...\n")
    test_llm_response()