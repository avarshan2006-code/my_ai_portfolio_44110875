# AI-44 — Product Catalogue Description Writer

**Live Demo:** https://myaiportfolio44110875-o3sj5dkdfg4y7nn8euplyu.streamlit.app/

## 1. Problem Statement
E-commerce store owners need consistent, attribute-accurate product titles, descriptions, and search keywords generated from raw CSV product catalogues without manual writing or fabricated specifications.

---

## 2. Solution & AI Workflow
This Streamlit application processes structured product CSVs row by row, validates inputs with Pandas/Python, generates tone-controlled JSON copy via the Groq API (`openai/gpt-oss-20b`), and audits every output in Python before export.

### Step-by-Step Workflow
1. **Upload or Load Dataset:** Load a CSV via `st.file_uploader` or use the included 72-row synthetic dataset [`data/products.csv`](./data/products.csv).
2. **Schema & Completeness Validation (Python/Pandas):** Verify all 8 required columns (`product_id`, `category`, `brand`, `material`, `color`, `size`, `price`, `features`), flag rows with missing attributes, and exclude incomplete rows by default (`only_complete=True`).
3. **Deterministic Summary Metrics:** Compute total products (`72`), flagged rows (`0`), average price in INR (`₹9,837`), and unique categories (`11`) in Python/Pandas — never via the LLM.
4. **Tone Selection & Row-Level Prompting:** Choose **Premium** or **Friendly** tone. Only the 8 attributes for a single product row are sent per Groq API call (`temperature=0.2`, `response_format={"type": "json_object"}`).
5. **Automated Output Audit ([`catalogue_validator.py`](./catalogue_validator.py)):** Check `title <= 70` characters, `description` between `60–90` words, `keywords == 5` items, banned marketing claims, and alphanumeric spec grounding (`[a-z0-9]+`).
6. **Before/After Review & CSV Export:** Inspect results side by side and download `catalogue_descriptions_output.csv`.

Prompt templates and iteration history are documented in [`prompts/prompts.md`](./prompts/prompts.md).

---

## 3. Working Demo (Sample Input & Output)

### Sample Input (`P001` from `data/products.csv`)
| Attribute | Value |
| --- | --- |
| `product_id` | `P001` |
| `category` | `Electronics` |
| `brand` | `Samsung` |
| `material` | `Aluminium and glass` |
| `color` | `Graphite` |
| `size` | `6.5-inch display` |
| `price` | `24999` |
| `features` | `AMOLED display; 128GB storage; 5G connectivity; 5000mAh battery` |

### Sample Generated Output (Premium Tone — Observed in `mini_project_documentation.pdf`)
- **Title (64 chars, `<=70: True`):** `Samsung Graphite 6.5-inch AMOLED Smartphone – 128GB, 5G, 5000mAh`
- **Description (83 words, `60–90: True`):**  
  > Experience Samsung's Graphite edition with a 6.5-inch AMOLED display, crafted from aluminium and glass. The device offers 128 GB of internal storage, 5G connectivity, and a 5000 mAh battery, delivering reliable performance for everyday use. Its sleek graphite finish and premium build quality make it a sophisticated choice for tech-savvy consumers. The device's aluminium and glass construction ensures durability while maintaining a lightweight profile. With 128 GB of storage, ample space is available for apps, media, and documents.
- **Keywords (5):** `Samsung`, `Graphite`, `AMOLED`, `5G`, `128GB`
- **Banned Claims Found:** `None`

---

## 4. Testing, Failure Observations & Improvement Evidence
Full test cases and re-test outputs are recorded in [`test-log.md`](./test-log.md) and [`test_app_logic.py`](./test_app_logic.py).

- **Multi-Input Testing:** Tested across 8 live product rows (`P001`–`P005`, `P009`, `P013`, `P015`) plus 4 automated schema/negative edge cases (`12` total cases).
- **Observed Failures (v1):**
  1. `P009` (Dell Laptop) produced a **72-character title** (`title_valid_<=70: False`) when packing four long specs into the headline.
  2. The v1 Python audit regex (`[a-z]+`) ignored digits, so fabricated numeric specs (`256GB` / `10000mAh`) went undetected, and `keywords[:5]` hid extra keywords before counting.
- **Improvement & Re-Test (v2):**
  - Updated [`catalogue_validator.py`](./catalogue_validator.py) to check `[a-z0-9]+` tokens across title + description and validate `keywords_valid_==5` before slicing; tightened prompt word guidance (`target 70-80 words`) and defaulted `only_complete=True` in [`app.py`](./app.py).
  - Re-ran `python -m unittest -v test_app_logic.py` — **5/5 automated unit tests passed**, confirming `256gb`, `10000mah`, banned claims, and keyword count violations are caught immediately.

---

## 5. Responsible AI Controls
- **Anti-Hallucination & Grounding:** System prompt forbids inventing attributes or claims; Python checks alphanumeric tokens (`[a-z0-9]+`) and flags `BANNED_CLAIMS` (`"best in india"`, `"clinically proven"`, `"100% guaranteed"`, `"miracle"`, `"#1"`, `"number one"`).
- **No LLM Math:** Total count, missing counts, unique categories, and average INR price are computed strictly in Pandas/Python.
- **Data Minimization & Privacy:** Only synthetic product attributes in `data/products.csv` are used (no PII); only one row's 8 required fields are sent per API call; API keys live in `.env` / `st.secrets` (never committed).
- **Human-in-the-Loop:** Missing-attribute rows are excluded by default rather than guessed, and a Responsible AI notice reminds store owners to review copy before publishing.

---

## 6. Files & Setup

### Repository Contents
- [`app.py`](./app.py) — Streamlit web application
- [`catalogue_validator.py`](./catalogue_validator.py) — Validation, prompt template, and Responsible AI audit helpers
- [`data/products.csv`](./data/products.csv) — 72 synthetic products across 11 categories
- [`prompts/prompts.md`](./prompts/prompts.md) — Prompt templates & v1 → v2 iteration notes
- [`test-log.md`](./test-log.md) — Documented test runs, failures, and re-test evidence
- [`test_app_logic.py`](./test_app_logic.py) — Automated Python unit tests
- [`mini_project_documentation.pdf`](./mini_project_documentation.pdf) — Visual screenshots and full project report
- [`requirements.txt`](./requirements.txt) — Python dependencies

### Run Locally
```powershell
python -m pip install -r requirements.txt
# Set GROQ_API_KEY in environment or .streamlit/secrets.toml
python -m streamlit run app.py
```

### Run Automated Tests
```powershell
python -m unittest -v test_app_logic.py
```
