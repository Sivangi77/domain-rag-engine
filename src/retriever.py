from typing import Any, Dict, List
from qdrant_client import QdrantClient
from llama_index.core import VectorStoreIndex
from llama_index.vector_stores.qdrant import QdrantVectorStore


class HybridRetriever:
    def __init__(self, host: str, port: int, collection_name: str, top_k: int = 5):
        self.top_k = top_k
        client = QdrantClient(host=host, port=port)
        vector_store = QdrantVectorStore(client=client, collection_name=collection_name)
        index = VectorStoreIndex.from_vector_store(vector_store=vector_store)
        self._retriever = index.as_retriever(similarity_top_k=top_k)

    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        nodes = self._retriever.retrieve(query)
        results = []
        for item in nodes:
            metadata = item.node.metadata or {}
            results.append(
                {
                    "text": item.node.get_content(),
                    "score": round(float(item.score or 0.0), 4),
                    "source": metadata.get("file_name", "unknown"),
                }
            )
        return results