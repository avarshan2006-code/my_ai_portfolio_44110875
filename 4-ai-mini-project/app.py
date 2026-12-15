import io
import json
import os
from typing import Any, Dict, List

from groq import Groq
import pandas as pd
import streamlit as st

from catalogue_validator import (
    MODEL_NAME,
    REQUIRED_COLUMNS,
    SYSTEM_PROMPT_TEMPLATE,
    audit_generated_output,
    clean_str,
    find_missing_attributes,
)

st.set_page_config(
    page_title="AI-44 Product Catalogue Description Writer", layout="wide"
)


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
            st.error(f"Default file `{default_path}` not found. Upload a CSV to continue.")
            return None
        try:
            df = pd.read_csv(default_path)
        except Exception as exc:
            st.error(f"Could not read `{default_path}`: {exc}")
            return None
    else:
        st.info("Upload a CSV file or check 'Use default data/products.csv' to begin.")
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
        lambda r: ", ".join(find_missing_attributes(r.to_dict())) or "None", axis=1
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

# Pandas summary metrics (computed deterministically in Python/Pandas)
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
only_complete = f2.checkbox("Exclude rows with missing attributes", value=True)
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
            results.append(audit_generated_output(row.to_dict(), generated))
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
        "keywords_valid_==5",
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
                f"Keywords ({item['keywords_count']}): {item['keywords']} | "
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
