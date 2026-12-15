# AI-44 Prompts & Iteration History

## 1. Current Production System Prompt (`catalogue_validator.py`)

Used with Groq Chat Completions (`model="openai/gpt-oss-20b"`, `temperature=0.2`, `response_format={"type": "json_object"}`):

```text
You are a strict e-commerce copywriter.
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
```

## 2. User Prompt Template (Per Product Row)

Only the 8 required columns for a single product are sent per API call (never the full CSV):

```text
Generate title, description, and 5 search keywords strictly from this JSON row:
{"product_id": "P001", "category": "Electronics", "brand": "Samsung", "material": "Aluminium and glass", "color": "Graphite", "size": "6.5-inch display", "price": "24999", "features": "AMOLED display; 128GB storage; 5G connectivity; 5000mAh battery"}
```

## 3. Tone Guidance Variants
- **Premium Tone:** Refined, polished, elevated phrasing without hype or unverifiable claims.
- **Friendly Tone:** Warm, approachable, clear, helpful phrasing without hype or unverifiable claims.

## 4. Prompt Iteration Change (v1 → v2)
- **v1 Weakness:** Originally allowed loose target length (`"between 60 and 90 words"`) and did not give a tighter target band inside the range or enforce strict numeric/keyword post-auditing. In batch runs (`mini_project_documentation.pdf`, Screenshot 4), `P009` (Dell laptop) exceeded the title limit at **72 characters** (`title_valid_<=70: False`), and `P003` inserted `"Flagship"` outside the provided attributes.
- **v2 Improvement:** Added explicit target guidance (`target 70-80 words`) in `SYSTEM_PROMPT_TEMPLATE`, paired with upgraded Python auditing in `catalogue_validator.py` (alphanumeric `[a-z0-9]+` spec verification, exact `keywords_valid_==5` check, and `only_complete=True` default filtering).
