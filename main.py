import os
from typing import Literal, Optional
from fastapi import FastAPI, Query, HTTPException
from dotenv import load_dotenv
from google import genai

# Load environment keys from your .env file
load_dotenv()

# Local modular vendor imports
from schemas import SemanticServiceDetails
from vendors import (
    generate_cdk_customer,
    generate_cdk_service,
    generate_cdk_sales,
    generate_reynolds_payload,
    generate_dealertrack_payload
)

app = FastAPI(
    title="Multi-DMS Automotive Simulation Gateway",
    description="Simulates CDK Global, Reynolds & Reynolds, and Dealertrack API models using Gemini 3.5 Flash.",
    version="5.0.0"
)

# Initialize the modern Google GenAI Client
# It automatically picks up the GEMINI_API_KEY environment variable from .env
client = genai.Client()

def generate_semantic_insights() -> SemanticServiceDetails:
    """Queries Gemini 3.5 Flash to fetch high-quality, typed automotive strings."""
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents="Generate a unique and highly realistic vehicle repair scenario for a Toyota service center.",
            config={
                "response_mime_type": "application/json",
                "response_schema": SemanticServiceDetails,
                "temperature": 0.8
            }
        )
        # Parse the structurally guaranteed string response back into our validation schema
        return SemanticServiceDetails.model_validate_json(response.text)
        
    except Exception as e:
        # Resilient local fallback handler if network or limits fail
        return SemanticServiceDetails(
            customer_complaint="Hybrid system warning light illuminated on dashboard. Car losing power.",
            technician_diagnosis_and_cause="Hybrid battery cooling fan blocked by debris, causing module overheating.",
            correction_action="Cleared debris from intake duct, cleaned cooling fan assembly, and reset trouble codes.",
            recommended_part_name="Cooling Fan Duct Assembly"
        )

@app.get("/api/v1/generate")
async def generate_dms_transaction(
    dms: Literal["cdk", "reynolds", "dealertrack"] = Query(..., description="Target DMS vendor architecture profile"),
    endpoint: Optional[Literal["sales", "service", "customer"]] = Query(default=None, description="Pillar selection required ONLY for cdk")
):
    # Fetch core operational text payload via Gemini structured schema
    semantic_data = generate_semantic_insights()
    
    if dms == "cdk":
        if not endpoint:
            raise HTTPException(
                status_code=400, 
                detail="CDK generation queries require a specific 'endpoint' parameter (sales, service, customer)."
            )
        if endpoint == "customer":
            from schemas import SemanticCustomerDetails
            dummy_cust = SemanticCustomerDetails(customer_background="Preferred communication via SMS. First-time Toyota buyer.")
            return generate_cdk_customer(dummy_cust)
        elif endpoint == "service":
            return generate_cdk_service(semantic_data)
        elif endpoint == "sales":
            from schemas import SemanticSalesDetails
            dummy_sales = SemanticSalesDetails(deal_type="FINANCE", negotiation_notes="Customer loyalty discount applied.")
            return generate_cdk_sales(dummy_sales)

    elif dms == "reynolds":
        return generate_reynolds_payload(semantic_data)

    elif dms == "dealertrack":
        return generate_dealertrack_payload(semantic_data)

    raise HTTPException(status_code=400, detail="Requested configuration profile is unsupported.")