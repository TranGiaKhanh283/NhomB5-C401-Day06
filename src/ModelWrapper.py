import os
from typing import List, Dict, Any, Optional, Union
from openai import OpenAI
from google import genai
from google.genai import types as genai_types


class ModelWrapper:
    def __init__(
        self,
        provider: str,
        model_name: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        """
        Initialize the ModelWrapper.

        Args:
            provider: One of 'openai', 'openrouter', 'gemini'
            model_name: The name of the model (e.g., 'gpt-4', 'gemini-2.0-flash')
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
                base_url=base_url or "https://openrouter.ai/api/v1",
            )
        elif self.provider == "gemini":
            self.client = genai.Client(api_key=self.api_key)
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False,
    ) -> Union[str, Any]:
        """
        Unified method to generate a response.
        """
        if self.provider in ["openai", "openrouter"]:
            kwargs = {
                "model": self.model_name,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": stream,
            }
            if stream:
                kwargs["stream_options"] = {"include_usage": True}

            response = self.client.chat.completions.create(**kwargs)
            if stream:
                return response
            return response.choices[0].message.content

        elif self.provider == "gemini":
            # Convert OpenAI message format to Gemini Content list
            gemini_contents = []
            for m in messages:
                role = "user" if m["role"] == "user" else "model"
                gemini_contents.append(
                    genai_types.Content(
                        role=role,
                        parts=[genai_types.Part(text=m["content"])],
                    )
                )

            config = genai_types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            )

            if stream:
                return self.client.models.generate_content_stream(
                    model=self.model_name,
                    contents=gemini_contents,
                    config=config,
                )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=gemini_contents,
                config=config,
            )
            return response.text


if __name__ == "__main__":
    # Example usage:
    # wrapper = ModelWrapper(provider="openai", model_name="gpt-3.5-turbo")
    # print(wrapper.generate_response([{"role": "user", "content": "Hello!"}]))
    pass
