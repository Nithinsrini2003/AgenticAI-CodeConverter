import os
import google.generativeai as genai

def list_google_ai_models():
    """Lists the models available through the Google AI API."""
    try:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set.")
        genai.configure(api_key=api_key)

        print("Available Google AI models for 'generateContent':")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    list_google_ai_models()