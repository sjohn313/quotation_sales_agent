from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from fastapi.responses import FileResponse
from pydantic import BaseModel
from source.llmcall import llm_call
from source.llm_call_dicts import messages_price, messages_quote
import os

load_dotenv()

api_key = os.getenv("AZURE_OPENAI_API_KEY")

app = FastAPI()

with open("txt_files/persona.txt", "utf-8") as f:
    persona = f.read()

with open("txt_files/price.txt", "utf-8") as f:
    price_info = f.read()

@app.get("/")
async def read_index():
    return FileResponse("index.html")

def generate_price(var1 = dict, api_key = str) -> str:
    price_component = llm_call(var1, api_key)
    return price_component

def generate_quote(var2 = dict, api_key = str) -> str:
    quote_componet = llm_call(var2, api_key)
    return quote_componet

price_section = generate_price(messages_price)
quote_section = generate_quote(messages_quote)



