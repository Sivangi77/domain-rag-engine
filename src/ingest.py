from pathlib import Path
from typing import List
import yaml
from qdrant_client import QdrantClient
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.qdrant import QdrantVectorStore


def load_config(config_path: str = "config/config.yaml.example") -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def ingest_directory(data_dir: str, config_path: str = "config/config.yaml.example") -> int:
    cfg = load_config(config_path)
    path = Path(data_dir)
    if not path.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    documents = SimpleDirectoryReader(input_dir=str(path), recursive=True).load_data()
    splitter = SentenceSplitter(
        chunk_size=cfg["retrieval"]["chunk_size"],
        chunk_overlap=cfg["retrieval"]["chunk_overlap"],
    )
    nodes = splitter.get_nodes_from_documents(documents)

    client = QdrantClient(host=cfg["qdrant"]["host"], port=cfg["qdrant"]["port"])
    vector_store = QdrantVectorStore(
        client=client,
        collection_name=cfg["qdrant"]["collection_name"],
    )
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    VectorStoreIndex(nodes, storage_context=storage_context)
    return len(nodes)