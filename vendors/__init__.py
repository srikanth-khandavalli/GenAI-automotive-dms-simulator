# vendors/__init__.py

from .cdk_sales import generate_cdk_sales
from .cdk_service import generate_cdk_service
from .cdk_customer import generate_cdk_customer
from .reynolds import generate_reynolds_payload
from .dealertrack import generate_dealertrack_payload

__version__ = "1.0.0"
__all__ = [
    "generate_cdk_sales",
    "generate_cdk_service",
    "generate_cdk_customer",
    "generate_reynolds_payload",
    "generate_dealertrack_payload"
]