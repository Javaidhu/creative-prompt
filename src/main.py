import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any

# Import the strategies from the 'strategies' module
from .strategies import ChatRequest
from .strategies.base_strategy import BasePromptStrategy
from .strategies.expert_solution_strategy import ExpertSolutionStrategy
from .strategies.solution_formatter_strategy import SolutionFormatterStrategy
from .strategies.solution_validator_strategy import SolutionValidatorStrategy

# --- Application Setup ---
app = FastAPI(
    title="Creative Story Generator API",
    description="An advanced API using a 6-Step Prompting Framework to generate and validate creative stories.",
    version="1.0.0",
)

# --- Pydantic Models for API I/O ---
class StoryRequest(BaseModel):
    """Request model for generating a story."""
    idea: str = Field(...)

class StoryResponse(BaseModel):
    """Response model for a generated story."""
    story: str
    validation: Dict[str, Any]

from .llm_service import call_llm

# --- API Endpoint ---
@app.post("/generate-story", response_model=StoryResponse)
async def generate_story(request: StoryRequest):
    """
    Generates a creative story based on a user's idea using a chained prompt strategy.
    
    **6-Step Prompting Framework in action:**
    1.  **User Input:** The user provides a story `idea`.
    2.  **Base + Expert Prompting:** A `BasePromptStrategy` is wrapped by an `ExpertSolutionStrategy` to create the initial instruction set.
    3.  **Format Enforcement:** The result is wrapped by a `SolutionFormatterStrategy` to demand a JSON output.
    4.  **LLM Call (Generation):** The combined prompt is sent to the (mock) LLM to generate the story.
    5.  **Validation Prompting:** A `SolutionValidatorStrategy` creates a new prompt to verify the generated story's quality and format.
    6.  **LLM Call (Validation):** The validation prompt is sent to the (mock) LLM to get a quality score.
    """
    try:
        # --- Steps 2 & 3: Chain the generation strategies ---
        # Start with the base, then layer on the expert and formatter
        base_strategy = BasePromptStrategy()
        expert_strategy = ExpertSolutionStrategy(base_strategy=base_strategy)
        formatter_strategy = SolutionFormatterStrategy(base_strategy=expert_strategy)

        # Build the final prompt for generation
        generation_prompt_request = formatter_strategy.build_prompt(user_prompt=request.idea)

        # --- Step 4: Call the LLM to generate the story ---
        generated_json_str = await call_llm(generation_prompt_request)
        
        # In a real app, you'd have robust error handling and JSON parsing
        try:
            generated_data = json.loads(generated_json_str)
            story_text = generated_data.get("story", "Error: Story not found in response.")
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="Failed to decode story response from LLM.")

        # --- Step 5: Create the validation prompt ---
        validator_strategy = SolutionValidatorStrategy()
        validation_prompt_request = validator_strategy.build_prompt(
            user_prompt=request.idea,
            solution=generated_json_str
        )

        # --- Step 6: Call the LLM to validate the solution ---
        validation_json_str = await call_llm(validation_prompt_request)
        
        try:
            validation_data = json.loads(validation_json_str)
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="Failed to decode validation response from LLM.")

        # --- Return the final, validated response ---
        return StoryResponse(story=story_text, validation=validation_data)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"ValueError occurred: {str(e)}")
    except Exception as e:
        # Catch-all for any other unexpected errors
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")

@app.get("/", include_in_schema=False)
def read_root():
    return {"message": "Welcome to the Creative Story Generator API. Visit /docs for documentation."}