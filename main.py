from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from fastapi.responses import FileResponse
from pydantic import BaseModel
from source.llmcall import llm_call
from source.download import download_word_document, create_word_document, template_choice
import os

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
    offer_suggestions: bool
    quote_template: str


@app.post("/api/quote")
async def receive_customer_info(customer_info: CustomerInfo):
    # BaseModel -> plain dict, once per request
    with open("txt_files/persona.txt", "r", encoding="utf-8") as f:
            persona = f.read()
    
    if customer_info.offer_suggestions == False:

        with open("txt_files/duration.txt", "r", encoding="utf-8") as f:
            duration_rubric = f.read()

        with open("txt_files/price.txt", "r", encoding="utf-8") as f:
            price_rubric = f.read()

        with open("txt_files/deliverables.txt", "r", encoding="utf-8") as f:
            deliverable_rubric = f.read()
    
    else:
        with open("txt_files/duration_suggestions.txt", "r", encoding="utf-8") as f:
            duration_rubric = f.read()

        with open("txt_files/price_suggestions.txt", "r", encoding="utf-8") as f:
            price_rubric = f.read()

        with open("txt_files/deliverables_suggestions.txt", "r", encoding="utf-8") as f:
            deliverable_rubric = f.read()

    info = customer_info.model_dump()

    price_messages = [
        {
            "role": "system",
            "content": f"Persona: {persona}\n"
                       f"Customer info: {info}\n"
                       f"Rubric: {price_rubric}\n"
                       "Follow the rubric closely. Do not hallucinate, make no assumptions. "
                       "Write in paragraph form, in plain text only: never use symbols or "
                       "markdown such as **, ##, //, [], or backticks. Avoid bullet points "
                       "unless a short list is genuinely more concise and professional. "
                       "Professional wording and tone.",
        },
        {"role": "user", "content": "Write the price section of the quote."},
    ]
    price = llm_call(price_messages, api_key)

    duration_messages = [
        {
            "role": "system",
            "content": f"Persona: {persona}\n"
                       f"Customer info: {info}\n"
                       f"Rubric: {duration_rubric}\n"
                       "Follow the rubric closely. Do not hallucinate, make no assumptions. "
                       "Write in paragraph form, in plain text only: never use symbols or "
                       "markdown such as **, ##, //, [], or backticks. Avoid bullet points "
                       "unless a short list is genuinely more concise and professional. "
                       "Professional wording and tone.",
        },
        {"role": "user", "content": "Write the duration section of the quote."},
    ]
    duration = llm_call(duration_messages, api_key)

    deliverables_messages = [
        {
            "role": "system",
            "content": f"Persona: {persona}\n"
                       f"Customer info: {info}\n"
                       f"Rubric: {deliverable_rubric}\n"
                       "Follow the rubric closely. Do not hallucinate, make no assumptions. "
                       "Write in paragraph form, in plain text only: never use symbols or "
                       "markdown such as **, ##, //, [], or backticks. Avoid bullet points "
                       "unless a short list is genuinely more concise and professional. "
                       "Professional wording and tone.",
        },
        {"role": "user", "content": "Write the deliverables section of the quote."},
    ]
    deliverables = llm_call(deliverables_messages, api_key)

    # Keys must match each content control's Tag in the template exactly
    # (Developer tab -> Properties -> Tag). Delete lines your template
    # doesn't have a field for.

    temp_var = template_choice(customer_info.quote_template)
    buffer = create_word_document({
        "customer_name":      customer_info.name,
        "project_type":       customer_info.project_type,
        "contract_length":    customer_info.contract_length,
        "contract_vehicle":   customer_info.contract_vehicle,
        "propulsion_type":    customer_info.propulsion_type,
        "test_scope":         customer_info.test_scope,
        "dur_schedule":       customer_info.dur_schedule,
        "location":           customer_info.location,
        "price":              price,
        "deliverables":       deliverables,
        "duration":           duration
    }, temp_var)
    return download_word_document(buffer, f"{customer_info.name} {customer_info.project_type} Quote.docx")
