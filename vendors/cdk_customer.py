import random
from faker import Faker
from schemas import SemanticCustomerDetails

fake = Faker()

def generate_cdk_customer(semantic: SemanticCustomerDetails) -> dict:
    return {
        "api_endpoint": "CDKDrive.Customer.V1",
        "cdkCustomerId": f"CUST-{fake.random_number(digits=6, fix_len=True)}",
        "individual": {
            "firstName": fake.first_name(),
            "lastName": fake.last_name(),
            "postalAddress": {
                "line1": fake.street_address(),
                "cityName": fake.city(),
                "stateCode": fake.state_abbr(),
                "postalCode": fake.zipcode()
            },
            "telecom": {
                "phone": fake.bothify(text="(###) ###-####"),
                "email": fake.email()
            }
        },
        "marketingPermissions": {
            "allowTextPrompt": random.choice([True, False]),
            "allowEmailPrompt": True
        },
        "internalMetadata": {
            "profileNotes": semantic.customer_background
        }
    }