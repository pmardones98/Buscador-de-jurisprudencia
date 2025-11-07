"""Lightweight answering wizard that consumes pre-extracted JSON."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Iterable, List, Sequence

from openai import OpenAI

from .instructions import LIGHT_INSTRUCTIONS
from .prompts import LIGHT_CONTEXT_HEADER, LIGHT_SYSTEM_PROMPT, LIGHT_USER_PROMPT_TEMPLATE


class KnowledgeBase:
    """Load and query JSON files produced by the heavy extractor."""

    def __init__(self, records: Sequence[dict]):
        self.records = list(records)

    @classmethod
    def from_paths(cls, paths: Iterable[Path]) -> "KnowledgeBase":
        payload: List[dict] = []
        for path in paths:
            data = json.loads(path.read_text(encoding="utf-8"))
            payload.append(data)
        return cls(payload)

    def to_json(self) -> str:
        return json.dumps(self.records, ensure_ascii=False, indent=2)

    def search(self, query: str) -> List[dict]:
        normalized_query = query.lower()
        matches: List[dict] = []
        for record in self.records:
            record_text = json.dumps(record, ensure_ascii=False).lower()
            if normalized_query in record_text:
                matches.append(record)
        return matches or self.records


def build_prompt(query: str, data: List[dict]) -> str:
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    context = LIGHT_CONTEXT_HEADER.format(json_payload=payload)
    return "\n\n".join(
        [
            LIGHT_USER_PROMPT_TEMPLATE,
            query,
            "",
            context,
            "",
            LIGHT_INSTRUCTIONS,
        ]
    )


def answer_query(
    *,
    query: str,
    knowledge_base: KnowledgeBase,
    model: str,
    api_key: str | None = None,
    temperature: float = 0.2,
    max_output_tokens: int = 1000,
) -> str:
    """Call the lightweight model to craft an answer using the JSON knowledge base."""
    matches = knowledge_base.search(query)
    prompt = build_prompt(query, matches)
    client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": LIGHT_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )
    text = getattr(response, "output_text", None)
    if not text:
        raise RuntimeError("The model response did not contain text output.")
    return text
