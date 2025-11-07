"""Heavy extraction wizard that calls an LLM to build JSON summaries."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import List, Sequence

import pdfplumber
from openai import OpenAI

from .instructions import HEAVY_INSTRUCTIONS
from .prompts import HEAVY_SYSTEM_PROMPT, HEAVY_USER_PROMPT_TEMPLATE


def read_document(path: Path) -> str:
    """Return the plain text content for a PDF or text file."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        with pdfplumber.open(path) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        return "\n\n".join(pages)
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    raise ValueError(f"Unsupported file type: {suffix}")


def chunk_text(text: str, *, max_chars: int = 12000) -> List[str]:
    """Split text into safe chunks for API calls."""
    paragraphs = text.split("\n\n")
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        para_len = len(para) + 2
        if current and current_len + para_len > max_chars:
            chunks.append("\n\n".join(current))
            current = [para]
            current_len = len(para)
        else:
            current.append(para)
            current_len += para_len
    if current:
        chunks.append("\n\n".join(current))
    if not chunks:
        return [text]
    return chunks


def prepare_user_prompt(chunks: Sequence[str]) -> str:
    """Return the user prompt with document content embedded."""
    formatted_chunks = []
    for idx, chunk in enumerate(chunks, start=1):
        formatted_chunks.append(f"### Fragmento {idx}\n{chunk}")
    document_content = "\n\n".join(formatted_chunks)
    return HEAVY_USER_PROMPT_TEMPLATE.format(
        instructions=HEAVY_INSTRUCTIONS,
        document_content=document_content,
    )


def call_model(*, api_key: str | None, model: str, prompt: str, temperature: float, max_output_tokens: int) -> str:
    """Invoke the OpenAI Responses API and return the text output."""
    client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": HEAVY_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )
    text = getattr(response, "output_text", None)
    if not text:
        raise RuntimeError("The model response did not contain text output.")
    return text


def parse_json(response_text: str) -> dict:
    """Parse the response from the model and return the JSON payload."""
    try:
        return json.loads(response_text)
    except json.JSONDecodeError as exc:
        raise ValueError("The model did not return valid JSON.") from exc


def extract_markets(
    path: Path,
    *,
    model: str,
    api_key: str | None = None,
    temperature: float = 0,
    max_output_tokens: int = 2000,
    max_chunk_chars: int = 12000,
) -> dict:
    """Run the heavy extraction pipeline for a single report."""
    text = read_document(path)
    chunks = chunk_text(text, max_chars=max_chunk_chars)
    prompt = prepare_user_prompt(chunks)
    response_text = call_model(
        api_key=api_key,
        model=model,
        prompt=prompt,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )
    return parse_json(response_text)
