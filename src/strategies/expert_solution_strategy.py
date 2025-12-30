from . import SystemPromptStrategy, ChatRequest
from typing import Any

class ExpertSolutionStrategy(SystemPromptStrategy):
    """
    This strategy refines the prompt by adding an 'expert' persona.
    It builds on a base strategy, adding a layer of specialized instruction.
    """
    def build_prompt(self, **kwargs: Any) -> ChatRequest:
        """
        Builds on the base prompt by adding an expert's perspective.
        It retrieves the prompt from the base strategy and appends its
        own system message to refine the instructions.

        Args:
            **kwargs: Arguments to be passed to the base strategy's build_prompt.

        Returns:
            The modified ChatRequest with the added expert system message.
        """
        if not self._base_strategy:
            raise ValueError("ExpertSolutionStrategy requires a base strategy.")
            
        chat_request = self._base_strategy.build_prompt(**kwargs)
        
        # Add the expert system message to the end of the prompt history
        expert_message = self.get_system_message()
        chat_request.add_message(role="system", content=expert_message)
        
        return chat_request

    def get_system_message(self) -> str:
        """
        Provides the expert-level instructions. This message is appended
        after the user prompt and initial system message.
        """
        return (
            "As an expert, your goal is to produce a solution that is not just correct, but exemplary. "
            "Consider the underlying intent of the user's request. Your story should have a clear beginning, middle, and end. "
            "Introduce a moment of conflict or tension, and resolve it in a satisfying way. "
            "The final output should be a complete, self-contained narrative."
        )
