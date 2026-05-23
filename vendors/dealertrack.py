import random
from datetime import datetime
from faker import Faker
from schemas import SemanticServiceDetails, get_random_toyota

fake = Faker()

def generate_dealertrack_payload(semantic: SemanticServiceDetails) -> dict:
    selected_car = get_random_toyota()
    is_new = random.choice([True, False])
    has_trade = random.choice([True, False])
    
    # Financial parameters
    parts_total = round(random.uniform(50.00, 400.00), 2)
    labor_total = round(random.uniform(100.00, 600.00), 2)
    tax_calculated = round((parts_total + labor_total) * 0.0825, 2)

    return {
        "sourceSystem": "Dealertrack_API_v3",
        "metaHeader": {
            "enterpriseId": f"ENT-{random.randint(1000, 9999)}",
            "dealershipId": f"DLR-{random.randint(100, 999)}",
            "messageTimestamp": datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
        },
        "customerProfile": {
            "uuid": fake.uuid4(),
            "firstName": fake.first_name(),
            "lastName": fake.last_name(),
            "billingPostalCode": fake.zipcode(),
            "communicationPreference": "SMS"
        },
        "vehicleAsset": {
            "vin": fake.vin(),
            "year": random.randint(2025, 2026) if is_new else random.randint(2015, 2024),
            "make": "Toyota",
            "model": selected_car["model"],
            "bodyStyle": selected_car["bodyType"],
            "classification": "New" if is_new else "Used",
            "currentOdometer": random.randint(5, 90) if is_new else random.randint(31000, 125000)
        },
        # Unified Transaction Wrapper (Simulating the active Deal Jacket or Repair Invoice)
        "transactionSummary": {
            "salesDeal": {
                "dealReferenceId": f"DT-DEAL-{fake.random_number(digits=6, fix_len=True)}",
                "dealStatus": "ClosedContract",
                "financialSummary": {
                    "method": random.choice(["RetailFinance", "Lease", "Cash"]),
                    "grossSellingPrice": round(random.uniform(26000.00, 72000.00), 2),
                    "capitalizedDownPayment": round(random.uniform(1500.00, 9000.00), 2),
                    "contractTerm": random.choice([36, 48, 60, 72]),
                    "annualPercentageRate": round(random.uniform(4.1, 9.1), 2)
                },
                "tradeInVehicle": {
                    "vin": fake.vin(),
                    "year": random.randint(2013, 2021),
                    "make": "Toyota",
                    "model": random.choice(["Corolla", "Camry", "RAV4"]),
                    "allowanceValuation": round(random.uniform(6000.00, 19000.00), 2)
                } if has_trade else None
            },
            "serviceRepairOrder": {
                "repairOrderNumber": f"DT-RO-{fake.random_number(digits=6, fix_len=True)}",
                "invoiceStatus": "Finalized",
                "lineItems": [
                    {
                        "sequenceNumber": 1,
                        "laborOperationCode": f"TY-OP-{random.randint(10, 99)}",
                        "customerComplaintText": semantic.customer_complaint,
                        "technicianResolutionText": f"Cause Identified: {semantic.technician_diagnosis_and_cause} | Fix: {semantic.correction_action}",
                        "billingAllocation": random.choice(["CustomerPay", "ManufacturerWarranty", "InternalDealer"]),
                        "costRollup": {
                            "partsSubtotal": parts_total,
                            "laborSubtotal": labor_total,
                            "taxAmount": tax_calculated,
                            "invoiceGrandTotal": round(parts_total + labor_total + tax_calculated, 2)
                        }
                    }
                ]
            }
        }
    }