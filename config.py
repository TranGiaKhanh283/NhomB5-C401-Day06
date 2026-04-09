import os
DEFAULT_PROVIDER = "openrouter"

OPENAI_MODEL = "gpt-5.4-nano"
OPENROUTER_MODEL = "x-ai/grok-4.1-fast"
GEMINI_MODEL = "gemini-3-flash-preview"

import dotenv

dotenv.load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
