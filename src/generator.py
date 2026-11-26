from pathlib import Path
from typing import Any, Dict, List


class ResponseGenerator:
    def __init__(self, prompts_dir: str = "prompts"):
        self.prompts_dir = Path(prompts_dir)
        self.qa_template = self._read_prompt("qa_template.prompt")

    def _read_prompt(self, filename: str) -> str:
        path = self.prompts_dir / filename
        return path.read_text(encoding="utf-8")

    def build_prompt(self, query: str, chunks: List[Dict[str, Any]], history: str = "") -> str:
        context_str = "\n\n".join(
            f"[{c['source']}] {c['text']}" for c in chunks
        ) or "No matching context found."
        prompt = self.qa_template.format(context_str=context_str, query_str=query)
        if history:
            prompt = f"Conversation History:\n{history}\n\n{prompt}"
        return prompt

    def suggest_related_queries(self, query: str, chunks: List[Dict[str, Any]]) -> List[str]:
        sources = sorted({c["source"] for c in chunks if c.get("source")})
        if not sources:
            return [f"What background concepts relate to {query}?"]
        return [
            f"What are the key constraints mentioned in {sources[0]}?",
            f"Summarize the implementation details related to: {query}",
        ]