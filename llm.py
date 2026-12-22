"""Small wrapper around the chat API.

By default it talks to Ollama on this machine (free, nothing leaves the laptop).
Set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL to use OpenAI or any compatible service.
"""
import os

from openai import OpenAI

MODEL = os.getenv("LLM_MODEL", "qwen2.5:3b")
client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.getenv("LLM_API_KEY", "ollama"),
)


def ask(system, user, schema=None):
    """Send one question. If schema (a pydantic class) is given, the answer is JSON."""
    options = {}
    if schema:
        options["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": schema.__name__, "schema": schema.model_json_schema()},
        }
    reply = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        **options,
    )
    return reply.choices[0].message.content
