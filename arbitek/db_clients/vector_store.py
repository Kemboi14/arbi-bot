"""Vector store for embeddings and similarity search"""

from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings as ChromaSettings
import structlog

from ..config import settings

logger = structlog.get_logger()


class VectorStore:
    """
    Vector store using ChromaDB for:
    - Storing image/text embeddings
    - Similarity search
    - Semantic retrieval
    """
    
    _instance = None
    _client: Optional[chromadb.Client] = None
    _collection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            if settings.vector_store_type == "chromadb":
                self._init_chromadb()
            else:
                logger.warning("vector_store.unsupported_type", type=settings.vector_store_type)
    
    def _init_chromadb(self):
        """Initialize ChromaDB client"""
        try:
            self._client = chromadb.Client(
                ChromaSettings(
                    chroma_db_impl="duckdb+parquet",
                    persist_directory=settings.chroma_persist_dir
                )
            )
            
            # Get or create collection
            self._collection = self._client.get_or_create_collection(
                name="arbitek_embeddings",
                metadata={"description": "Arbitek Bot embeddings"}
            )
            
            logger.info("vector_store.chromadb_initialized", persist_dir=settings.chroma_persist_dir)
        except Exception as e:
            logger.error("vector_store.init_failed", error=str(e))
            raise
    
    async def add_embedding(
        self,
        embedding_id: str,
        embedding: List[float],
        metadata: Optional[Dict[str, Any]] = None,
        document: Optional[str] = None
    ) -> bool:
        """
        Add an embedding to the vector store
        
        Args:
            embedding_id: Unique identifier for the embedding
            embedding: Vector embedding
            metadata: Optional metadata dictionary
            document: Optional text document associated with embedding
        """
        try:
            self._collection.add(
                embeddings=[embedding],
                ids=[embedding_id],
                metadatas=[metadata] if metadata else None,
                documents=[document] if document else None
            )
            
            logger.info("vector_store.add_embedding", embedding_id=embedding_id)
            return True
        except Exception as e:
            logger.error("vector_store.add_embedding_failed", embedding_id=embedding_id, error=str(e))
            return False
    
    async def query_similar(
        self,
        query_embedding: List[float],
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query for similar embeddings
        
        Args:
            query_embedding: Query vector
            n_results: Number of results to return
            where: Optional metadata filter
        
        Returns:
            Dictionary with ids, distances, metadatas, and documents
        """
        try:
            results = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )
            
            logger.info("vector_store.query_similar", n_results=n_results)
            return results
        except Exception as e:
            logger.error("vector_store.query_similar_failed", error=str(e))
            return {"ids": [], "distances": [], "metadatas": [], "documents": []}
    
    async def get_embedding(self, embedding_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific embedding by ID"""
        try:
            result = self._collection.get(
                ids=[embedding_id],
                include=["embeddings", "metadatas", "documents"]
            )
            
            if result["ids"]:
                return {
                    "id": result["ids"][0],
                    "embedding": result["embeddings"][0] if result.get("embeddings") else None,
                    "metadata": result["metadatas"][0] if result.get("metadatas") else None,
                    "document": result["documents"][0] if result.get("documents") else None
                }
            return None
        except Exception as e:
            logger.error("vector_store.get_embedding_failed", embedding_id=embedding_id, error=str(e))
            return None
    
    async def delete_embedding(self, embedding_id: str) -> bool:
        """Delete an embedding"""
        try:
            self._collection.delete(ids=[embedding_id])
            logger.info("vector_store.delete_embedding", embedding_id=embedding_id)
            return True
        except Exception as e:
            logger.error("vector_store.delete_embedding_failed", embedding_id=embedding_id, error=str(e))
            return False
    
    async def count(self) -> int:
        """Get total count of embeddings"""
        try:
            return self._collection.count()
        except Exception as e:
            logger.error("vector_store.count_failed", error=str(e))
            return 0
    
    def persist(self):
        """Persist the vector store to disk"""
        try:
            if self._client:
                self._client.persist()
                logger.info("vector_store.persisted")
        except Exception as e:
            logger.error("vector_store.persist_failed", error=str(e))
