"""One-shot, non-streaming smoke test for the Azure OpenAI v1 endpoint."""
from advisor import build_instructions, create_client, get_settings

def main():
    settings = get_settings()
    client = create_client()
    response = client.responses.create(
        model=settings["AZURE_OPENAI_DEPLOYMENT"],
        instructions=build_instructions(),
        input="In one sentence, introduce yourself as the BrightPath Course Advisor.",
        max_output_tokens=100,
        store=False,
    )
    print(response.output_text)
    usage = response.usage
    print(f"Tokens used: {usage.total_tokens if usage else 0}")

if __name__ == "__main__":
    main()
