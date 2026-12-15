# Prompts Used in AI-44 Product Catalogue Description Writer

See the full prompt documentation and v1 → v2 iteration notes in [`../4-ai-mini-project/prompts/prompts.md`](../4-ai-mini-project/prompts/prompts.md).

## System Prompt (`app.py`)
- Enforces strict grounding in the 8 supplied CSV attributes (`product_id`, `category`, `brand`, `material`, `color`, `size`, `price`, `features`).
- Supports `Premium` and `Friendly` tones without hype or unverifiable marketing claims.
- Constrains output to valid JSON with keys `"product_id"`, `"title"` (`<= 70` chars), `"description"` (`60–90` words), and `"keywords"` (`5` grounded keywords).
