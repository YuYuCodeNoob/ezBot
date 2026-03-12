from .base import Tool

class BashTool(Tool):
    @property
    def name(self):
        return "bash"

    @property
    def description(self):
        return "Executes a bash command. Usage: bash(command='your bash command here')"

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The bash command to execute."
                }
            },
            "required": ["command"]
        }

    def execute(self, command:str,**kwargs):
        import subprocess
        try:
            result = subprocess.run(command)
            if result.returncode != 0:
                return f"Command executed successfully: {command}"
            else:
                return f"Command fail {command}"
        except subprocess.CalledProcessError as e:
            return f"Error executing command: {e.output}"