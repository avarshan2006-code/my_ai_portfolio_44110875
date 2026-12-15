"""Original AI-generated output audit logic (contains a bug in spec & keyword validation)."""

import re
from typing import Any, Dict, List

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

BANNED_CLAIMS = [
    "best in india",
    "clinically proven",
    "100% guaranteed",
    "miracle",
    "#1",
    "number one",
]


def clean_str(val: Any) -> str:
    if val is None:
        return ""
    return str(val).strip()


def allowed_tokens_from_row(row: Dict[str, Any]) -> set[str]:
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


def audit_generated_output(row: Dict[str, Any], generated: Dict[str, Any]) -> Dict[str, Any]:
    title = clean_str(generated.get("title", ""))
    description = clean_str(generated.get("description", ""))
    keywords = generated.get("keywords", [])
    if not isinstance(keywords, list):
        keywords = []
    # BUG 1: Truncates to 5 keywords BEFORE checking whether the model actually returned 5.
    keywords = [clean_str(k) for k in keywords if clean_str(k)][:5]

    title_len = len(title)
    desc_words = len(re.findall(r"\b\w+\b", description))
    title_ok = 0 < title_len <= 70
    word_count_ok = 60 <= desc_words <= 90

    allowed = allowed_tokens_from_row(row)
    # BUG 2: Uses [a-z]+ instead of [a-z0-9]+, so hallucinated numeric specs like
    # "256gb", "10000mah", or "50" are completely skipped during verification!
    desc_tokens = re.findall(r"[a-z]+", description.lower())
    unverified_words = [
        tok for tok in desc_tokens if len(tok) >= 4 and tok not in allowed
    ]
    unverified_words = sorted(set(unverified_words))

    combined_lower = f"{title} {description} {' '.join(keywords)}".lower()
    banned_hits = [b for b in BANNED_CLAIMS if b in combined_lower]

    return {
        "product_id": clean_str(row.get("product_id", "")),
        "generated_title": title,
        "title_chars": title_len,
        "title_valid_<=70": title_ok,
        "generated_description": description,
        "description_words": desc_words,
        "word_count_valid_60_90": word_count_ok,
        "keywords": ", ".join(keywords),
        "keywords_count": len(keywords),
        "unverified_terms": ", ".join(unverified_words) if unverified_words else "None",
        "banned_claims_found": ", ".join(banned_hits) if banned_hits else "None",
    }
