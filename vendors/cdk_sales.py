import random
from datetime import datetime
from faker import Faker
from schemas import SemanticSalesDetails, get_random_toyota

fake = Faker()

def generate_cdk_sales(semantic: SemanticSalesDetails) -> dict:
    sold_car = get_random_toyota()
    trade_car = get_random_toyota()

    is_new = random.choice([True, False])
    year_sold = random.randint(2025, 2026) if is_new else random.randint(2016, 2024)
    odometer_sold = random.randint(10, 150) if is_new else random.randint(30000, 110000)

    has_trade_in = random.choice([True, False])
    trade_in_payload = None
    
    if has_trade_in:
        trade_in_payload = {
            "tradeInVin": fake.vin(),
            "tradeInYear": random.randint(2011, 2021),
            "tradeInMake": "Toyota",
            "tradeInModel": trade_car["model"],
            "tradeInOdometer": random.randint(65000, 160000),
            "tradeInAllowanceAmount": round(random.uniform(5000.00, 22000.00), 2),
            "tradeInPayoffAmount": random.choice([0.00, round(random.uniform(1500.00, 6000.00), 2)])
        }

    return {
        "api_endpoint": "CDKDrive.ModernRetail.FISales.V1",
        "dealId": f"DEAL-{fake.random_number(digits=6, fix_len=True)}",
        "dealDate": datetime.today().strftime('%Y-%m-%d'),
        "dealStatus": random.choice(["APPROVED", "DELIVERED"]),
        "customerLink": {
            "cdkCustomerId": f"C-{fake.random_number(digits=6)}"
        },
        "financials": {
            "dealType": random.choice(["FINANCE", "LEASE", "CASH"]),
            "sellingPrice": round(random.uniform(22000.00, 75000.00), 2),
            "downPayment": round(random.uniform(1000.00, 10000.00), 2),
            "financeTermMonths": random.choice([36, 48, 60, 72]),
            "interestRatePercentage": round(random.uniform(2.9, 7.9), 2)
        },
        "soldVehicle": {
            "vin": fake.vin(),
            "year": year_sold,
            "make": "Toyota",
            "model": sold_car["model"],
            "bodyType": sold_car["bodyType"],
            "newUsedIndicator": "NEW" if is_new else "USED",
            "odometerAtSale": odometer_sold
        },
        "tradeInLine": trade_in_payload,
        "dealAuditing": {
            "underwriterNotes": semantic.negotiation_notes
        }
    }