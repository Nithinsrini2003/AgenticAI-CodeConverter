import os
import google.generativeai as genai
from typing import Optional

class GeminiClient:
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-3-pro-preview"):
        if api_key is None:
            api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("Gemini API key not provided. Please set the GEMINI_API_KEY environment variable or pass the api_key argument.")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def generate(self, prompt: str) -> str:
        response = self.model.generate_content(prompt)
        return response.text
