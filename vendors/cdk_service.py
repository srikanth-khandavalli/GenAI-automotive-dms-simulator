import random
from datetime import datetime
from faker import Faker
from schemas import SemanticServiceDetails, get_random_toyota

fake = Faker()

def generate_cdk_service(semantic: SemanticServiceDetails) -> dict:
    selected_car = get_random_toyota()
    is_new = random.choice([True, False])
    
    # Financial settlement profile logic
    pay_type = random.choice(["CUSTOMER_PAY", "WARRANTY", "INTERNAL_DEALER"])
    parts_cost = round(random.uniform(35.00, 480.00), 2)
    labor_hours = round(random.uniform(0.5, 4.5), 1)
    hourly_rate = 185.00
    labor_cost = round(labor_hours * hourly_rate, 2)
    
    # Calculate tax totals dynamically
    tax_amount = round((parts_cost + labor_cost) * 0.085, 2)
    total_ro_invoice = round(parts_cost + labor_cost + tax_amount, 2)

    return {
        "api_endpoint": "CDKDrive.FixedOps.RepairOrder.V1",
        "repairOrderId": f"RO-{fake.random_number(digits=7, fix_len=True)}",
        "accountingDate": datetime.today().strftime('%Y-%m-%d'),
        "repairOrderHeader": {
            "status": "INVOICED",
            "serviceAdvisorId": f"ADV-{random.randint(201, 299)}",
            "paymentMethod": "CREDIT" if pay_type == "CUSTOMER_PAY" else "DIRECT_BILL"
        },
        "customerLink": {
            "cdkCustomerId": f"C-{fake.random_number(digits=6)}"
        },
        "vehicle": {
            "vin": fake.vin(),
            "odometerReading": random.randint(3000, 4500) if is_new else random.randint(35000, 145000),
            "vehicleDetails": {
                "year": random.randint(2024, 2026) if is_new else random.randint(2016, 2023),
                "make": "Toyota",
                "model": selected_car["model"],
                "bodyType": selected_car["bodyType"]
            }
        },
        "serviceJobLines": [
            {
                "lineId": "A",
                "operationCode": f"TOY-{random.randint(10, 99)}",
                "lineDescription": f"REPLACE {semantic.recommended_part_name.upper()} ASSET",
                "payTypeCode": pay_type,
                "statementOfComplaint": semantic.customer_complaint,
                "statementOfCorrection": f"CAUSE: {semantic.technician_diagnosis_and_cause} | REMEDY: {semantic.correction_action}",
                "financialSettlement": {
                    "partsLines": [
                        {
                            "partNumber": f"TY-{fake.random_number(digits=5)}-G1",
                            "partDescription": semantic.recommended_part_name,
                            "quantity": 1,
                            "unitPrice": parts_cost,
                            "extendedCost": parts_cost
                        }
                    ],
                    "laborLines": {
                        "flatRateHours": labor_hours,
                        "hourlyRate": hourly_rate,
                        "laborTotalCost": labor_cost,
                        "technicianId": f"TECH-{random.randint(501, 550)}"
                    },
                    "lineSummaryTotals": {
                        "netParts": parts_cost,
                        "netLabor": labor_cost,
                        "taxCharged": tax_amount,
                        "totalLineInvoice": total_ro_invoice
                    }
                }
            }
        ]
    }