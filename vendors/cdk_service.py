import random
from datetime import datetime, timedelta
from faker import Faker
from schemas import SemanticServiceDetails, get_random_toyota

fake = Faker()

def generate_cdk_service(semantic: SemanticServiceDetails) -> dict:
    selected_car = get_random_toyota()
    is_new = random.choice([True, False])
    
    # 1. Operational Timeline Metrics
    days_ago = random.randint(1, 5)
    open_date = datetime.today() - timedelta(days=days_ago, hours=random.randint(1, 8))
    close_date = open_date + timedelta(days=random.randint(0, 2), hours=random.randint(2, 6))
    
    # 2. Extract and Map Operations Lists
    opcodes_list = [op.op_code for op in semantic.approved_operations]
    rejected_opcodes_list = [rop.op_code for rop in semantic.rejected_operations]

    # 3. Dynamic Financial Aggregations across all Approved lines
    service_job_lines = []
    total_parts_cost = 0.0
    total_labor_cost = 0.0
    
    hourly_rate = 185.00
    pay_types = ["CUSTOMER_PAY", "WARRANTY", "INTERNAL_DEALER"]

    for idx, op in enumerate(semantic.approved_operations):
        line_parts = round(random.uniform(40.00, 350.00), 2)
        line_hours = round(random.uniform(0.5, 3.5), 1)
        line_labor = round(line_hours * hourly_rate, 2)
        
        total_parts_cost += line_parts
        total_labor_cost += line_labor
        
        service_job_lines.append({
            "lineId": chr(65 + idx), # Generates Line "A", "B", "C" etc.
            "operationCode": op.op_code,
            "lineDescription": f"REPLACE {op.recommended_part_name.upper()} ASSET",
            "payTypeCode": random.choice(pay_types),
            "statementOfComplaint": op.customer_complaint,
            "statementOfCorrection": f"CAUSE: {op.technician_diagnosis_and_cause} | REMEDY: {op.correction_action}",
            "financialSettlement": {
                "netParts": line_parts,
                "netLabor": line_labor,
                "technicianId": f"TECH-%s" % random.randint(501, 550)
            }
        })

    # Add Declined lines as separate non-billable documentation entries in the layout
    for idx, rop in enumerate(semantic.rejected_operations):
        service_job_lines.append({
            "lineId": chr(65 + len(semantic.approved_operations) + idx),
            "operationCode": rop.op_code,
            "lineDescription": f"DECLINED: {rop.declined_reason} (Severity: {rop.safety_severity})",
            "payTypeCode": "DECLINED_BY_CUSTOMER",
            "statementOfComplaint": f"Recommended service trace code {rop.op_code}",
            "statementOfCorrection": f"Customer refused service. Note: {rop.declined_reason}",
            "financialSettlement": {
                "netParts": 0.00,
                "netLabor": 0.00,
                "technicianId": "NONE"
            }
        })

    # Core Financial Ledger Rollups
    tax_amount = round((total_parts_cost + total_labor_cost) * 0.085, 2)
    total_ro_invoice = round(total_parts_cost + total_labor_cost + tax_amount, 2)

    return {
        "api_endpoint": "CDKDrive.FixedOps.RepairOrder.V1",
        # Generates a strictly distinct unique RO Number for each record run
        "repairOrderId": f"RO-{fake.random_number(digits=7, fix_len=True)}",
        "accountingDate": close_date.strftime('%Y-%m-%d'),
        "repairOrderHeader": {
            "status": "CLOSED_INVOICED",
            "roOpenDate": open_date.isoformat() + "Z",
            "roCloseDate": close_date.isoformat() + "Z",
            "serviceAdvisorId": f"ADV-{random.randint(201, 299)}",
            "serviceSupervisorName": f"Service Manager {fake.name()}"
        },
        "customerLink": {
            "cdkCustomerId": "PENDING_UPSTREAM_OVERRIDE"
        },
        "vehicle": {
            "vin": fake.vin(),
            "odometerReading": random.randint(3000, 145000),
            "vehicleDetails": {
                "year": random.randint(2016, 2026),
                "make": "Toyota",
                "model": selected_car["model"],
                "bodyType": selected_car["bodyType"]
            }
        },
        # Top-level arrays optimized for rapid data warehousing analysis
        "opcodesList": opcodes_list,
        "rejectedOpcodesList": rejected_opcodes_list,
        "serviceJobLines": service_job_lines,
        "financialSummaryTotals": {
            "netPartsSum": total_parts_cost,
            "netLaborSum": total_labor_cost,
            "taxCharged": tax_amount,
            "totalInvoiceAmount": total_ro_invoice
        }
    }