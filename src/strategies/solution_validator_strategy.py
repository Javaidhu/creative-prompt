from . import SystemPromptStrategy, ChatRequest
from typing import Any

class SolutionValidatorStrategy(SystemPromptStrategy):
    """
    This strategy is used to validate a generated solution.
    It takes the original user prompt and the generated solution
    and creates a new prompt to ask a language model to validate it.
    """
    def build_prompt(self, *, user_prompt: str, solution: str, **kwargs: Any) -> ChatRequest:
        """
        Constructs a prompt to validate a given solution against the original request.

        Args:
            user_prompt: The original user request.
            solution: The generated solution to be validated.
            **kwargs: Additional keyword arguments.

        Returns:
            A new ChatRequest object for the validation task.
        """
        chat_request = super().build_prompt(**kwargs)
        
        # Add the system message for validation
        system_message = self.get_system_message()
        chat_request.add_message(role="system", content=system_message)
        
        # Construct the user message for the validation model
        validation_user_prompt = (
            f"Original User Prompt: '{user_prompt}'\n\n"
            f"Generated Solution: '{solution}'\n\n"
            "Please analyze the solution based on the original prompt and the criteria in the system message. "
            "Does the story have a clear beginning, middle, and end? Is it creative and engaging? "
            "Is the JSON format correct?"
        )
        chat_request.add_message(role="user", content=validation_user_prompt)
        
        return chat_request

    def get_system_message(self) -> str:
        """
        Provides instructions for the validation model.
        """
        return (
            "You are a meticulous editor and quality assurance expert. Your task is to validate a generated text based on a set of criteria. "
            "The user will provide an original prompt and a generated solution. "
            "Your response must be a JSON object with two keys: 'is_valid' (a boolean) and 'reason' (a string explaining your decision). "
            "A valid solution must be a well-formed JSON object with a 'story' key, and the story itself must be a complete narrative with a clear structure. "
            "For example: {\"is_valid\": true, \"reason\": \"The story is well-structured and creative, and the JSON format is correct.\"}"
        )
