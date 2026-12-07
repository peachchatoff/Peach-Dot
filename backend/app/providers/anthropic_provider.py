"""Anthropic Messages API adapter."""

from anthropic import Anthropic


def generate(
    *, api_key: str, model: str, message: str, max_output_tokens: int
) -> str:
    client = Anthropic(api_key=api_key, timeout=30.0, max_retries=1)
    response = client.messages.create(
        model=model,
        max_tokens=max_output_tokens,
        messages=[{"role": "user", "content": message}],
    )
    text = "\n".join(
        block.text for block in response.content if block.type == "text"
    ).strip()
    if not text:
        raise RuntimeError("Anthropic returned an empty response.")
    return text
