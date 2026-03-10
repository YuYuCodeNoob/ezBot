from .base import Tool
from typing import Any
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