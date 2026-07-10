from fastapi import APIRouter
from pydantic import BaseModel

with open("txt_files/quote.txt", "r", encoding="utf-8") as f:
    quote_rubric = f.read()

with open("txt_files/quote.txt", "r", encoding="utf-8") as f:
    quote_rubric = f.read()

with open("txt_files/quote.txt", "r", encoding="utf-8") as f:
    quote_rubric = f.read()

router = APIRouter()

class CustomerInfo(BaseModel):
    name: str
    project_type: str
    approximate_budget: str
    contract_length: str
    contract_vehicle: str
    propolsion_type: str
    test_scope: str
    dur_schedule: str
    location: str

@router.post("/customer_info")
async def send_customer_info(customer_info: CustomerInfo):
    print("not sure what do return from this function yet")

messages_price = [
         {
            "role": "system",
            "content": "Persona: {persona}."
            "You will take the following info:"
            "{customerinfo.name}, {customerinfo.project_type}, {customerinfo.approximate_budget}, {customerinfo.contract_length}, {customerinfo.contract_vehicle}, {customerinfo.propolsion_type}, {customerinfo.test_scope}, {customerinfo.dur_schedule}, {customerinfo.location}"
            "Create each section according to the following rubrics:"
            "{price_rubric} = price rubric. Follow standards and instructions closely."
            ""        
                               },
         {
             "role": "user",
             "content": "tell me a joke",
         }
    ]

messages_quote = [
        {
            "role": "system",
            "content": "Persona: {persona}."
            "You will take the following info:"
            "{customer_info.name}, {customer_info.project_type}, {customer_info.approximate_budget}, {customer_info.contract_length}, {customer_info.contract_vehicle}, {customer_info.propolsion_type}, {customer_info.test_scope}, {customer_info.dur_schedule}, {customer_info.location}"
            "Create each section according to the following rubrics:"
            "{quote_rubric} = quote rubric, following instructions closely."
            ""        
        },
        {
            "role": "user",
            "content": "tell me a joke",
        }
    ]

