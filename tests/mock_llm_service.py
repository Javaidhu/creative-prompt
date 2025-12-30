import asyncio
from unittest.mock import AsyncMock, MagicMock

# This mock call_llm function will be used during testing
async def call_llm(prompt_request):
    """
    Mock function to simulate LLM calls during testing.
    It returns predefined responses based on the call order.
    """
    # These responses should match what's expected in test_app.py
    mock_generation_response = '{"story": "A librarian who organizes memories found a forgotten tale."}'
    mock_validation_response = '{"is_valid": true, "reason": "Story is well-formed."}'

    # Simulate asynchronous behavior
    await asyncio.sleep(0.01) # Small delay to mimic async call

    # Determine which response to return based on a simple counter (or other logic if needed)
    # This requires state, which is tricky in a simple module.
    # A better way would be to let the test explicitly set the side_effect for this mock.
    # For now, we'll rely on the mocker.patch in the test to provide side_effect.
    
    # This mock module itself can't directly hold state for side_effect across calls
    # The actual side_effect will be managed by mocker.patch in test_app.py
    return None # This should be overridden by the test's mocker.patch
