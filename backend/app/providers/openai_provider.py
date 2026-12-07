"""OpenAI Responses API adapter."""

from openai import OpenAI


def generate(
    *, api_key: str, model: str, message: str, max_output_tokens: int
) -> str:
    client = OpenAI(api_key=api_key, timeout=30.0, max_retries=1)
    response = client.responses.create(
        model=model,
        input=message,
        max_output_tokens=max_output_tokens,
    )
    text = response.output_text.strip()
    if not text:
        raise RuntimeError("OpenAI returned an empty response.")
    return text
