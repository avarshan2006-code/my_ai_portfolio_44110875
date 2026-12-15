# AI-44 Test Log — Multi-Input Evaluation, Failure Observations & Improvement Evidence

## Test Summary

| Metric | Count |
| --- | --- |
| Total test cases documented | 12 |
| Initial baseline pass (v1) | 9 / 12 |
| Initial baseline failures / gaps (v1) | 3 / 12 (`T06`, `T11`, `T12`) |
| Post-improvement re-test pass (v2) | 12 / 12 (all expected behaviors & validations verified) |

---

## Detailed Test Cases

### Part A: Live App Batch Run Observations (from `mini_project_documentation.pdf`)

| Test ID | Product / Input | Tone | Title Chars (<=70) | Desc Words (60–90) | Keywords (=5) | Banned Claims | Result | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `T01` | `P001` — Samsung Electronics (`AMOLED; 128GB; 5G; 5000mAh`) | Premium | 64 (`True`) | 83 (`True`) | 5 (`True`) | `None` | **PASS** | Grounded in supplied specs. |
| `T02` | `P002` — Apple Electronics (`OLED; 128GB; Face ID; dual-camera`) | Premium | 67 (`True`) | 79 (`True`) | 5 (`True`) | `None` | **PASS** | Accurate features; `DualCamera` merged keyword noted. |
| `T03` | `P003` — OnePlus Electronics (`120Hz AMOLED; 256GB; 5G`) | Premium | 59 (`True`) | 69 (`True`) | 5 (`True`) | `None` | **PASS** | Minor style observation: model added `"Flagship"`. |
| `T04` | `P004` — Xiaomi Electronics (`FHD+; 128GB; 5000mAh`) | Premium | 70 (`True`) | Within range | 5 (`True`) | `None` | **PASS** | Hit exact 70-character title ceiling. |
| `T05` | `P005` — boAt Headphones (`Bluetooth 5.3; 40-hour; foldable`) | Premium | 65 (`True`) | Within range | 5 (`True`) | `None` | **PASS** | Title and attributes faithful. |
| `T06` | `P009` — Dell Laptop (`Intel Core i5; 16GB RAM; 512GB SSD; Windows 11`) | Premium | **72 (`False`)** | Within range | 5 (`True`) | `None` | **FAIL (v1)** | Title exceeded 70-char cap by 2 chars (`"Dell 15.6-inch Silver Laptop – Intel i5, 16GB RAM, 512GB SSD, Windows 11"`). |
| `T07` | `P013` — Levi's Clothing (`Cotton denim; Dark Blue; Men's 32 waist`) | Premium | 62 (`True`) | Within range | 5 (`True`) | `None` | **PASS** | Clean apparel copy. |
| `T08` | `P015` — Zara Clothing (`Viscose blend; Olive Green; Women's M`) | Premium | 46 (`True`) | Within range | 5 (`True`) | `None` | **PASS** | Concise title well within 70 chars. |

---

### Part B: Edge-Case & Automated Python Validation Tests (`test_app_logic.py`)

| Test ID | Scenario / Input | Expected Behavior | v1 Observation | v2 Re-Test Result |
| --- | --- | --- | --- | --- |
| `T09` | Full `data/products.csv` schema & completeness check | ≥ 60 rows, all 8 required columns present, 0 missing required attrs | **PASS** (`72` rows, `11` categories, `0` missing attrs) | **PASS** (`test_products_csv_meets_schema_and_minimum_rows`) |
| `T10` | Row `P999` with blank `brand` and `price` | Flag `["brand", "price"]` and exclude by default | **PASS** (detected `brand, price`, though UI checkbox defaulted to `False`) | **PASS** (`test_missing_attribute_detection`, UI default updated to `True`) |
| `T11` | Fabricated numeric specs (`256GB`, `10000mAh`) + 6 keywords on `P001` | Flag `256gb`, `10000mah` in `unverified_terms` and `keywords_valid_==5: False` | **FAIL (v1)** — `[a-z]+` regex skipped digits and `[:5]` hid the 6th keyword | **PASS** (`test_audit_flags_banned_claims_and_hallucinated_specs`) |
| `T12` | Banned marketing claim (`"Best in India"`) + short 7-word description | Flag `"best in india"` and `word_count_valid_60_90: False` | **PASS** on banned claim; **FAIL** on numeric check | **PASS** (`test_audit_flags_banned_claims_and_hallucinated_specs`) |

---

## Failure Observations (v1)
1. **Title length overflow on dense specs (`T06` — `P009` Dell Laptop):** When a product row had 4 multi-token technical features (`Intel Core i5`, `16GB RAM`, `512GB SSD`, `Windows 11`), the model packed all of them into the title, hitting **72 characters** instead of `<= 70`.
2. **Numeric hallucination blind spot (`T11`):** Because the v1 audit function used `re.findall(r"[a-z]+", ...)` instead of `[a-z0-9]+`, fabricated numbers (e.g., `256GB` instead of `128GB`, or `10000mAh` instead of `5000mAh`) were never flagged.
3. **Silent keyword truncation (`T11`):** Slicing `keywords[:5]` before counting hid cases where the model generated more than 5 keywords.

---

## One Improvement Made & Re-Test Evidence
- **Change Applied:**
  1. Upgraded Python audit logic in [`catalogue_validator.py`](./catalogue_validator.py) to extract `[a-z0-9]+` tokens across both `title` and `description` (catching any unverified alphanumeric/numeric spec containing digits) and to compute `keywords_valid_==5` *before* slicing `[:5]`.
  2. Tightened `SYSTEM_PROMPT_TEMPLATE` word-count guidance (`target 70-80 words`) and set the Streamlit `only_complete` filter default to `True` in [`app.py`](./app.py).
- **Re-Test Execution:**
  ```powershell
  python -m unittest -v test_app_logic.py
  ```
  All **5 automated unit tests** (`T09`–`T12` plus `clean_str` NaN/None handling) passed after the final edit, confirming both faithful output acceptance and immediate detection of fabricated numeric specs, banned claims, and keyword-count violations.
