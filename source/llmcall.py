import os
from pyexpat.errors import messages
from urllib import response
from openai import AzureOpenAI, api_version
from dotenv import load_dotenv

load_dotenv()

def llm_call(messages= dict, api_key= str) -> dict:
    api_key = api_key

    endpoint = "https://policyagnt-deplymnt.openai.azure.com/"
    model_name = "gpt-5.6-sol"
    deployment = "gpt-5.6-sol"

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


#Testing API Call to Foundry Deployment
if __name__ == "__main__":
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    
messages = [
         {
             "role": "system",
             "content": "You are a terrible comedian.",
         },
         {
             "role": "user",
             "content": "tell me a joke",
         }
    ]

llm_call(messages, api_key)