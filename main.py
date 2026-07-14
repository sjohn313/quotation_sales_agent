from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from fastapi.responses import FileResponse
from pydantic import BaseModel
from source.llmcall import llm_call
from source.download import download_word_document, create_word_document
import os

with open("txt_files/duration.txt", "r", encoding="utf-8") as f:
    duration_rubric = f.read()

with open("txt_files/persona.txt", "r", encoding="utf-8") as f:
    persona = f.read()

with open("txt_files/price.txt", "r", encoding="utf-8") as f:
    price_rubric = f.read()

with open("txt_files/deliverables.txt", "r", encoding="utf-8") as f:
    deliverable_rubric = f.read()

load_dotenv()

api_key = os.getenv("AZURE_OPENAI_API_KEY")

app = FastAPI()

@app.get("/")
async def read_index():
    return FileResponse("index.html")

class CustomerInfo(BaseModel):
    name: str
    project_type: str
    approximate_budget: str
    contract_length: str
    contract_vehicle: str
    propulsion_type: str
    test_scope: str
    dur_schedule: str
    location: str

# Maybe change user prompt here to be a variable 
def build_messages(rubric: str, rubric_label: str, user_prompt: str, customer_info: CustomerInfo) -> list:
    info = (
        f"{customer_info.name}, {customer_info.project_type}, {customer_info.approximate_budget}, "
        f"{customer_info.contract_length}, {customer_info.contract_vehicle}, {customer_info.propulsion_type}, "
        f"{customer_info.test_scope}, {customer_info.dur_schedule}, {customer_info.location}"
    )
    return [
        {
            "role": "system",
            "content": f"Persona: {persona}. "
                       f"You will take the following customer info: {info}. "
                       f"Create the section according to the following rubric: "
                       f"{rubric} = {rubric_label}. Follow standards and instructions closely. Do not hallucinate, make no assumptions. Remove all ### and"
                       "** before and after words. Use professional wording and tone. Write neatly and consisly."

        },
        {"role": "user", "content": user_prompt},
    ]

price_variable_llm = "Developed a price section for the quote"
duration_variable_llm = "Develop a duration section of the quote. Follow the rubric closely, make no assumptions and do not hallucinate"
deliverables_variable = "Create a deliverables section of the quote. Follow the rubric closely, make no assumptions and do not hallucinate."

@app.post("/api/quote")
async def receive_customer_info(customer_info: CustomerInfo):
    price = llm_call(build_messages(price_rubric, "price rubric", price_variable_llm, customer_info),api_key,)
    duration = llm_call(build_messages(duration_rubric, "duration rubric", duration_variable_llm, customer_info),api_key,)
    deliverables = llm_call(build_messages(deliverable_rubric, "deliverable rubric", duration_variable_llm, customer_info),api_key,)

    buffer = create_word_document(price, duration, deliverables)
    return download_word_document(buffer, "quote.docx")
