from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from fastapi.responses import FileResponse
from pydantic import BaseModel

load_dotenv()

app = FastAPI()

@app.get("/")
async def read_index():
    return FileResponse("index.html")

class CustomerInfo(BaseModel):
    name: str
    project_type: str
    
    # Whatever Rob decides is in important to 
    # to include for 
    
@app.post("/customer_info")
async def send_customer_info(customer_info: CustomerInfo):
    # This will go to llmcall.py for creating the 
    # Price Quote
    
    
    