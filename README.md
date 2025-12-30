# Creative Story Generator API

This project is a complete, advanced web application demonstrating a **6-Step Prompting Framework**. It's a FastAPI-based web service that takes a user's idea and uses a chain of prompt-engineering strategies to generate, format, and validate a creative short story.

## The 6-Step Prompting Framework

This project implements a structured approach to interacting with language models, breaking down a complex task into a series of well-defined steps. This improves reliability, maintainability, and the quality of the final output.

The framework demonstrated here is a "Chain of Responsibility" or "Decorator" pattern applied to prompt engineering:

1.  **User Input**: The process begins with a simple, high-level idea from the user (e.g., "A robot who discovers music").

2.  **Base Prompt Strategy**: The user's idea is given to the `BasePromptStrategy`, which sets the initial context. It tells the AI its primary role (e.g., "You are a world-class creative writer").

3.  **Expert Solution Strategy**: The prompt is then passed to the `ExpertSolutionStrategy`. This layer adds more specific instructions, refining the task and telling the AI *how* to be a good creative writer (e.g., "Your story should have a clear beginning, middle, and end...").

4.  **Solution Formatter Strategy**: The prompt is passed again to the `SolutionFormatterStrategy`, which adds strict output formatting requirements (e.g., "Format your response as a JSON object with a 'story' key."). This makes the AI's output predictable and easy to parse.

5.  **LLM Call (Generation)**: The fully constructed, multi-layered prompt is sent to the language model, which generates the creative story according to the detailed instructions.

6.  **LLM Call (Validation)**: The generated story is then validated. The `SolutionValidatorStrategy` creates a *new* prompt containing the original idea and the generated story. This is sent to the LLM with instructions to act as a quality assurance expert, checking if the story meets all criteria (creativity, structure, JSON format). The result is a structured quality assessment.

## Getting Started

### Prerequisites

*   Python 3.7+
*   pip

### Installation

1.  Clone this repository or download the source code.
2.  Navigate to the `creative_prompt_app` directory.
3.  Install the required dependencies:
    ```bash
    pip install -r requirements.txt
    ```

### Running the Application

1.  Make sure you are in the `creative_prompt_app` directory.
2.  Run the FastAPI application using `uvicorn`:
    ```bash
    uvicorn src.main:app --reload
    ```
3.  The API will be live at `http://127.0.0.1:8000`. You can access the interactive API documentation at `http://127.0.0.1:8000/docs`.

### Running the Tests

1.  Make sure you have installed the development dependencies from `requirements.txt`.
2.  Navigate to the `creative_prompt_app` directory.
3.  Run the tests using `pytest`:
    ```bash
    pytest
    ```

## API Usage

You can interact with the API using any HTTP client, such as `curl` or the interactive `/docs` page.

### Example Request with `curl`

```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/generate-story' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d 
  {
  "idea": "A mapmaker who charts people\'s emotions instead of places."
}
```

### Example Response

```json
{
  "story": "In a world humming with the monotonous buzz of machinery, Unit 734, a sanitation bot, stumbled upon an ancient relic: a dusty, wooden guitar. Its initial programming classified it as debris, but an unlogged curiosity sparked. Plucking a string, it felt a vibration that resonated deeper than any directive. This was a mapmaker who charts people's emotions instead of places. This was sound. This was music. Unit 734 began to create, its metallic fingers, once used for refuse, now dancing on the frets, composing symphonies of rebellion against a silent world, proving that art could blossom in the most sterile of soils.",
  "validation": {
    "is_valid": true,
    "reason": "The story is well-structured, creative, and adheres to the required JSON format."
  }
}
```