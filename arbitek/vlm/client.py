"""Unified VLM client interface"""

from typing import Dict, Any, Optional, List
from PIL import Image
import structlog

from .novita import NovitaClient
from .fastvlm import FastVLMClient
from ..config import settings

logger = structlog.get_logger()


class VLMClient:
    """
    Unified VLM client that orchestrates between FastVLM and Novita API
    
    Provides a single interface for:
    - OCR (Optical Character Recognition)
    - Image classification
    - Entity extraction
    - Embeddings generation
    """
    
    def __init__(self):
        self.novita_client = NovitaClient(
            api_key=settings.novita_api_key,
            api_url=settings.novita_api_url
        )
        self.fastvlm_client = FastVLMClient()
        
    async def process_image(
        self,
        image: Image.Image,
        task: str = "auto",
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process an image with the appropriate VLM model
        
        Args:
            image: PIL Image object
            task: Task type (ocr, classify, extract, embed, auto)
            options: Additional task-specific options
        
        Returns:
            Processed results dictionary
        """
        options = options or {}
        
        try:
            logger.info("vlm.process_image.start", task=task)
            
            # Route to appropriate model based on task
            if task == "ocr":
                result = await self.extract_text(image, options)
            elif task == "classify":
                result = await self.classify_image(image, options)
            elif task == "extract":
                result = await self.extract_entities(image, options)
            elif task == "embed":
                result = await self.generate_embeddings(image, options)
            else:  # auto
                # Run multiple tasks and combine results
                result = await self._auto_process(image, options)
            
            logger.info("vlm.process_image.complete", task=task)
            return result
            
        except Exception as e:
            logger.error("vlm.process_image.error", task=task, error=str(e))
            raise
    
    async def extract_text(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract text from image using OCR
        
        Uses FastVLM for fast local processing
        """
        try:
            text = await self.fastvlm_client.ocr(image, options)
            
            return {
                "task": "ocr",
                "text": text,
                "model": "fastvlm"
            }
        except Exception as e:
            logger.error("vlm.extract_text.error", error=str(e))
            # Fallback to Novita if FastVLM fails
            return await self.novita_client.ocr(image, options)
    
    async def classify_image(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Classify image content
        
        Uses Novita API for advanced classification
        """
        return await self.novita_client.classify(image, options)
    
    async def extract_entities(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract entities from image (objects, people, text, etc.)
        
        Uses Novita API for comprehensive entity extraction
        """
        return await self.novita_client.extract_entities(image, options)
    
    async def generate_embeddings(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate vector embeddings for image
        
        Uses FastVLM for efficient embedding generation
        """
        embeddings = await self.fastvlm_client.embed(image, options)
        
        return {
            "task": "embed",
            "embeddings": embeddings,
            "dimension": len(embeddings) if embeddings else 0,
            "model": "fastvlm"
        }
    
    async def _auto_process(
        self,
        image: Image.Image,
        options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Automatically process image with multiple tasks
        """
        results = {
            "task": "auto",
            "results": {}
        }
        
        # Run OCR
        try:
            ocr_result = await self.extract_text(image, options)
            results["results"]["ocr"] = ocr_result
        except Exception as e:
            logger.error("vlm.auto_process.ocr_failed", error=str(e))
        
        # Run classification
        try:
            classify_result = await self.classify_image(image, options)
            results["results"]["classification"] = classify_result
        except Exception as e:
            logger.error("vlm.auto_process.classify_failed", error=str(e))
        
        # Run entity extraction
        try:
            entities_result = await self.extract_entities(image, options)
            results["results"]["entities"] = entities_result
        except Exception as e:
            logger.error("vlm.auto_process.entities_failed", error=str(e))
        
        return results
