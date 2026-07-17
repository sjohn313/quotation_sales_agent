import os
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

def llm_call(messages: list, api_key: str) -> str:
    # Add endpoint for LLM API call and add Model Deployment.
    # This call is made through Micrsoft Foundry
    endpoint = "url endpoint or add in .env and import is os.getenv()"
    model_name = "add model name"
    deployment = "add model deployment"

    api_version = "2024-12-01-preview"

    client = AzureOpenAI(
        api_version=api_version,
        azure_endpoint=endpoint,
        api_key=api_key,
    )

    response = client.chat.completions.create(
        messages=messages,
        max_completion_tokens=16384,
        model=deployment
    )
    return response.choices[0].message.content
