import os
from typing import List, Dict, Any, Optional, Union
from openai import OpenAI
import google.generativeai as genai

class ModelWrapper:
    def __init__(
        self, 
        provider: str, 
        model_name: str, 
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        """
        Initialize the ModelWrapper.
        
        Args:
            provider: One of 'openai', 'openrouter', 'gemini'
            model_name: The name of the model (e.g., 'gpt-4', 'google/gemini-pro')
            api_key: API key for the provider. If None, looks for env vars.
            base_url: Optional base URL (mostly for OpenRouter or custom OpenAI-compatible APIs)
        """
        self.provider = provider.lower()
        self.model_name = model_name
        self.api_key = api_key or os.getenv(f"{self.provider.upper()}_API_KEY")
        
        if not self.api_key:
            raise ValueError(f"API key for {provider} not found.")

        if self.provider == "openai":
            self.client = OpenAI(api_key=self.api_key)
        elif self.provider == "openrouter":
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=base_url or "https://openrouter.ai/api/v1"
            )
        elif self.provider == "gemini":
            genai.configure(api_key=self.api_key)
            self.client = genai.GenerativeModel(model_name)
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    def generate_response(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> Union[str, Any]:
        """
        Unified method to generate a response.
        """
        if self.provider in ["openai", "openrouter"]:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            if stream:
                return response
            return response.choices[0].message.content

        elif self.provider == "gemini":
            # Convert OpenAI message format to Gemini format
            # Gemini expects 'parts' and 'role' (user/model)
            gemini_messages = []
            for m in messages:
                role = "user" if m["role"] == "user" else "model"
                gemini_messages.append({"role": role, "parts": [m["content"]]})
            
            # For Gemini, we use start_chat for multi-turn conversations
            chat = self.client.start_chat(history=gemini_messages[:-1])
            response = chat.send_message(
                gemini_messages[-1]["parts"][0],
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens
                ),
                stream=stream
            )
            
            if stream:
                return response
            return response.text

if __name__ == "__main__":
    # Example usage:
    # wrapper = ModelWrapper(provider="openai", model_name="gpt-3.5-turbo")
    # print(wrapper.generate_response([{"role": "user", "content": "Hello!"}]))
    pass
