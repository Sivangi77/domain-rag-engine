from typing import Any, Dict, List


class CrossEncoderReranker:
    def __init__(self, top_n: int = 3):
        self.top_n = top_n

    def rerank(self, query: str, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        ranked = sorted(chunks, key=lambda item: item.get("score", 0.0), reverse=True)
        return ranked[: self.top_n]