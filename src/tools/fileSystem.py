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
        return "Reads the contents of a file. Usage: read_file(path='/path/to/file')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to read."
                }
            },
            "required": ["path"]
        }

    def execute(self, path:str,**kwargs:Any):
        try:
            with open(path, 'r') as f:
                return f.read()
        except Exception as e:
            return {"success": False, "error": str(e)}
class EditFileTool(Tool):
    @property
    def name(self):
        return "edit_file"

    @property
    def description(self):
        return "Edits the contents of a file. Usage: edit_file(path='/path/to/file', content='new content')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to edit."
                },
                "old_text": {
                    "type": "string",
                    "description": "The text to be replaced in the file."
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
            with open(path, 'r') as f:
                content = f.read()
            if old_text not in content:
                return f"Error: {old_text} not found in file: {path}"
            new_content = content.replace(old_text, new_text)
            with open(path, 'w') as f:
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
        return "Writes content to a file. Usage: write_file(path='/path/to/file', content='file content')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to write to."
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
            with open(path, 'w') as f:
                f.write(content)
            return f"Successfully wrote to {path}"
        except Exception as e:
            return f"Error writing to File {path} Error {e}"
class CreateFileTool(Tool):
    @property
    def name(self):
        return "create_file"

    @property
    def description(self):
        return "Creates an empty file. Usage: create_file(path='/path/to/file')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "The path to the file to create."
                }
            },
            "required": ["path"]
        }

    def execute(self, path:str,**kwargs:Any):
        try:
            path = os.path.abspath(path)
            Path(path).touch(exist_ok=True)
            return f"Successfully created {path}"
        except Exception as e:
            return f"Error creating File {path} Error {e}"