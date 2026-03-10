from abc import ABC, abstractmethod

class Tool(ABC):
    @abstractmethod
    def execute(self,**kargs):
        pass
    @property
    @abstractmethod
    def description(self):
        pass
    @property
    @abstractmethod
    def name(self):
        pass
    @property
    @abstractmethod
    def parameters(self):
        pass

    def to_schema(self):
        return {
            "type":"function",
            "function":{
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
                }
            }