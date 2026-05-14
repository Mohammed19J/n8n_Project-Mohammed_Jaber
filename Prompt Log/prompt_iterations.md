# Prompt Evolution Log — Gemini Financial Document Analysis

This log tracks the iterative development of the Gemini prompt used for financial document processing. Each version addresses specific shortcomings to ensure high-fidelity JSON output for downstream automation in n8n.

---

## Evolution at a Glance

| Version | Focus | Primary Output | Parsing Success |
| :--- | :--- | :--- | :--- |
| **v1: Basic** | General Intent | Unstructured / Markdown | Low |
| **v2: Structured** | JSON Schema | Valid JSON | Medium |
| **v3: Final** | Financial Domain | High-Fidelity Financial JSON | **High** |

---

## Iteration Workflow

```mermaid
graph TD
    A[v1: Basic Prompt] -->|Issues: Inconsistent JSON| B(v2: Structured JSON)
    B -->|Issues: Missing Metadata| C{v3: Final Financial Prompt}
    C -->|Result| D[Production Ready]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:4px
```

---

## Prompt Version 1 — Basic Prompt

### The Prompt
```text
You are a document intelligence assistant. Analyze the following document text and return JSON with summary, classification, sentiment, entities, action items, and confidence score.

Document text:
{{$json.extracted_text}}
```

> [!CAUTION]
> **Problem Found:** This prompt was too general. Gemini frequently returned extra conversational filler, wrapped results in markdown backticks that broke parsers, or omitted financial-specific fields entirely.

---

## Prompt Version 2 — Structured JSON Prompt

### The Prompt
```text
You are a financial document intelligence assistant.
Analyze the provided document and return ONLY valid JSON.

Return this structure:
{
  "summary": "2-3 sentence summary",
  "classification": "one of: [financial_report, budget_proposal, expense_report, invoice, other]",
  "sentiment": "one of: [positive, neutral, negative]",
  "entities": {
    "people": [],
    "organizations": [],
    "dates": [],
    "amounts": []
  },
  "action_items": [],
  "confidence_score": 0.0
}

Document text:
{{$json.extracted_text}}
```

> [!TIP]
> **Improvement:** This version forced Gemini to return valid JSON and significantly reduced parsing errors within the n8n nodes.

> [!WARNING]
> **Remaining Issue:** The output lacked source metadata (filename/type). Downstream nodes had to manually map these values, complicating the workflow logic.

---

## Prompt Version 3 — Final Financial Prompt

### The Prompt
```text
You are a financial document intelligence assistant specialized in analyzing financial and accounting documents.

You will receive:
1. The file name
2. The file type
3. The extracted document text

Analyze the document and return ONLY valid JSON.
Do not use markdown. Do not explain anything. Do not wrap the JSON in code blocks.

Return this exact JSON structure:
{
  "filename": "the exact filename provided in the input",
  "file_type": "the exact file type provided in the input",
  "summary": "2-3 sentence summary of the financial document",
  "classification": "one of: [financial_report, budget_proposal, expense_report, invoice, accounting_statement, earnings_summary, tax_document, other]",
  "sentiment": "one of: [positive, neutral, negative]",
  "entities": {
    "people": [],
    "organizations": [],
    "dates": [],
    "amounts": []
  },
  "financial_details": {
    "revenue": [],
    "expenses": [],
    "profit": [],
    "loss": [],
    "budget": [],
    "taxes": [],
    "payment_due": []
  },
  "risk_level": "one of: [low, medium, high]",
  "action_items": [],
  "confidence_score": 0.0
}

Rules:
- Copy filename and file_type exactly from the input metadata.
- Focus on financial values, expenses, budgets, revenues, profits, losses, due dates, and payment obligations.
- If the document is an invoice, classify it as "invoice".
- If the document summarizes income, revenue, profit, or loss, classify it as "financial_report".
- Extract every monetary amount into entities.amounts.
- risk_level should be high if the document mentions loss, overdue payment, debt, or tax issues.
- confidence_score must be a number between 0.0 and 1.0.

Input metadata:
Filename: {{$json.filename}}
File type: {{$json.file_type}}

Document text:
{{$json.extracted_text}}
```

> [!IMPORTANT]
> **Why this is the final version:**
> *   **Metadata Preservation:** Includes filename and file type in the payload.
> *   **Domain Specificity:** Adds `financial_details` and `risk_level` for deeper insights.
> *   **System Reliability:** Consistently returns raw JSON without markdown decoration, making it 100% compatible with automated parsers.
