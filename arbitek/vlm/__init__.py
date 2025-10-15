"""VLM (Vision Language Model) integration module"""

from .client import VLMClient
from .novita import NovitaClient
from .fastvlm import FastVLMClient

__all__ = ["VLMClient", "NovitaClient", "FastVLMClient"]
