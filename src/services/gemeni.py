import httpx
from google import genai
from google.genai import types

from src.config.settings import settings
from src.schemas.gemini_response import GeminiResponse


class GeminiAPI:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.http_client = httpx.AsyncClient(timeout=300)

    async def image_to_part(self, image_url: str):
        r = await self.http_client.get(image_url)
        r.raise_for_status()

        return types.Part.from_bytes(
            data=r.content,
            mime_type=r.headers["Content-Type"],
        )

    async def generate_image_description(self, image_urls: list[str]) -> GeminiResponse:
        parts = [
            """
            These images may represent different views of the same product.
            Combine information across all images.
            Do not treat each image independently unless they clearly show different products.
            Extract all visible product information.
            Return only valid JSON.
            """
        ]
        
        
        for url in image_urls:
            parts.append(await self.image_to_part(url)) # type: ignore
            

        response = await self.client.aio.models.generate_content(
            model="gemini-2.5-flash",
            contents=parts,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=GeminiResponse,
                system_instruction="""
                You are an expert product analyzer.
                Analyze every provided image.
                For each unique product, extract only information that is directly visible or can be reasonably inferred.
                Return ONLY valid JSON.
                
                Schema:
                    {
                        "productName": "",
                        "brand": [],
                        "type": "",
                        "marketPrice": null,
                        "currency": null,
                        "description": "",
                        "extra_data": {}
                    }
                    
                Rules:
                - Never invent a price.
                - If a field is unknown, use null.
                - If multiple brands are visible, include all.
                - Include dimensions, color, material, labels, serial numbers, packaging text, model numbers, etc. inside extra_data.
                - Do not output markdown.
                - Do not wrap the JSON inside ``` blocks.
                """,
            ),
        )

        if response.text is None:
            raise ValueError("Gemini response contains no text")
        
        return GeminiResponse.model_validate_json(response.text)

