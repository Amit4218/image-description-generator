from pydantic import BaseModel
from typing import Any, Dict, List


class GeminiResponse(BaseModel):
    productName: str
    brand: List[str]
    type: str
    marketPrice: float | None
    currency: str | None
    description: str
    extra_data: Dict[str, Any]