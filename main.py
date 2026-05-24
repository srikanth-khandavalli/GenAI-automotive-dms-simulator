import os
import random
from datetime import datetime
from typing import Literal
from fastapi import FastAPI, Query, HTTPException
from dotenv import load_dotenv
from google import genai
from faker import Faker

# Load environment configurations from .env
load_dotenv()

# Local modular package imports
from schemas import SemanticServiceDetails, BulkServiceManifests, SemanticCustomerDetails, SemanticSalesDetails
from vendors import (
    generate_cdk_customer,
    generate_cdk_service,
    generate_cdk_sales,
    generate_reynolds_payload,
    generate_dealertrack_payload
)

app = FastAPI(
    title="Multi-DMS Automotive Simulation Gateway",
    description="Generates low-latency, statefully-linked relational star-schema snapshots for Databricks Medallion processing.",
    version="8.0.0"
)

# Initialize the modern Google GenAI Client
client = genai.Client()
fake = Faker()

def generate_bulk_semantic_insights(count: int) -> list:
    """Queries Gemini 3.5 Flash exactly ONCE to fetch a complete array of scenarios,

    minimizing input token billing and bypassing API rate limits (RPM).
    """
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=(
                f"Generate a JSON array of exactly {count} distinct and highly realistic vehicle repair manifests "
                f"for separate Toyota vehicles. For each item, provide a list of 1 to 3 approved operations "
                f"(e.g., oil changes, spark plug swaps, water pump fixes) AND a list of 1 to 2 declined/rejected "
                f"operations (e.g., brake flushes or tire sets that the customer turned down today)."
            ),
            config={
                "response_mime_type": "application/json",
                "response_schema": BulkServiceManifests,
                "temperature": 0.85
            }
        )
        return BulkServiceManifests.model_validate_json(response.text).manifests
    except Exception as e:
        # Resilient local fallback generator to safeguard data pipelines if cloud thresholds fail
        from schemas import ApprovedOpLine, RejectedOpLine
        return [
            SemanticServiceDetails(
                approved_operations=[
                    ApprovedOpLine(
                        op_code="TOY-MAINT01", 
                        recommended_part_name="Engine Oil Filter", 
                        customer_complaint="Maintenance minder light active on dash.", 
                        technician_diagnosis_and_cause="Scheduled service interval reached.", 
                        correction_action="Performed factory lube, oil, and filter service. Reset dashboard tracker."
                    )
                ],
                rejected_operations=[
                    RejectedOpLine(
                        op_code="TOY-BRK04", 
                        declined_reason="Customer requested to defer until next oil change interval due to budget.", 
                        safety_severity="Medium"
                    )
                ]
            ) for _ in range(count)
        ]

@app.get("/")
async def root():
    """Clean API landing page status confirmation."""
    return {
        "status": "online",
        "service": "Automotive DMS Synthetic Star-Schema Data Engine",
        "documentation": "/docs"
    }

@app.get("/api/v1/generate")
async def generate_unified_dms_extract(
    dms: Literal["cdk", "reynolds", "dealertrack"] = Query(..., description="Target DMS architecture profile"),
    
    # Explicit query alias mapping ensures bulletproof string matching from web browsers/Databricks
    dealerId: str = Query(
        ..., 
        alias="dealerId", 
        description="The franchise dealership identifier code (e.g., DLR-143)"
    )
):
    # 1. Enforce Daily Star-Schema Volumetrics
    customer_count = random.randint(5, 10)
    sales_count = random.randint(2, 5)
    service_count = random.randint(3, 5)

    # 2. Seed a Unified Pool of Customer IDs to form our Join Keys
    day_customer_ids = [f"CUST-{fake.random_number(digits=6, fix_len=True)}" for _ in range(customer_count)]

    # 3. Compile the Customer Dimension Table
    customer_table = []
    for cust_id in day_customer_ids:
        dummy_cust = SemanticCustomerDetails(
            customer_background="Loyal Toyota customer. Prefers text alert communication updates."
        )
        record = generate_cdk_customer(dummy_cust)
        record["cdkCustomerId"] = cust_id
        record["dealerId"] = dealerId
        customer_table.append(record)

    # 4. Initialize Transaction Tables
    sales_table = []
    service_table = []

    # 5. Execute Optimized Bulk Generation based on DMS Provider selection
    if dms == "cdk":
        # Build Sales Fact Records
        for _ in range(sales_count):
            dummy_sales = SemanticSalesDetails(
                deal_type="FINANCE", 
                negotiation_notes="Trade value certified against inventory valuation."
            )
            record = generate_cdk_sales(dummy_sales)
            record["customerLink"]["cdkCustomerId"] = random.choice(day_customer_ids)
            record["dealerId"] = dealerId
            sales_table.append(record)

        # Build Service Fact Records using the high-performance Bulk Call array
        bulk_service_insights = generate_bulk_semantic_insights(service_count)
        for i in range(service_count):
            # Safe boundary check matching local list sizes
            semantic_data = bulk_service_insights[i] if i < len(bulk_service_insights) else bulk_service_insights[0]
            record = generate_cdk_service(semantic_data)
            record["customerLink"]["cdkCustomerId"] = random.choice(day_customer_ids)
            record["dealerId"] = dealerId
            service_table.append(record)

    elif dms == "reynolds":
        # Map Reynolds flat fields into the unified relational star array
        bulk_service_insights = generate_bulk_semantic_insights(service_count)
        
        for _ in range(sales_count):
            # Use fallbacks or basic components for sales records in flat formats
            record = generate_reynolds_payload(bulk_service_insights[0])
            record["STORE_NUMBER"] = dealerId
            record["CUST_NO_REF"] = random.choice(day_customer_ids)
            record["RO_NUMBER_ID"] = None  # Isolate Sales properties
            sales_table.append(record)

        for i in range(service_count):
            semantic_data = bulk_service_insights[i] if i < len(bulk_service_insights) else bulk_service_insights[0]
            # Flatten array elements safely to comply with legacy layout shapes
            flat_semantic = semantic_data.approved_operations[0] if semantic_data.approved_operations else None
            record = generate_reynolds_payload(flat_semantic)
            record["STORE_NUMBER"] = dealerId
            record["CUST_NO_REF"] = random.choice(day_customer_ids)
            record["DEAL_NUMBER_ID"] = None  # Isolate Service properties
            service_table.append(record)

    elif dms == "dealertrack":
        # Explode Dealertrack nested REST elements safely
        bulk_service_insights = generate_bulk_semantic_insights(service_count)
        
        for _ in range(sales_count):
            record = generate_dealertrack_payload(bulk_service_insights[0])
            record["metaHeader"]["dealershipId"] = dealerId
            record["customerProfile"]["id"] = random.choice(day_customer_ids)
            record["transactionSummary"]["serviceRepairOrder"] = None  
            sales_table.append(record)

        for i in range(service_count):
            semantic_data = bulk_service_insights[i] if i < len(bulk_service_insights) else bulk_service_insights[0]
            record = generate_dealertrack_payload(semantic_data)
            record["metaHeader"]["dealershipId"] = dealerId
            record["customerProfile"]["id"] = random.choice(day_customer_ids)
            record["transactionSummary"]["salesDeal"] = None  
            service_table.append(record)

    # 6. Return the Unified Star-Schema Packet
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