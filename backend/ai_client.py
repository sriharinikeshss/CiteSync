"""
CiteSync — AI Client (Mistral)
Connects to Mistral API via mistralai Python SDK.
All LLM calls are routed through this module. If no API key is set,
the client falls back to deterministic heuristics so the pipeline still works.
We use Mistral's 'open-mistral-nemo' model which has a generous free tier limit that resets quickly.
"""
import os
import json
import re
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8-sig") as f:
        for line in f:
            if line.startswith("MISTRAL_API_KEY="):
                os.environ["MISTRAL_API_KEY"] = line.split("=", 1)[1].strip()

load_dotenv(dotenv_path=env_path, override=True)

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "").strip()
_mistral_client = None


def _get_client():
    """Lazily initialize the Mistral client."""
    global _mistral_client
    if _mistral_client is not None:
        return _mistral_client
    if not MISTRAL_API_KEY or MISTRAL_API_KEY == "your_mistral_api_key_here":
        return None
    try:
        from mistralai import Mistral
        _mistral_client = Mistral(api_key=MISTRAL_API_KEY)
        return _mistral_client
    except Exception:
        return None


def _call_mistral(prompt: str) -> str:
    """Send a prompt to Mistral and return the text response."""
    client = _get_client()
    if client is None:
        return ""
    try:
        response = client.chat.complete(
            model="open-mistral-nemo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[AI Client] Mistral call failed: {e}")
        return ""


def _extract_json(text: str) -> dict:
    """Pull a JSON object out of a Mistral response."""
    # Try to find JSON block in markdown code fences
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    return {}


# ── Public API ─────────────────────────────────────────────────────────────────

def classify_structure(blocks: list[dict]) -> list[dict]:
    """
    Given a list of text blocks with type_hint, use Mistral to classify
    any blocks where the heuristic was uncertain (type_hint='other').
    Returns the same list with block_type filled in.

    Falls back to 'paragraph' if Mistral is unavailable.
    """
    uncertain = [b for b in blocks if b.get("block_type") == "other"]
    if not uncertain:
        return blocks

    client = _get_client()
    if client is None:
        # Heuristic fallback: anything unclassified becomes paragraph
        for b in blocks:
            if b["block_type"] == "other":
                b["block_type"] = "paragraph"
        return blocks

    for block in uncertain:
        prompt = f"""You are analyzing an academic research paper.
Classify the following text block into exactly ONE of these categories:
title | authors | abstract | heading | paragraph | figure_caption | table_caption | reference_list | other

Text: \"\"\"{block['text'][:500]}\"\"\"

Reply with ONLY the category label, nothing else."""
        result = _call_mistral(prompt).strip().lower()
        valid = {"title", "authors", "abstract", "heading", "paragraph",
                 "figure_caption", "table_caption", "reference_list", "other"}
        
        # Mistral sometimes includes punctuation, strip it
        result = re.sub(r'[^a_z]', '', result.replace('_', 'x_x')).replace('x_x', '_')
        
        block["block_type"] = result if result in valid else "paragraph"

    return blocks


def interpret_guidelines(guideline_text: str) -> dict:
    """
    Use Mistral to parse custom journal guideline text and return
    a structured formatting rules dict.

    Falls back to APA defaults if Mistral is unavailable.
    """
    apa_defaults = {
        "style_name": "Custom",
        "font": "Times New Roman",
        "font_size": 12,
        "line_spacing": "double",
        "citation_style": "apa",
        "reference_order": "alphabetical",
    }

    client = _get_client()
    if client is None:
        print("[AI Client] No API key — using APA defaults for custom guidelines.")
        return apa_defaults

    prompt = f"""You are a formatting rules parser for academic journals.
Read the following journal guidelines text and extract the formatting rules.
Return a JSON object with these keys (use null if not mentioned):
- font (string)
- font_size (number)
- line_spacing ("single" | "double" | "1.5")
- citation_style ("apa" | "ieee" | "vancouver" | "chicago" | "mla")
- reference_order ("alphabetical" | "citation_order")
- margins (object with top/bottom/left/right in inches)
- abstract_max_words (number)

Guidelines text:
\"\"\"
{guideline_text[:3000]}
\"\"\"

Return ONLY valid JSON, no explanation."""

    raw = _call_mistral(prompt)
    parsed = _extract_json(raw)

    if not parsed:
        return apa_defaults

    # Merge with defaults so all keys are always present
    return {**apa_defaults, **{k: v for k, v in parsed.items() if v is not None}}
