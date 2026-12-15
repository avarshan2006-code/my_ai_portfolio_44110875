# Productivity Sample 3: AI-Generated Slide Outline

## Prompt Used
> Create an 8-slide presentation outline (3–4 bullet points per slide) for demonstrating the `AI-44 Product Catalogue Description Writer` mini-project, covering the problem, architecture, live demo, testing, prompt improvement, and Responsible AI.

## AI-Generated Slide Outline

### Slide 1 — Title & Overview
- **Title:** AI-44: Product Catalogue Description Writer
- **Subtitle:** Automated, Attribute-Grounded E-Commerce Copy using Python, Streamlit, Pandas & Groq API
- Presenter: `avarshan2006-code` | Generative AI Module (T.I.M.E.)

### Slide 2 — Problem Statement
- Writing consistent titles, descriptions, and SEO keywords for hundreds of SKUs is slow and repetitive.
- Manual copy often varies in tone or omits key product attributes (material, size, features).
- **One-line goal:** Convert structured CSV product rows into validated, tone-consistent catalogue copy without inventing unsupported claims.

### Slide 3 — Solution & Architecture
- **Frontend:** Streamlit (`st.file_uploader`, category/completeness filters, tone selector, CSV download).
- **Data Layer:** Pandas validates the 8 required columns and computes summary metrics deterministically.
- **AI Layer:** Groq API (`openai/gpt-oss-20b`) with `response_format={"type": "json_object"}` and temperature `0.2`.

### Slide 4 — Prompt Design & Tone Control
- Strict system prompt enforcing JSON keys: `product_id`, `title`, `description`, `keywords`.
- Dual tone support: **Premium** (refined retail phrasing) vs. **Friendly** (warm, approachable phrasing).
- Hard constraints: title ≤ 70 chars, description 60–90 words, 5 grounded keywords, zero banned marketing claims.

### Slide 5 — Live Demo Walkthrough (`products.csv`)
- Input: 72 synthetic products across 11 categories (e.g., `P001` Samsung 6.5-inch AMOLED smartphone).
- Filter by category or completeness, pick brand tone, and generate batch results.
- Inspect side-by-side Before/After table and download `catalogue_descriptions_output.csv`.

### Slide 6 — Testing & Failure Observations
- Tested with 12 diverse inputs: valid products across Electronics/Clothing/Footwear, missing-attribute rows, empty CSVs, missing columns, banned claims, and hallucinated numeric specs.
- Observed failure modes: occasional description word counts drifting outside 60–90 words and unverified numeric specs missed by letters-only regex.

### Slide 7 — Improvement & Re-Test Evidence
- **Change made:** Added explicit word-count/strict-attribute rules in prompt v2 and upgraded Python audit regex from `[a-z]+` to `[a-z0-9]+` with exact 5-keyword count verification.
- **Re-test result:** Hallucinated numeric specs (e.g., `256gb`, `10000mah`) and extra keywords are now caught automatically in Python.

### Slide 8 — Responsible AI & Next Steps
- **Guardrails:** Synthetic dataset only (no PII), row-by-row isolation, Python-side metric math, banned-claim filter, and mandatory human review notice.
- **Future scope:** Multilingual descriptions, image-assisted attributes, and direct Shopify/WooCommerce export.

---

## What I Verified (Human-in-the-Loop Check)
- **Technical accuracy:** Verified that all slide claims match the actual `app.py` implementation (`openai/gpt-oss-20b`, `temperature=0.2`, `response_format={"type": "json_object"}`, 8 required columns).
- **Test & dataset figures:** Confirmed slide numbers (`72` products, `11` categories, `12` test cases) match the verified `products.csv` data and `4-ai-mini-project/test-log.md`.
- **Slide pacing:** Kept each slide to 3–4 concise bullets so the live demo stays the centerpiece (per the guide: *"A presentation alone is not a mini-project"*).
