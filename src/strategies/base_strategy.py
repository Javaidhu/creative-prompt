from . import SystemPromptStrategy, ChatRequest
from typing import Any

class BasePromptStrategy(SystemPromptStrategy):
    """
    The base strategy that initializes the prompt with a system message
    and the user's initial request.
    """
    def build_prompt(self, *, user_prompt: str, **kwargs: Any) -> ChatRequest:
        """
        Initializes the chat request with a system message and the user's prompt.
        
        Args:
            user_prompt: The initial prompt or query from the user.
            **kwargs: Additional keyword arguments.

        Returns:
            A ChatRequest object initialized with the system and user messages.
        """
        # Get the initial ChatRequest from the base or create a new one
        chat_request = super().build_prompt(**kwargs)
        
        # Add the system message for this layer
        system_message = self.get_system_message()
        if system_message:
            chat_request.add_message(role="system", content=system_message)
            
        # Add the user's core prompt
        chat_request.add_message(role="user", content=user_prompt)
        
        return chat_request

    def get_system_message(self) -> str:
        """
        Defines the initial, high-level instruction for the AI.
        """
        return (
            "You are a world-class creative writer, a master of evocative language and compelling narratives. "
            "Your task is to take a user's idea and transform it into a short, engaging story. "
            "Focus on vivid descriptions, strong character voice, and a clear narrative arc."
        )
