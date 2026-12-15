# Productivity Sample 1: AI-Made Project & Dataset Summary

## Prompt Used
> Summarize the `AI-44 Product Catalogue Description Writer` project and its `products.csv` dataset for a non-technical store owner in under 180 words, including dataset coverage, workflow, and validation checks.

## AI-Generated Summary
The **AI-44 Product Catalogue Description Writer** is a Streamlit web application built with Python, Pandas, and the Groq API (`openai/gpt-oss-20b`) to help e-commerce store owners turn raw product spreadsheets into ready-to-publish catalogue copy.

Instead of writing hundreds of listings manually, the store owner uploads a CSV file (such as the included synthetic `products.csv` sample containing **72 products across 11 categories**, with an average price of **₹9,837** and **0 missing required fields**). Pandas validates the required columns (`product_id`, `category`, `brand`, `material`, `color`, `size`, `price`, `features`) and calculates catalogue metrics deterministically in Python.

For each selected product, the user chooses either a **Premium** or **Friendly** brand tone. The app sends only that product's attributes to the Groq API and requests strict JSON output containing a title (≤ 70 characters), a description (60–90 words), and 5 grounded search keywords. Finally, Python audits every generated item for length limits, banned marketing claims, and unverified vocabulary before offering a downloadable CSV export.

---

## What I Verified (Human-in-the-Loop Check)
- **Dataset counts & metrics:** Verified directly against `data/products.csv` in Python (`72` rows, `11` unique categories, average price `₹9,837.07`, `0` empty values in the 8 required columns) — confirmed no LLM-guessed numbers were kept.
- **Model & implementation accuracy:** Checked `app.py` to ensure the summary named the actual configured model (`openai/gpt-oss-20b`) rather than an outdated draft reference (`llama-3.3-70b-versatile`).
- **Rule limits:** Verified the summary accurately reflects `app.py` constants (`<= 70` title characters, `60–90` description words, `5` keywords, and the `BANNED_CLAIMS` list).
- **Privacy:** Confirmed the summary clearly states `products.csv` is synthetic and contains no real customer or PII data.
