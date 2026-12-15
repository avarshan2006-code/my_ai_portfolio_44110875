# Personal Generative AI Portfolio (`my_ai_portfolio_44110875`)

- **Student Name:** *[Add Your Full Name]*
- **GitHub Username:** `avarshan2006-code`
- **Course / Module:** Generative AI Module — T.I.M.E. *(Add Batch)*
- **Portfolio Repository:** https://github.com/avarshan2006-code/my_ai_portfolio_44110875
- **Live Mini-Project App:** https://myaiportfolio44110875-o3sj5dkdfg4y7nn8euplyu.streamlit.app/

---

## Skills Learned
- **Prompt Engineering & Iteration:** Designing structured role-based prompts, tone controls, strict JSON schemas, and prompt-injection/policy guardrails.
- **Model Evaluation & Token Awareness:** Comparing ChatGPT, Gemini, Microsoft Copilot, and Claude on accuracy, clarity, policy adherence, hallucination rates, and token usage.
- **AI-Assisted Coding & Debugging:** Writing Python validation/Streamlit code with AI, spotting subtle regex/logic bugs through negative tests, and fixing them cleanly.
- **Applied AI App Development:** Building a working Python + Streamlit + Pandas + Groq (`openai/gpt-oss-20b`) application with CSV upload, filtering, batch generation, and export.
- **Responsible AI Practices:** Separating deterministic Python math from LLM text generation, checking alphanumeric groundedness, filtering banned marketing claims, and protecting PII/API keys.

---

## Repository Structure & Folder Links

| Deliverable | Path | Contents |
| --- | --- | --- |
| **1. Prompt Templates** | [`1-prompt-templates/`](./1-prompt-templates/README.md) | 5 best before-and-after prompts with measured results, plus 6 supporting PDFs (tool comparison, hallucination log, token calculator, task decomposition, JSON formatting). |
| **2. AI Coding** | [`2-ai-coding/`](./2-ai-coding/README.md) | AI-generated product audit script (`audit_buggy.py`), two bugs discovered (`[a-z]+` skipping numeric specs & silent `[:5]` keyword truncation), fixed code (`audit_fixed.py`), and passing unit tests. |
| **3. Productivity Samples** | [`3-productivity/`](./3-productivity/README.md) | AI-made project summary, formal submission email, and 8-slide demo outline — each with a human verification note. |
| **4. Individual AI Mini-Project** | [`4-ai-mini-project/`](./4-ai-mini-project/README.md) | **AI-44 Product Catalogue Description Writer** — problem statement, workflow, prompts, Streamlit app, 72-row `products.csv`, 12-case test log, improvement evidence, unit tests, and Responsible AI checks. |
| **5. Personal Reflection** | [`5-reflection.md`](./5-reflection.md) | What AI did well, where it failed, key lessons learned, and what I will do differently next time. |
| **Live Deployment Folder** | [`mini_project/`](./mini_project/README.md) | Original deployment folder kept intact for Streamlit Community Cloud compatibility (`https://myaiportfolio44110875-o3sj5dkdfg4y7nn8euplyu.streamlit.app/`). |

---

## Quick Verification (Local Tests)

```powershell
# Verify 2-ai-coding bugfix tests
python -m unittest discover -s 2-ai-coding -v

# Verify 4-ai-mini-project dataset, validation & audit tests
python -m unittest discover -s 4-ai-mini-project -v
```
