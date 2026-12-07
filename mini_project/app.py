import io
import json
import os
import re
from typing import Any, Dict, List

from groq import Groq
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="AI-44 Product Catalogue Description Writer", layout="wide"
)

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

# Prompts stored here so you can also mirror them in prompts/prompts.md
SYSTEM_PROMPT_TEMPLATE = """You are a strict e-commerce copywriter.
Write product copy using ONLY the facts explicitly provided in the product record.
Tone: {tone}
- If tone is "Premium": refined, polished, elevated phrasing without hype or unverifiable claims.
- If tone is "Friendly": warm, approachable, clear, helpful phrasing without hype or unverifiable claims.

Hard rules:
1. Never invent attributes, materials, colors, sizes, prices, features, or claims not present in the row.
2. Never use unverifiable claims such as "best in India" or "clinically proven".
3. "title" must be 70 characters or fewer.
4. "description" must be between 60 and 90 words.
5. "keywords" must be a list of exactly 5 short search keywords grounded in the row.
6. Return ONLY valid JSON with keys: "product_id", "title", "description", "keywords".
"""


def get_api_key() -> str | None:
    key = None
    try:
        if "GROQ_API_KEY" in st.secrets:
            key = st.secrets["GROQ_API_KEY"]
    except Exception:
        key = None
    if not key:
        key = os.getenv("GROQ_API_KEY")
    return key.strip() if isinstance(key, str) and key.strip() else None


def clean_str(val: Any) -> str:
    if val is None or pd.isna(val):
        return ""
    return str(val).strip()


def find_missing_attributes(row: pd.Series) -> List[str]:
    missing = []
    for col in KEY_ATTRIBUTES:
        if not clean_str(row.get(col, "")):
            missing.append(col)
    if clean_str(row.get("price", "")) == "":
        missing.append("price")
    return missing


def allowed_tokens_from_row(row: pd.Series) -> set[str]:
    text_parts = [clean_str(row.get(col, "")) for col in REQUIRED_COLUMNS]
    combined = " ".join(text_parts).lower()
    tokens = set(re.findall(r"[a-z0-9]+", combined))
    # Allow common functional/grammatical connectors in generated descriptions
    common_words = {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "in",
        "is",
        "it",
        "its",
        "made",
        "of",
        "on",
        "or",
        "our",
        "the",
        "this",
        "to",
        "with",
        "your",
        "designed",
        "crafted",
        "ideal",
        "suitable",
        "everyday",
        "use",
        "item",
        "product",
        "features",
        "feature",
        "size",
        "color",
        "colour",
        "material",
        "price",
        "inr",
        "rs",
    }
    return tokens | common_words


def audit_generated_output(
    row: pd.Series, generated: Dict[str, Any]
) -> Dict[str, Any]:
    title = clean_str(generated.get("title", ""))
    description = clean_str(generated.get("description", ""))
    keywords = generated.get("keywords", [])
    if not isinstance(keywords, list):
        keywords = []
    keywords = [clean_str(k) for k in keywords if clean_str(k)][:5]

    title_len = len(title)
    desc_words = len(re.findall(r"\b\w+\b", description))
    title_ok = 0 < title_len <= 70
    word_count_ok = 60 <= desc_words <= 90

    allowed = allowed_tokens_from_row(row)
    desc_tokens = re.findall(r"[a-z]+", description.lower())
    unverified_words = []
    for tok in desc_tokens:
        if len(tok) >= 4 and tok not in allowed:
            unverified_words.append(tok)
    unverified_words = sorted(set(unverified_words))

    combined_lower = f"{title} {description} {' '.join(keywords)}".lower()
    banned_hits = [b for b in BANNED_CLAIMS if b in combined_lower]

    return {
        "product_id": clean_str(row["product_id"]),
        "original_title_preview": f"{clean_str(row['brand'])} {clean_str(row['category'])}".strip(),
        "original_description": (
            f"Category: {clean_str(row['category']) or 'N/A'} | "
            f"Brand: {clean_str(row['brand']) or 'N/A'} | "
            f"Material: {clean_str(row['material']) or 'N/A'} | "
            f"Color: {clean_str(row['color']) or 'N/A'} | "
            f"Size: {clean_str(row['size']) or 'N/A'} | "
            f"Price: {clean_str(row['price']) or 'N/A'} | "
            f"Features: {clean_str(row['features']) or 'N/A'}"
        ),
        "generated_title": title,
        "title_chars": title_len,
        "title_valid_<=70": title_ok,
        "generated_description": description,
        "description_words": desc_words,
        "word_count_valid_60_90": word_count_ok,
        "keywords": ", ".join(keywords),
        "keywords_count": len(keywords),
        "unverified_terms": ", ".join(unverified_words)
        if unverified_words
        else "None",
        "banned_claims_found": ", ".join(banned_hits)
        if banned_hits
        else "None",
    }


def generate_for_row(
    client: Groq, row: pd.Series, tone: str
) -> Dict[str, Any] | None:
    payload = {col: clean_str(row.get(col, "")) for col in REQUIRED_COLUMNS}
    user_prompt = (
        "Generate title, description, and 5 search keywords strictly from this JSON row:\n"
        + json.dumps(payload, ensure_ascii=False)
    )
    try:
        resp = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT_TEMPLATE.format(tone=tone),
                },
                {"role": "user", "content": user_prompt},
            ],
        )
        raw_content = resp.choices[0].message.content or "{}"
        parsed = json.loads(raw_content)
        if not isinstance(parsed, dict):
            return None
        parsed["product_id"] = payload["product_id"]
        return parsed
    except Exception as exc:
        st.error(f"Groq API error for {payload['product_id']}: {exc}")
        return None


def load_dataset(uploaded_file, use_default: bool) -> pd.DataFrame | None:
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
        except Exception as exc:
            st.error(f"Could not parse uploaded CSV: {exc}")
            return None
    elif use_default:
        default_path = os.path.join("data", "products.csv")
        if not os.path.exists(default_path):
            st.error(
                f"Default file `{default_path}` not found. Run `python generate_data.py` or upload a CSV."
            )
            return None
        try:
            df = pd.read_csv(default_path)
        except Exception as exc:
            st.error(f"Could not read `{default_path}`: {exc}")
            return None
    else:
        st.info(
            "Upload a CSV file or check 'Use default data/products.csv' to begin."
        )
        return None

    if df.empty:
        st.error("The uploaded CSV is empty.")
        return None

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        st.error(f"Missing required CSV columns: {', '.join(missing_cols)}")
        return None

    df = df.copy()
    df["product_id"] = df["product_id"].apply(clean_str)
    df = df[df["product_id"] != ""]
    if df.empty:
        st.error("No valid `product_id` values found in the dataset.")
        return None

    df["missing_fields"] = df.apply(
        lambda r: ", ".join(find_missing_attributes(r)) or "None", axis=1
    )
    df["has_missing_attrs"] = df["missing_fields"] != "None"
    return df


st.title("Product Catalogue Description Writer (AI-44)")
st.caption(
    f"Powered by Streamlit, Pandas, and Groq (`{MODEL_NAME}`) — attribute-grounded catalogue copy."
)

api_key = get_api_key()
if not api_key:
    st.warning(
        "GROQ_API_KEY not found in `st.secrets` or environment variables. Add it before generating descriptions."
    )

st.subheader("1. Upload or Load Product CSV")
col_up, col_chk = st.columns([3, 1])
with col_up:
    uploaded_csv = st.file_uploader(
        "Upload products CSV", type=["csv"], key="csv_uploader"
    )
with col_chk:
    st.write("")
    st.write("")
    use_default_csv = st.checkbox(
        "Use default data/products.csv", value=(uploaded_csv is None)
    )

df = load_dataset(uploaded_csv, use_default_csv)
if df is None:
    st.stop()

# Pandas summary metrics (computed in Python/Pandas, never by LLM)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Products", len(df))
m2.metric("Flagged (Missing Attrs)", int(df["has_missing_attrs"].sum()))
numeric_prices = pd.to_numeric(df["price"], errors="coerce")
avg_price = numeric_prices.mean()
m3.metric("Avg Price (INR)", f"₹{avg_price:.0f}" if pd.notna(avg_price) else "N/A")
m4.metric("Unique Categories", df["category"].apply(clean_str).nunique())

st.subheader("2. Filter & Inspect Catalogue")
f1, f2, f3 = st.columns(3)
categories_list = sorted(
    [c for c in df["category"].apply(clean_str).unique() if c]
)
selected_cats = f1.multiselect(
    "Filter by Category", options=categories_list, default=categories_list
)
only_complete = f2.checkbox("Exclude rows with missing attributes", value=False)
max_rows = f3.slider(
    "Max products to process",
    min_value=1,
    max_value=min(50, len(df)),
    value=min(5, len(df)),
)

filtered_df = df.copy()
if selected_cats:
    filtered_df = filtered_df[
        filtered_df["category"].apply(clean_str).isin(selected_cats)
    ]
if only_complete:
    filtered_df = filtered_df[~filtered_df["has_missing_attrs"]]

st.dataframe(
    filtered_df[REQUIRED_COLUMNS + ["missing_fields"]].head(max_rows),
    use_container_width=True,
)

if filtered_df.empty:
    st.warning("No products match the current filter selection.")
    st.stop()

st.subheader("3. Generate Descriptions")
tone = st.radio("Select Brand Tone", options=["Premium", "Friendly"], horizontal=True)
batch_df = filtered_df.head(max_rows)

if st.button("Generate Catalogue Descriptions", type="primary"):
    if not api_key:
        st.error("Cannot call Groq API without a valid `GROQ_API_KEY`.")
        st.stop()

    client = Groq(api_key=api_key)
    results: List[Dict[str, Any]] = []
    progress = st.progress(0)

    for idx, (_, row) in enumerate(batch_df.iterrows()):
        generated = generate_for_row(client, row, tone)
        if generated is not None:
            results.append(audit_generated_output(row, generated))
        progress.progress((idx + 1) / len(batch_df))

    if not results:
        st.warning("No valid outputs were returned for the selected products.")
    else:
        st.session_state["catalogue_results"] = results

if "catalogue_results" in st.session_state and st.session_state["catalogue_results"]:
    res_df = pd.DataFrame(st.session_state["catalogue_results"])

    st.subheader("4. Before / After Comparison & Quality Audit")
    display_cols = [
        "product_id",
        "original_description",
        "generated_title",
        "title_chars",
        "title_valid_<=70",
        "generated_description",
        "description_words",
        "word_count_valid_60_90",
        "keywords",
        "unverified_terms",
        "banned_claims_found",
    ]
    st.dataframe(res_df[display_cols], use_container_width=True)

    for _, item in res_df.iterrows():
        with st.container(border=True):
            st.markdown(f"**{item['product_id']} — {item['generated_title']}**")
            st.write(item["generated_description"])
            st.caption(
                f"Title chars: {item['title_chars']} (<=70: {item['title_valid_<=70']}) | "
                f"Words: {item['description_words']} (60–90: {item['word_count_valid_60_90']}) | "
                f"Keywords: {item['keywords']} | "
                f"Unverified terms: {item['unverified_terms']} | "
                f"Banned claims: {item['banned_claims_found']}"
            )

    csv_buffer = io.StringIO()
    res_df.to_csv(csv_buffer, index=False)
    st.download_button(
        label="Download Bulk Results as CSV",
        data=csv_buffer.getvalue(),
        file_name="catalogue_descriptions_output.csv",
        mime="text/csv",
    )

st.divider()
st.caption(
    "Responsible AI Notice: Descriptions are generated strictly from provided product attributes and checked in Python "
    "for character/word limits and unverified claims. Always review generated copy before publishing and do not upload "
    "personal or confidential data."
)