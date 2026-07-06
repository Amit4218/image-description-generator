from src.schemas.gemini_response import GeminiResponse
from typing import List
from pydantic import Field


class ProductInfo(GeminiResponse):
    image_urls: List[str]
    


class EditProductInfo(ProductInfo):
    id: str | None = Field(alias="_id", default=None)
