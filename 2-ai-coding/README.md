# 2. AI Coding — Bug Found, Fix & Explanation

## Context: AI-Written Code
While building the **AI-44 Product Catalogue Description Writer** (`4-ai-mini-project/app.py`), I used AI assistance to generate the Python output-auditing module (`audit_generated_output` and `allowed_tokens_from_row`). Its job is to verify that LLM-generated product titles, descriptions, and keywords obey length limits and do not hallucinate unsupported specifications.

- Original AI-generated code: [`audit_buggy.py`](./audit_buggy.py)
- Fixed code: [`audit_fixed.py`](./audit_fixed.py)
- Automated verification tests: [`test_audit.py`](./test_audit.py)

---

## The Bug I Found
There were **two silent validation bugs** inside `audit_generated_output()` in [`audit_buggy.py`](./audit_buggy.py):

1. **Numeric & alphanumeric specs were skipped (`[a-z]+` vs `[a-z0-9]+`):**
   - `allowed_tokens_from_row()` extracted alphanumeric tokens using `re.findall(r"[a-z0-9]+", combined)`.
   - However, `audit_generated_output()` extracted description tokens using `re.findall(r"[a-z]+", description.lower())` (letters only, **no digits**) and only checked the description, ignoring the title.
   - **Impact:** If the AI hallucinated a wrong numeric specification—such as `"256GB storage"` or `"10000mAh battery"` for product `P001` (whose CSV row specifies `128GB storage` and `5000mAh battery`)—the validator reported `unverified_terms: "None"`.

2. **Silent keyword-count truncation (`[:5]`):**
   - `keywords = [clean_str(k) for k in keywords if clean_str(k)][:5]` truncated the list to 5 items *before* computing `keywords_count = len(keywords)`.
   - **Impact:** When the AI violated the `"exactly 5 keywords"` rule by returning 6 or 7 keywords, the audit hid the violation and always reported `keywords_count: 5`.

---

## How I Found It
I tested `audit_generated_output()` against a negative test case for product `P001` (`Samsung` smartphone in `data/products.csv`) where I intentionally injected fabricated specifications (`256GB` in the title/description and `10000mAh` in the description) plus a 6th keyword (`"ExtraKeyword"`).
- **Observed buggy output:** `unverified_terms` missed both `256gb` and `10000mah`, and `keywords_count` reported `5` instead of `6`.
- Inspecting the regex in `audit_generated_output()` immediately revealed `[a-z]+` was stripping out all digits, and `[:5]` was hiding extra keywords before counting.

---

## The Fix (`audit_fixed.py`)
1. Changed the copy tokenizer to `re.findall(r"[a-z0-9]+", f"{title} {description}".lower())` and flagged any token not in `allowed` whenever it **contains a digit** (`any(ch.isdigit() for ch in tok)`) or has **length ≥ 4**.
2. Counted `cleaned_keywords` *before* slicing (`keywords_count = len(cleaned_keywords)`) and added an explicit boolean check `keywords_valid_==5`.

---

## Verification (`unittest`)
Run from inside `2-ai-coding/`:
```powershell
python -m unittest -v test_audit.py
```
- `test_buggy_version_misses_hallucinated_numbers_and_extra_keyword` — confirms the bug in `audit_buggy.py`.
- `test_fixed_version_catches_hallucinated_specs_and_keyword_count` — confirms `audit_fixed.py` flags `256gb`, `10000mah`, and `keywords_count == 6` (`keywords_valid_==5: False`).
- `test_fixed_version_passes_faithful_output` — confirms a faithful output passes all checks cleanly.
