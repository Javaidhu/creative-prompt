import os
import google.generativeai as genai
from dotenv import load_dotenv
from src.strategies import ChatRequest

# Load environment variables from .env file
load_dotenv()

async def call_llm(prompt_request: ChatRequest) -> str:
    """
    Calls the Google Gemini LLM with the given prompt request.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set.")

    genai.configure(api_key=api_key)

    # Convert ChatRequest messages to Gemini format
    gemini_messages = []
    for message in prompt_request.messages:
        role = "user" if message["role"] == "user" else "model" # Gemini uses 'user' and 'model'
        gemini_messages.append({"role": role, "parts": [message["content"]]})

    # Initialize the model with specified parameters
    generation_config = {
        "temperature": prompt_request.temperature,
        "top_p": prompt_request.top_p,
        "top_k": prompt_request.top_k,
        "max_output_tokens": prompt_request.max_output_tokens,
    }

    safety_settings = [
        {
            "category": "HARM_CATEGORY_HARASSMENT",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE"
        },
        {
            "category": "HARM_CATEGORY_HATE_SPEECH",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE"
        },
        {
            "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE"
        },
        {
            "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
            "threshold": "BLOCK_MEDIUM_AND_ABOVE"
        },
    ]

    model = genai.GenerativeModel(
        model_name=prompt_request.model,
        generation_config=generation_config,
        safety_settings=safety_settings
    )

    try:
        response = await model.generate_content_async(gemini_messages)
        # Assuming the response structure, adjust if needed
        return response.text
    except Exception as e:
        print(f"Error calling Gemini LLM: {e}")
        raise
