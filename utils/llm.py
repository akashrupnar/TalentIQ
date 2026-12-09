"""One small wrapper around Google Gemini, used by every AI feature.

Keeping all Gemini calls in one place means:
  * the API key is handled in exactly one spot,
  * every page gets the same clear error messages.
"""

from functools import lru_cache

from utils.config import get_gemini_api_key, get_gemini_model

MAX_INPUT_CHARS = 12000  # keep prompts a sensible size


class AIError(Exception):
    """Raised with a user-friendly message when Gemini cannot answer."""


def is_configured():
    return bool(get_gemini_api_key())


def shorten(text, limit=MAX_INPUT_CHARS):
    text = (text or "").strip()
    return text if len(text) <= limit else text[:limit] + "\n...[truncated]"


@lru_cache(maxsize=2)
def _client(api_key):
    from google import genai

    return genai.Client(api_key=api_key)


def _friendly_error(error, model):
    message = str(error)
    lower = message.lower()

    if "api key" in lower or "api_key" in lower or "permission" in lower or "401" in lower or "403" in lower:
        return ("Gemini rejected the API key. Check that GEMINI_API_KEY is set to a valid, "
                "active key (create one at aistudio.google.com/app/apikey).")
    if "404" in lower or "not found" in lower:
        return (f"The Gemini model '{model}' was not found. Set GEMINI_MODEL to a model name "
                "listed in Google AI Studio (for example in Streamlit secrets).")
    if "429" in lower or "resource_exhausted" in lower or "quota" in lower:
        return "Gemini rate limit reached. Please wait a minute and try again."
    if "timeout" in lower or "connection" in lower:
        return "Could not reach Gemini. Check your internet connection and try again."
    return f"Gemini request failed: {message[:300]}"


def generate(prompt, temperature=0.4):
    """Send a prompt to Gemini and return the answer as text."""
    api_key = get_gemini_api_key()
    if not api_key:
        raise AIError(
            "Gemini API key not found. Set the GEMINI_API_KEY environment variable on your "
            "computer, or add it under Secrets in Streamlit Cloud."
        )

    model = get_gemini_model()
    try:
        from google.genai import types

        response = _client(api_key).models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=temperature),
        )
    except Exception as error:  # network, key, quota, model name ...
        raise AIError(_friendly_error(error, model)) from error

    text = (getattr(response, "text", None) or "").strip()
    if not text:
        raise AIError("Gemini returned an empty answer. Please try again.")
    return text
