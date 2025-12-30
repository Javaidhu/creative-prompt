import pytest
from fastapi.testclient import TestClient
import sys
import os
from unittest.mock import AsyncMock, MagicMock

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.main import app
from src.strategies.base_strategy import BasePromptStrategy
from src.strategies.expert_solution_strategy import ExpertSolutionStrategy
from src.strategies.solution_formatter_strategy import SolutionFormatterStrategy
from src.strategies.solution_validator_strategy import SolutionValidatorStrategy

# --- Test Setup ---
@pytest.fixture(scope="module")
def client():
    """
    Creates a TestClient for the FastAPI app.
    """
    with TestClient(app) as test_client_instance:
        yield test_client_instance

# --- Unit Tests for Prompt Strategies ---

def test_base_prompt_strategy():
    """Tests that the BasePromptStrategy correctly initializes a prompt."""
    strategy = BasePromptStrategy()
    user_prompt = "A cat who can talk."
    chat_request = strategy.build_prompt(user_prompt=user_prompt)

    assert len(chat_request.messages) == 2
    assert chat_request.messages[0]["role"] == "system"
    assert "world-class creative writer" in chat_request.messages[0]["content"]
    assert chat_request.messages[1]["role"] == "user"
    assert chat_request.messages[1]["content"] == user_prompt

def test_expert_solution_strategy():
    """Tests that the ExpertSolutionStrategy layers its message correctly."""
    base_strategy = BasePromptStrategy()
    expert_strategy = ExpertSolutionStrategy(base_strategy=base_strategy)
    user_prompt = "A time-traveling historian."
    chat_request = expert_strategy.build_prompt(user_prompt=user_prompt)

    assert len(chat_request.messages) == 3
    assert chat_request.messages[0]["role"] == "system"
    assert chat_request.messages[1]["role"] == "user"
    assert chat_request.messages[2]["role"] == "system"
    assert "expert" in chat_request.messages[2]["content"]

def test_solution_formatter_strategy():
    """Tests that the SolutionFormatterStrategy adds JSON formatting instructions."""
    base_strategy = BasePromptStrategy()
    formatter_strategy = SolutionFormatterStrategy(base_strategy=base_strategy)
    user_prompt = "A detective who is a ghost."
    chat_request = formatter_strategy.build_prompt(user_prompt=user_prompt)

    assert len(chat_request.messages) == 3
    assert chat_request.messages[2]["role"] == "system"
    assert "Format your response as a JSON object" in chat_request.messages[2]["content"]

def test_full_strategy_chain():
    """Tests the full chain of generation strategies."""
    base = BasePromptStrategy()
    expert = ExpertSolutionStrategy(base_strategy=base)
    formatter = SolutionFormatterStrategy(base_strategy=expert)
    user_prompt = "An artist who can paint dreams."
    chat_request = formatter.build_prompt(user_prompt=user_prompt)

    assert len(chat_request.messages) == 4
    assert chat_request.messages[0]["role"] == "system" # Base
    assert chat_request.messages[1]["role"] == "user"   # User
    assert chat_request.messages[2]["role"] == "system" # Expert
    assert chat_request.messages[3]["role"] == "system" # Formatter
    assert "JSON object" in chat_request.messages[3]["content"]

def test_solution_validator_strategy():
    """Tests the validation strategy's prompt construction."""
    strategy = SolutionValidatorStrategy()
    user_prompt = "A chef who cooks emotions."
    solution = "{\"story\": \"The chef served a dish of pure joy.\"}"
    chat_request = strategy.build_prompt(user_prompt=user_prompt, solution=solution)

    assert len(chat_request.messages) == 2
    assert chat_request.messages[0]["role"] == "system"
    assert "You are a meticulous editor" in chat_request.messages[0]["content"]
    assert chat_request.messages[1]["role"] == "user"
    assert user_prompt in chat_request.messages[1]["content"]
    assert solution in chat_request.messages[1]["content"]

# --- Integration Test for FastAPI Endpoint ---

@pytest.mark.asyncio
async def test_generate_story_endpoint_success(client, mocker, monkeypatch):
    """
    Tests the /generate-story endpoint for a successful response by mocking the LLM calls.
    """
    # Use monkeypatch to set GEMINI_API_KEY for the duration of the test
    monkeypatch.setenv("GEMINI_API_KEY", "dummy_gemini_api_key")

    # Mock genai.configure to prevent actual API key validation during tests
    mocker.patch('src.llm_service.genai.configure', return_value=None)

    # Mock the LLM service's call_llm function directly where it's used in main.py
    mock_generation_response = '{"story": "A librarian who organizes memories found a forgotten tale."}'
    mock_validation_response = '{"is_valid": true, "reason": "Story is well-formed."}'

    mocker.patch('src.main.call_llm', side_effect=[
        mock_generation_response,
        mock_validation_response
    ])

    response = client.post("/generate-story", json={"idea": "A librarian who organizes memories."})

    if response.status_code != 200:
        print(f"Response detail: {response.json().get('detail')}")

    assert response.status_code == 200
    data = response.json()
    assert "story" in data
    assert "validation" in data
    assert "librarian who organizes memories" in data["story"]
    assert data["validation"]["is_valid"] is True
    assert data["validation"]["reason"] == "Story is well-formed."

def test_generate_story_endpoint_no_idea(client):
    """Tests the endpoint's validation for missing input."""
    response = client.post("/generate-story", json={})
    assert response.status_code == 422 # Unprocessable Entity

def test_root_endpoint(client):
    """Tests the root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Creative Story Generator API. Visit /docs for documentation."}