from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from typing import List, Dict, Any

class ChatRequest(BaseModel):
    """
    Represents a chat request to the language model.
    """
    model: str = "gemini-1.5-pro"
    messages: List[Dict[str, str]] = Field(default_factory=list)
    temperature: float = 0.5
    top_p: float = 1.0
    top_k: int = 32
    max_output_tokens: int = 8192
    stream: bool = False

    def add_message(self, role: str, content: str):
        """Adds a message to the chat history."""
        self.messages.append({"role": role, "content": content})

class SystemPromptStrategy(ABC):
    """
    Abstract base class for a system prompt strategy.
    This defines the interface for building and handling prompts.
    """
    def __init__(self, base_strategy: 'SystemPromptStrategy' = None):
        self._base_strategy = base_strategy

    @abstractmethod
    def build_prompt(self, **kwargs: Any) -> ChatRequest:
        """
        Builds the full prompt to be sent to the language model.
        Subclasses must implement this method.
        """
        if self._base_strategy:
            return self._base_strategy.build_prompt(**kwargs)
        return ChatRequest()

    def get_system_message(self) -> str:
        """
        Returns the specific system message for this strategy layer.
        """
        return ""
