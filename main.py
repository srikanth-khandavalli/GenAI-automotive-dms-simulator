import os
import random
from datetime import datetime
from typing import Literal
from fastapi import FastAPI, Query, HTTPException
from dotenv import load_dotenv
from google import genai
from faker import Faker

# Load environment configs
load_dotenv()

# Local package imports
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
    description="Generates unified, statefully-linked relational star-schema snapshots for Databricks Medallion processing.",
    version="7.0.0"
)

client = genai.Client()
fake = Faker()

def generate_semantic_insights() -> SemanticServiceDetails:
    """Queries Gemini 3.5 Flash to fetch high-quality, typed automotive strings."""
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=(
                "Generate a highly realistic vehicle maintenance and repair manifest dataset for a Toyota dealership. "
                "Provide a list of 1 to 3 approved operations (like oil changes, spark plug replacements, or water pump fixes) "
                "AND a list of 1 to 2 declined/rejected operations (like recommended tire replacements or fluid flushes that the customer turned down)."
            ),
            config={
                "response_mime_type": "application/json",
                "response_schema": SemanticServiceDetails,
                "temperature": 0.85
            }
        )        
        return SemanticServiceDetails.model_validate_json(response.text)
    except Exception:
        return SemanticServiceDetails(
            customer_complaint="Hybrid system warning light illuminated. Vehicle losing throttle responsiveness.",
            technician_diagnosis_and_cause="Inverter cooling pump failure causing high thermal load on hybrid modules.",
            correction_action="Replaced hybrid inverter cooling pump and bled cooling system. Cleared diagnostic codes.",
            recommended_part_name="Inverter Water Pump"
        )

@app.get("/api/v1/generate")
async def generate_unified_dms_extract(
    dms: Literal["cdk", "reynolds", "dealertrack"] = Query(..., description="Target DMS architecture profile"),
    dealerId: str = Query(..., description="The franchise dealership identifier code (e.g., DLR-10021)")
):
    # 1. Enforce Daily Star-Schema Volumetrics
    customer_count = random.randint(25, 60)
    sales_count = random.randint(5, 10)
    service_count = random.randint(20, 50)

    # 2. Seed a Unified Pool of Customer IDs for the Day
    day_customer_ids = [f"CUST-{fake.random_number(digits=6, fix_len=True)}" for _ in range(customer_count)]

    # 3. Compile the Customer Dimension Table
    from schemas import SemanticCustomerDetails
    customer_table = []
    for cust_id in day_customer_ids:
        dummy_cust = SemanticCustomerDetails(customer_background="Loyal Toyota customer. Prefers text alert communication updates.")
        record = generate_cdk_customer(dummy_cust)
        record["cdkCustomerId"] = cust_id
        record["dealerId"] = dealerId
        customer_table.append(record)

    # 4. Handle Relational Generation Matrix Mapping by Source System
    sales_table = []
    service_table = []

    if dms == "cdk":
        # Build Sales Fact Records
        from schemas import SemanticSalesDetails
        for _ in range(sales_count):
            dummy_sales = SemanticSalesDetails(deal_type="FINANCE", negotiation_notes="Trade value certified against inventory valuation.")
            record = generate_cdk_sales(dummy_sales)
            record["customerLink"]["cdkCustomerId"] = random.choice(day_customer_ids)
            record["dealerId"] = dealerId
            sales_table.append(record)

        # Build Service Fact Records
        for _ in range(service_count):
            semantic_data = generate_semantic_insights()
            record = generate_cdk_service(semantic_data)
            record["customerLink"]["cdkCustomerId"] = random.choice(day_customer_ids)
            record["dealerId"] = dealerId
            service_table.append(record)

    elif dms == "reynolds":
        # Map Reynolds flat fields into the unified relational star array
        for _ in range(sales_count):
            semantic_data = generate_semantic_insights()
            record = generate_reynolds_payload(semantic_data)
            record["STORE_NUMBER"] = dealerId
            record["CUST_NO_REF"] = random.choice(day_customer_ids)
            # Retain only the sales tracking vectors for the sales table
            record["RO_NUMBER_ID"] = None  
            sales_table.append(record)

        for _ in range(service_count):
            semantic_data = generate_semantic_insights()
            record = generate_reynolds_payload(semantic_data)
            record["STORE_NUMBER"] = dealerId
            record["CUST_NO_REF"] = random.choice(day_customer_ids)
            # Retain only the service tracking vectors for the service table
            record["DEAL_NUMBER_ID"] = None  
            service_table.append(record)

    elif dms == "dealertrack":
        # Explode Dealertrack nested transactional components safely
        for _ in range(sales_count):
            semantic_data = generate_semantic_insights()
            record = generate_dealertrack_payload(semantic_data)
            record["metaHeader"]["dealershipId"] = dealerId
            record["customerProfile"]["id"] = random.choice(day_customer_ids)
            record["transactionSummary"]["serviceRepairOrder"] = None  # Clear service component
            sales_table.append(record)

        for _ in range(service_count):
            semantic_data = generate_semantic_insights()
            record = generate_dealertrack_payload(semantic_data)
            record["metaHeader"]["dealershipId"] = dealerId
            record["customerProfile"]["id"] = random.choice(day_customer_ids)
            record["transactionSummary"]["salesDeal"] = None  # Clear sales component
            service_table.append(record)

    # 5. Return the Unified Data Estate Packet
    return {
        "dmsSource": dms.upper(),
        "dealerId": dealerId,
        "extractionDate": datetime.today().strftime('%Y-%m-%d'),
        "metrics": {
            "customerDimensionCount": len(customer_table),
            "salesFactCount": len(sales_table),
            "serviceFactCount": len(service_table)
        },
        "tables": {
            "customers": customer_table,
            "sales": sales_table,
            "service": service_table
        }
    }