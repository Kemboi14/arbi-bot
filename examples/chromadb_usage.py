"""
Example: Using ChromaDB for Vector Storage in Arbitek Bot

ChromaDB stores embeddings (vector representations) of data for:
- Semantic search of similar transactions
- Finding matching compliance rules
- Retrieving relevant risk patterns
"""

import chromadb
from chromadb.config import Settings
import openai
import os
from typing import List, Dict

# Initialize ChromaDB client
chroma_client = chromadb.HttpClient(
    host="localhost",
    port=8001,
    settings=Settings(anonymized_telemetry=False)
)

# Create or get a collection
collection = chroma_client.get_or_create_collection(
    name="transaction_patterns",
    metadata={"description": "Historical transaction patterns for risk assessment"}
)


def get_embedding(text: str) -> List[float]:
    """Generate embedding using OpenAI API"""
    client = openai.OpenAI(
        api_key=os.getenv("NOVITA_API_KEY"),
        base_url=os.getenv("NOVITA_API_URL", "https://api.novita.ai/openai")
    )
    
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    return response.data[0].embedding


def store_transaction_pattern(
    transaction_id: str,
    description: str,
    risk_level: str,
    metadata: Dict
):
    """Store a transaction pattern in ChromaDB"""
    
    # Generate embedding from description
    embedding = get_embedding(description)
    
    # Store in ChromaDB
    collection.add(
        ids=[transaction_id],
        embeddings=[embedding],
        documents=[description],
        metadatas=[{
            "risk_level": risk_level,
            **metadata
        }]
    )
    print(f"✅ Stored transaction pattern: {transaction_id}")


def find_similar_transactions(query: str, n_results: int = 5):
    """Find similar transactions using semantic search"""
    
    # Generate embedding for query
    query_embedding = get_embedding(query)
    
    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )
    
    print(f"\n🔍 Found {len(results['ids'][0])} similar transactions:")
    for i, (doc_id, document, metadata, distance) in enumerate(zip(
        results['ids'][0],
        results['documents'][0],
        results['metadatas'][0],
        results['distances'][0]
    )):
        print(f"\n{i+1}. ID: {doc_id}")
        print(f"   Description: {document}")
        print(f"   Risk Level: {metadata.get('risk_level')}")
        print(f"   Similarity: {1 - distance:.2%}")
    
    return results


# Example Usage
if __name__ == "__main__":
    print("🎯 ChromaDB Example - Transaction Pattern Storage\n")
    
    # Store some example patterns
    patterns = [
        {
            "id": "txn_001",
            "description": "Large wire transfer to offshore account, $50,000",
            "risk_level": "high",
            "metadata": {"amount": 50000, "type": "wire_transfer"}
        },
        {
            "id": "txn_002",
            "description": "Regular payroll deposit, $3,000",
            "risk_level": "low",
            "metadata": {"amount": 3000, "type": "payroll"}
        },
        {
            "id": "txn_003",
            "description": "Multiple small cash deposits under $10,000",
            "risk_level": "high",
            "metadata": {"amount": 9500, "type": "cash_deposit"}
        },
        {
            "id": "txn_004",
            "description": "Credit card payment, $500",
            "risk_level": "low",
            "metadata": {"amount": 500, "type": "credit_card"}
        }
    ]
    
    print("📥 Storing transaction patterns...")
    for pattern in patterns:
        store_transaction_pattern(
            pattern["id"],
            pattern["description"],
            pattern["risk_level"],
            pattern["metadata"]
        )
    
    print("\n" + "="*60)
    
    # Search for similar transactions
    query = "Wire transfer of $45,000 to foreign bank"
    print(f"\n🔎 Searching for: '{query}'")
    find_similar_transactions(query, n_results=3)
    
    print("\n" + "="*60)
    
    # Another search
    query2 = "Small cash deposit $8,000"
    print(f"\n🔎 Searching for: '{query2}'")
    find_similar_transactions(query2, n_results=3)
