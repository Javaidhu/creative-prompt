from . import SystemPromptStrategy, ChatRequest
from typing import Any

class SolutionFormatterStrategy(SystemPromptStrategy):
    """
    This strategy adds instructions for formatting the final output.
    It's designed to be layered on top of other strategies to ensure
    the AI's response adheres to a specific structure.
    """
    def build_prompt(self, **kwargs: Any) -> ChatRequest:
        """
        Appends formatting instructions to the prompt built by the base strategy.

        Args:
            **kwargs: Arguments to be passed to the base strategy's build_prompt.

        Returns:
            The modified ChatRequest with formatting instructions.
        """
        if not self._base_strategy:
            raise ValueError("SolutionFormatterStrategy requires a base strategy.")
        
        chat_request = self._base_strategy.build_prompt(**kwargs)
        
        # Add the formatting system message
        formatting_message = self.get_system_message()
        chat_request.add_message(role="system", content=formatting_message)
        
        return chat_request

    def get_system_message(self) -> str:
        """
        Provides instructions on how the output should be structured.
        """
        return (
            "Format your response as a JSON object. The JSON object should have a single key, 'story', "
            "which contains the complete narrative. Do not include any other text or explanations outside of the JSON structure. "
            "For example: {\"story\": \"Once upon a time...\"}"
        )

