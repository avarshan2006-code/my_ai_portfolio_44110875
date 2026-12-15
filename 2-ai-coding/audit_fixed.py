"""Fixed product copy audit logic with alphanumeric spec verification and exact keyword-count check."""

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
    raw_keywords = generated.get("keywords", [])
    if not isinstance(raw_keywords, list):
        raw_keywords = []

    # FIX 1: Validate keyword count BEFORE slicing or formatting.
    cleaned_keywords: List[str] = [clean_str(k) for k in raw_keywords if clean_str(k)]
    keywords_valid_5 = len(cleaned_keywords) == 5

    title_len = len(title)
    desc_words = len(re.findall(r"\b\w+\b", description))
    title_ok = 0 < title_len <= 70
    word_count_ok = 60 <= desc_words <= 90

    allowed = allowed_tokens_from_row(row)
    # FIX 2: Extract alphanumeric tokens [a-z0-9]+ across both title and description
    # and check any token containing digits OR length >= 4 against allowed row tokens.
    combined_copy_tokens = re.findall(r"[a-z0-9]+", f"{title} {description}".lower())
    unverified_terms = sorted(
        {
            tok
            for tok in combined_copy_tokens
            if (any(ch.isdigit() for ch in tok) or len(tok) >= 4) and tok not in allowed
        }
    )

    combined_lower = f"{title} {description} {' '.join(cleaned_keywords)}".lower()
    banned_hits = [b for b in BANNED_CLAIMS if b in combined_lower]

    return {
        "product_id": clean_str(row.get("product_id", "")),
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
