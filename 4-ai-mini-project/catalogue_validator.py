"""Pure-Python validation and Responsible AI audit helpers for AI-44."""

import math
import re
from typing import Any, Dict, List, Mapping

MODEL_NAME = "openai/gpt-oss-20b"

REQUIRED_COLUMNS = [
    "product_id",
    "category",
    "brand",
    "material",
    "color",
    "size",
    "price",
    "features",
]

KEY_ATTRIBUTES = ["category", "brand", "material", "color", "size", "features"]

BANNED_CLAIMS = [
    "best in india",
    "clinically proven",
    "100% guaranteed",
    "miracle",
    "#1",
    "number one",
]

SYSTEM_PROMPT_TEMPLATE = """You are a strict e-commerce copywriter.
Write product copy using ONLY the facts explicitly provided in the product record.
Tone: {tone}
- If tone is "Premium": refined, polished, elevated phrasing without hype or unverifiable claims.
- If tone is "Friendly": warm, approachable, clear, helpful phrasing without hype or unverifiable claims.

Hard rules:
1. Never invent attributes, materials, colors, sizes, prices, features, or claims not present in the row.
2. Never use unverifiable claims such as "best in India" or "clinically proven".
3. "title" must be 70 characters or fewer.
4. "description" must be between 60 and 90 words (target 70-80 words).
5. "keywords" must be a list of exactly 5 short search keywords grounded in the row.
6. Return ONLY valid JSON with keys: "product_id", "title", "description", "keywords".
"""


def clean_str(val: Any) -> str:
    """Convert a cell value to a stripped string, treating None/NaN as empty."""
    if val is None:
        return ""
    if isinstance(val, float) and math.isnan(val):
        return ""
    text = str(val).strip()
    return "" if text.lower() == "nan" else text


def find_missing_attributes(row: Mapping[str, Any]) -> List[str]:
    """Return required attribute names that are blank or missing in a product row."""
    missing = [col for col in KEY_ATTRIBUTES if not clean_str(row.get(col, ""))]
    if clean_str(row.get("price", "")) == "":
        missing.append("price")
    return missing


def allowed_tokens_from_row(row: Mapping[str, Any]) -> set[str]:
    """Build the set of allowed alphanumeric tokens grounded in the product row plus connectors."""
    text_parts = [clean_str(row.get(col, "")) for col in REQUIRED_COLUMNS]
    combined = " ".join(text_parts).lower()
    tokens = set(re.findall(r"[a-z0-9]+", combined))
    common_words = {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "has", "in", "is", "it", "its", "made", "of", "on", "or", "our",
        "the", "this", "to", "with", "your", "designed", "crafted", "ideal",
        "suitable", "everyday", "use", "item", "product", "features",
        "feature", "size", "color", "colour", "material", "price", "inr", "rs",
    }
    return tokens | common_words


def audit_generated_output(
    row: Mapping[str, Any], generated: Mapping[str, Any]
) -> Dict[str, Any]:
    """Validate title length, description word count, exact 5 keywords, groundedness, and banned claims."""
    title = clean_str(generated.get("title", ""))
    description = clean_str(generated.get("description", ""))
    raw_keywords = generated.get("keywords", [])
    if not isinstance(raw_keywords, list):
        raw_keywords = []

    cleaned_keywords = [clean_str(k) for k in raw_keywords if clean_str(k)]
    keywords_valid_5 = len(cleaned_keywords) == 5

    title_len = len(title)
    desc_words = len(re.findall(r"\b\w+\b", description))
    title_ok = 0 < title_len <= 70
    word_count_ok = 60 <= desc_words <= 90

    allowed = allowed_tokens_from_row(row)
    copy_tokens = re.findall(r"[a-z0-9]+", f"{title} {description}".lower())
    unverified_terms = sorted(
        {
            tok
            for tok in copy_tokens
            if (any(ch.isdigit() for ch in tok) or len(tok) >= 4) and tok not in allowed
        }
    )

    combined_lower = f"{title} {description} {' '.join(cleaned_keywords)}".lower()
    banned_hits = [b for b in BANNED_CLAIMS if b in combined_lower]

    return {
        "product_id": clean_str(row.get("product_id", "")),
        "original_title_preview": f"{clean_str(row.get('brand', ''))} {clean_str(row.get('category', ''))}".strip(),
        "original_description": (
            f"Category: {clean_str(row.get('category', '')) or 'N/A'} | "
            f"Brand: {clean_str(row.get('brand', '')) or 'N/A'} | "
            f"Material: {clean_str(row.get('material', '')) or 'N/A'} | "
            f"Color: {clean_str(row.get('color', '')) or 'N/A'} | "
            f"Size: {clean_str(row.get('size', '')) or 'N/A'} | "
            f"Price: {clean_str(row.get('price', '')) or 'N/A'} | "
            f"Features: {clean_str(row.get('features', '')) or 'N/A'}"
        ),
        "generated_title": title,
        "title_chars": title_len,
        "title_valid_<=70": title_ok,
        "generated_description": description,
        "description_words": desc_words,
        "word_count_valid_60_90": word_count_ok,
        "keywords": ", ".join(cleaned_keywords[:5]),
        "keywords_count": len(cleaned_keywords),
        "keywords_valid_==5": keywords_valid_5,
        "unverified_terms": ", ".join(unverified_terms) if unverified_terms else "None",
        "banned_claims_found": ", ".join(banned_hits) if banned_hits else "None",
    }
