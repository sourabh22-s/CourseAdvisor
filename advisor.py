
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent
REQUIRED_SETTINGS = (
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_DEPLOYMENT",
)


def get_settings():
    # Load local configuration without ever echoing secret values.
    load_dotenv(BASE_DIR / ".env")
    settings = {key: os.getenv(key) for key in REQUIRED_SETTINGS}
    missing = [key for key, value in settings.items() if not value]
    if missing:
        raise RuntimeError("Missing required .env variable(s): " + ", ".join(missing))
    return settings


def create_client():
    settings = get_settings()
    endpoint = settings["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    return OpenAI(
        base_url=f"{endpoint}/openai/v1/",
        api_key=settings["AZURE_OPENAI_API_KEY"],
    )


def build_instructions():
    prompt_path = BASE_DIR / "prompts" / "system_prompt.md"
    catalogue_path = BASE_DIR / "data" / "courses.json"
    prompt = prompt_path.read_text(encoding="utf-8")
    catalogue = json.loads(catalogue_path.read_text(encoding="utf-8"))
    catalogue_text = json.dumps(catalogue, ensure_ascii=False, indent=2)
    if "{{COURSE_CATALOGUE}}" not in prompt:
        raise ValueError("The system prompt is missing {{COURSE_CATALOGUE}}.")
    return prompt.replace("{{COURSE_CATALOGUE}}", catalogue_text)


def stream_reply(client, history, temperature, token_usage):
    # Twenty messages represent at most ten user/assistant exchanges.
    recent_history = history[-20:]
    stream = client.responses.create(
        model=get_settings()["AZURE_OPENAI_DEPLOYMENT"],
        instructions=build_instructions(),
        input=recent_history,
        temperature=temperature,
        max_output_tokens=600,
        store=False,
        stream=True,
    )
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta
        elif event.type == "response.completed":
            usage = getattr(event.response, "usage", None)
            if usage:
                token_usage.update({
                    "input_tokens": getattr(usage, "input_tokens", 0) or 0,
                    "output_tokens": getattr(usage, "output_tokens", 0) or 0,
                    "total_tokens": getattr(usage, "total_tokens", 0) or 0,
                })


def friendly_error(error):
    """Turn common service failures into next steps without exposing credentials."""
    status = getattr(error, "status_code", None)
    code = str(getattr(error, "code", "") or "").lower()
    message = str(getattr(error, "message", error)).lower()

    if status == 401 or "unauthorized" in message or "authentication" in message:
        return "Authentication failed. Check that AZURE_OPENAI_API_KEY is correct and belongs to this Azure resource."
    if status == 404 or "not found" in message or "deployment" in code:
        return "The model deployment was not found. Check AZURE_OPENAI_DEPLOYMENT and the Azure endpoint."
    if status == 429 or "rate_limit" in code or "too many requests" in message:
        return "The service is busy or the quota limit was reached. Wait a little, then try again."
    if "content_filter" in code or "content filter" in message:
        return "The request was blocked by the content-safety filter. Please rephrase it as a course-advising question."
    if isinstance(error, (ConnectionError, TimeoutError)) or "connection" in message or "timed out" in message:
        return "I could not connect to Azure OpenAI. Check your network and AZURE_OPENAI_ENDPOINT, then retry."
    return "Something went wrong while contacting the course advisor. Check the app configuration and try again."
