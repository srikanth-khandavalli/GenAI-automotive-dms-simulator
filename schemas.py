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

from pydantic import BaseModel, Field
from typing import List

class ApprovedOpLine(BaseModel):
    op_code: str = Field(description="Standard Toyota operation code (e.g., TOY-MAINT01, TOY-BRK04).")
    recommended_part_name: str = Field(description="The primary part replaced.")
    customer_complaint: str = Field(description="The symptom stated by the customer.")
    technician_diagnosis_and_cause: str = Field(description="The technical root cause found by the mechanic.")
    correction_action: str = Field(description="The work executed to resolve the issue.")

class RejectedOpLine(BaseModel):
    op_code: str = Field(description="The operation code for the work that was declined (e.g., TOY-TIRE02, TOY-FLUSH3).")
    declined_reason: str = Field(description="Why the customer chose not to do the repair today (e.g., 'Declined due to cost', 'Will address next visit').")
    safety_severity: str = Field(description="Low, Medium, or High safety risk level of ignoring this repair.")

class SemanticServiceDetails(BaseModel):
    # Gemini will now natively output arrays of operations matching these blueprints
    approved_operations: List[ApprovedOpLine] = Field(description="List of one or more repairs approved and completed.")
    rejected_operations: List[RejectedOpLine] = Field(description="List of fluid flushes, tires, or belt replacements recommended but declined by the customer.")

# Add this at the bottom of schemas.py
class BulkServiceManifests(BaseModel):
    """Container schema to enforce a type-safe array collection from Gemini 3.5 Flash."""
    manifests: List[SemanticServiceDetails] = Field(
        description="A complete list containing exactly the requested number of vehicle repair manifests."
    )