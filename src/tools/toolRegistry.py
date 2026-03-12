from tools.base import Tool
class ToolRegistry:
    def __init__(self):
        self._tools:dict[str,Tool] = {}
        self.__register_builtin_tools()
    def register_tool(self, tool:Tool):
        self._tools[tool.name] = tool
    def unregister_tool(self,tool:Tool):
        self._tools.pop(tool,None)        
    def get_tool(self, name):
        return self._tools.get(name)
    def has(self, name):
        return name in self._tools
    @property
    def tools_name(self):
        return list(self._tools.keys())
    def get_definitions(self):
        return [tool.to_schema() for tool in self._tools.values()]
    def execute(self,name, **kwargs):
        _HINT = "\n\n[Analyze the error above and try a different approach.]"
        tool = self.get_tool(name)
        if not tool:
            return f"Error: Tool {name} not found in registry,Avaliable tools are: {', '.join(self.tools_name)}." + _HINT
        try:
            result = tool.execute(**kwargs)
            if isinstance(result,str) and result.startswith("Error:"):
                return result + _HINT
            return result
        except Exception as e:
            return f"Error executing {name}: {str(e)}" + _HINT
    def __len__(self):
        return len(self._tools)
    def __contains__(self, item):
        return item in self._tools
    def __register_builtin_tools(self):
        # Here you can register any built-in tools you want to include by default
        for tool_class in Tool.__subclasses__():
            tool_instance = tool_class()
            self.register_tool(tool_instance)