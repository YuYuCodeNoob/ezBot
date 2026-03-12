from .base import Tool
from typing import Any
from pathlib import Path
import os
class ListDirTool(Tool):
    @property
    def name(self):
        return "list_dir"

    @property
    def description(self):
        return "Lists the contents of a directory. Usage: list_dir(path='/path/to/directory')"


    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to list the contents of."
                }
            },
            "required": ["path"]
        }

    def execute(self, path:str,**kwargs:Any):
        try:
            items = []
            for item in os.listdir(path):
                prefix = "📁" if os.path.isdir(os.path.join(path, item)) else "📄"
                items.append(f"{prefix} {item}")
            return '\n'.join(items)
        except Exception as e:
            return {"success": False, "error": str(e)}
class ReadFileTool(Tool):
    @property
    def name(self):
        return "read_file"

    @property
    def description(self):
        return "Reads the contents of a file. Returns error if file doesn't exist. Usage: read_file(path='/path/to/file')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to read. File must exist."
                }
            },
            "required": ["path"]
        }

    def execute(self, path:str,**kwargs:Any):
        try:
            if not os.path.exists(path):
                return f"Error reading File {path} Not exist"
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error reading File {path} Error {e}"
class EditFileTool(Tool):
    @property
    def name(self):
        return "edit_file"

    @property
    def description(self):
        return "Edits the contents of a file by replacing old_text with new_text. File must exist first. Usage: edit_file(path='/path/to/file', old_text='text to replace', new_text='new text')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to edit. File must exist."
                },
                "old_text": {
                    "type": "string",
                    "description": "The exact text to be replaced in the file."
                },
                "new_text":{
                    "type": "string",
                    "description": "The new text to replace the old text with."
                }
            },
            "required": ["path", "old_text", "new_text"]
        }

    def execute(self, path:str, old_text:str, new_text:str,**kwargs:Any):
        try:
            if not os.path.exists(path):
                return f"Error: File not found: {path}. Use create_file or write_file to create it first."
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            if old_text not in content:
                return f"Error: '{old_text}' not found in file: {path}"
            new_content = content.replace(old_text, new_text)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return f"Successfully edited {path}"
        except Exception as e:
            return f"Error editing File {path} Error {e}"
class WriteFileTool(Tool):
    @property
    def name(self):
        return "write_file"

    @property
    def description(self):
        return "Writes content to a file. Supports creating parent directories automatically. Usage: write_file(path='/path/to/file', content='file content')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to write to. Can include directory path - parent directories will be created automatically."
                },
                "content": {
                    "type": "string",
                    "description": "The content to write to the file."
                }
            },
            "required": ["path", "content"]
        }

    def execute(self, path:str, content:str,**kwargs:Any):
        try:
            # 自动创建父目录
            parent_dir = os.path.dirname(path)
            if parent_dir:
                os.makedirs(parent_dir, exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Successfully wrote to {path}"
        except Exception as e:
            return f"Error writing to File {path} Error {e}"
class CreateDirTool(Tool):
    @property
    def name(self):
        return "create_dir"

    @property
    def description(self):
        return "Creates an empty dir. Supports creating parent directories automatically. Usage: create_dir(path='/path/to/dir')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the dir to create. Can include directory path - parent directories will be created automatically."
                }
            },
            "required": ["path"]
        }

    def execute(self, path:str,**kwargs:Any):
        try:
            path = os.path.abspath(path)
            # 自动创建父目录
            parent_dir = os.path.dirname(path)
            if parent_dir:
                os.makedirs(parent_dir, exist_ok=True)
            Path(path).mkdir(exist_ok=True)
            return f"Successfully created {path}"
        except Exception as e:
            return f"Error creating Directory {path} Error {e}"