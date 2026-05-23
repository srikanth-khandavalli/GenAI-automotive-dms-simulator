from pydantic import BaseModel, Field
import random

class SemanticSalesDetails(BaseModel):
    deal_type: str = Field(description="Finance, Lease, or Cash Deal description.")
    negotiation_notes: str = Field(description="Internal dealership notes on trade-in evaluation, down payment agreements, or finance manager markdown notes.")

class SemanticServiceDetails(BaseModel):
    customer_complaint: str = Field(description="What the driver told the service advisor. Can include vague descriptions or slang.")
    technician_diagnosis_and_cause: str = Field(description="Technical deep dive explaining the mechanical breakdown or fault code cause.")
    correction_action: str = Field(description="Action taken by the mechanic to repair the asset.")
    recommended_part_name: str = Field(description="The primary physical part required.")

class SemanticCustomerDetails(BaseModel):
    customer_background: str = Field(description="Brief profile of the buyer's household (e.g., 'Prefers text updates', 'Frequent fleet buyer', 'Co-signer required').")




# Helper pool to keep all vehicle strings realistic
TOYOTA_MODELS = [
    {"model": "Camry", "bodyType": "Sedan"},
    {"model": "Corolla", "bodyType": "Sedan"},
    {"model": "RAV4", "bodyType": "SUV"},
    {"model": "Fortuner", "bodyType": "SUV"},
    {"model": "Urban Cruiser Hyryder", "bodyType": "SUV"},
    {"model": "Land Cruiser 300", "bodyType": "SUV"},
    {"model": "Innova Hycross", "bodyType": "MPV"},
    {"model": "Sienna", "bodyType": "Minivan"}
]

def get_random_toyota():
    return random.choice(TOYOTA_MODELS)