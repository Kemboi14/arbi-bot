"""Novita AI API client implementation"""

from typing import Dict, Any, Optional
from PIL import Image
import httpx
import base64
import io
import structlog

logger = structlog.get_logger()


class NovitaClient:
    """
    Client for Novita AI API
    
    Provides access to advanced VLM capabilities via Novita's OpenAI-compatible API
    """
    
    def __init__(self, api_key: str, api_url: str):
        self.api_key = api_key
        self.api_url = api_url
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
        )
    
    async def _encode_image(self, image: Image.Image) -> str:
        """Encode PIL Image to base64 string"""
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return base64.b64encode(buffer.read()).decode("utf-8")
    
    async def ocr(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Perform OCR using Novita API
        """
        try:
            image_b64 = await self._encode_image(image)
            
            payload = {
                "model": "gpt-4-vision-preview",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extract all text from this image. Return only the text content."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_b64}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 1000
            }
            
            response = await self.client.post(
                f"{self.api_url}/v1/chat/completions",
                json=payload
            )
            response.raise_for_status()
            
            result = response.json()
            text = result["choices"][0]["message"]["content"]
            
            return {
                "task": "ocr",
                "text": text,
                "model": "novita-gpt4-vision"
            }
            
        except Exception as e:
            logger.error("novita.ocr.error", error=str(e))
            raise
    
    async def classify(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Classify image content
        """
        try:
            image_b64 = await self._encode_image(image)
            
            categories = options.get("categories") if options else None
            prompt = "Classify this image into relevant categories."
            if categories:
                prompt += f" Choose from: {', '.join(categories)}"
            
            payload = {
                "model": "gpt-4-vision-preview",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_b64}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 500
            }
            
            response = await self.client.post(
                f"{self.api_url}/v1/chat/completions",
                json=payload
            )
            response.raise_for_status()
            
            result = response.json()
            classification = result["choices"][0]["message"]["content"]
            
            return {
                "task": "classify",
                "classification": classification,
                "model": "novita-gpt4-vision"
            }
            
        except Exception as e:
            logger.error("novita.classify.error", error=str(e))
            raise
    
    async def extract_entities(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract entities from image
        """
        try:
            image_b64 = await self._encode_image(image)
            
            payload = {
                "model": "gpt-4-vision-preview",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """Analyze this image and extract all entities. 
                                Return a JSON object with:
                                - objects: list of detected objects
                                - people: list of detected people
                                - text: any text found
                                - locations: any identifiable locations
                                - brands: any visible brands or logos
                                - anomalies: any suspicious or unusual elements"""
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_b64}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 1500
            }
            
            response = await self.client.post(
                f"{self.api_url}/v1/chat/completions",
                json=payload
            )
            response.raise_for_status()
            
            result = response.json()
            entities_text = result["choices"][0]["message"]["content"]
            
            # Try to parse as JSON, fallback to text
            try:
                import json
                entities = json.loads(entities_text)
            except:
                entities = {"raw": entities_text}
            
            return {
                "task": "extract_entities",
                "entities": entities,
                "model": "novita-gpt4-vision"
            }
            
        except Exception as e:
            logger.error("novita.extract_entities.error", error=str(e))
            raise
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
