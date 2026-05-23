import random
from datetime import datetime, timedelta
from faker import Faker
from schemas import SemanticServiceDetails, get_random_toyota

fake = Faker()

def generate_reynolds_payload(semantic: SemanticServiceDetails) -> dict:
    selected_car = get_random_toyota()
    is_new = random.choice([True, False])
    
    # R&R specific finance type mapping codes
    fin_type_code = random.choice(["F", "L", "C"]) # Finance, Lease, Cash
    pay_type_code = random.choice(["CP", "WARR", "INT"]) # Customer Pay, Warranty, Internal

    # Calculations for financials
    sell_price = round(random.uniform(24000.00, 68000.00), 2)
    down_pmt = round(random.uniform(1000.00, 7000.00), 2)
    
    parts_cost = round(random.uniform(45.00, 390.00), 2)
    labor_cost = round(random.uniform(85.00, 520.00), 2)
    tax_cost = round((parts_cost + labor_cost) * 0.08, 2)

    has_trade = random.choice([True, False])
    
    return {
        "DMS_SOURCE": "REYNOLDS_ERA_IGNITE",
        "STORE_NUMBER": f"STORE-{random.randint(10, 99)}",
        "TRANSACTION_DATE": datetime.today().strftime('%Y%m%d'),
        
        # 1. CUSTOMER IDENTITY PROPERTIES
        "CUST_NO_REF": f"REY-{fake.random_number(digits=6, fix_len=True)}",
        "CUST_FIRST_NAME": fake.first_name().upper(),
        "CUST_LAST_NAME": fake.last_name().upper(),
        "CUST_ZIP_CODE": fake.zipcode(),

        # 2. FIXED OPERATIONS & REPAIR LEDGER (SERVICE)
        "RO_NUMBER_ID": f"RO-{fake.random_number(digits=6, fix_len=True)}X",
        "RO_PAY_TYPE": pay_type_code,
        "JOB_01_OP_CODE": f"TOY-OP{random.randint(100, 999)}",
        "JOB_01_CONCERN": semantic.customer_complaint.upper(),
        "JOB_01_CAUSE": semantic.technician_diagnosis_and_cause.upper(),
        "JOB_01_CORRECTION": semantic.correction_action.upper(),
        "JOB_01_PARTS_TTL": parts_cost,
        "JOB_01_LABOR_TTL": labor_cost,
        "JOB_01_TAX_TTL": tax_cost,
        "JOB_01_NET_INVOICE": round(parts_cost + labor_cost + tax_cost, 2),
        "TECHNICIAN_ID_CODE": f"TECH-{random.randint(100, 199)}",

        # 3. VARIABLE OPERATIONS & RETAILED ASSETS (SALES)
        "DEAL_NUMBER_ID": f"DL-{fake.random_number(digits=5, fix_len=True)}",
        "DEAL_FINANCE_TYPE": fin_type_code,
        "VEH_VIN": fake.vin(),
        "VEH_YEAR": random.randint(2025, 2026) if is_new else random.randint(2016, 2024),
        "VEH_MAKE": "TOYOTA",
        "VEH_MODEL": selected_car["model"].upper(),
        "VEH_NEW_USED_IND": "N" if is_new else "U",
        "VEH_ODOMETER_VAL": random.randint(15, 120) if is_new else random.randint(25000, 115000),
        "FIN_SELLING_PRICE": sell_price,
        "FIN_DOWN_PAYMENT": down_pmt,
        "FIN_TERM_MONTHS": random.choice([36, 48, 60, 72]),
        "FIN_APR_RATE": round(random.uniform(3.4, 8.4), 2),

        # 4. VARIABLE OPERATIONS (TRADE-IN PROPERTIES)
        "TRADE_IN_INDICATOR": "Y" if has_trade else "N",
        "TRADE_VIN": fake.vin() if has_trade else None,
        "TRADE_YEAR": str(random.randint(2012, 2021)) if has_trade else None,
        "TRADE_MODEL": random.choice(["CAMRY", "COROLLA", "RAV4"]) if has_trade else None,
        "TRADE_ALLOWANCE_AMT": round(random.uniform(4000.00, 15000.00), 2) if has_trade else 0.00
    }