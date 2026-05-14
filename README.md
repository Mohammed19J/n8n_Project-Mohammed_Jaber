# Financial Document Intelligence System

## 1. Project Overview

This project is a financial document intelligence automation system built with **n8n**, **Google Gemini API**, **FastAPI**, **Google Drive**, **Google Sheets**, and **Gmail**.

The workflow detects financial documents uploaded to a Google Drive folder, extracts their text based on file type, sends the extracted content to Gemini API for structured analysis, enriches the Gemini output using a Python FastAPI metadata service, stores the final result in Google Sheets, creates JSON and Markdown output reports, and sends Gmail notifications.

The selected scenario for this project is:

**Financial reports — earnings summaries, budget proposals, expense reports, invoices, and accounting documents.**

---

## 2. Main Features

- Google Drive trigger for incoming financial documents
- File type routing for PDF, DOCX, and TXT files
- PDF extraction using a custom FastAPI endpoint with PyMuPDF and pdfplumber fallback
- DOCX extraction using python-docx
- TXT extraction using n8n text extraction
- Gemini API analysis using an HTTP Request node
- Structured JSON response parsing
- Metadata enrichment using FastAPI
- Google Sheets result storage
- JSON and Markdown output report generation
- Gmail summary notification
- Bonus: Live financial dashboard
- Bonus: Sensitivity/high-risk alerting

---

## 3. Technologies Used

- n8n self-hosted
- Google Gemini API
- FastAPI
- Python
- PyMuPDF
- pdfplumber
- python-docx
- Google Drive
- Google Sheets
- Gmail
- HTML / JavaScript
- Chart.js

---

## 4. System Workflow

The main workflow is:

```txt
Google Drive Trigger
→ Download File
→ Switch by File Type
→ PDF/DOCX/TXT Text Extraction
→ Merge
→ Build Gemini Prompt
→ Gemini API HTTP Request
→ Parse Gemini Response
→ Metadata API /enrich
→ Combine Gemini + Metadata
→ Google Sheets Append
→ JSON Output File
→ Markdown Output File
→ Gmail Summary Notification
→ Sensitivity Alerting
```

---

## 5. Folder Structure

```txt
n8n-Project/
├── n8n Workflow JSON/
├── Python Microservice/
├── Sample Documents/
├── Google Sheets Evidence/
├── Email Sample/
├── Architecture Diagram/
├── Prompt Log/
├── Bonus/
└── README.md
```

---

## 6. Python Microservice Setup

The Python microservice is located in:

```txt
Python Microservice/
```

It includes:

```txt
main.py
requirements.txt
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the API

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Test the API

Open this in the browser:

```txt
http://localhost:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

---

## 7. FastAPI Endpoints

The microservice includes the following endpoints:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Checks if the API is running |
| `GET /categories` | Returns supported financial document categories |
| `POST /extract-pdf` | Extracts text from PDF files |
| `POST /extract-docx` | Extracts text from DOCX files |
| `POST /sensitivity` | Classifies document sensitivity |
| `POST /enrich` | Adds metadata such as department, sensitivity, routing tag, UUID, confidence adjustment, and timestamp |

---

## 8. Gemini API Setup

1. Go to Google AI Studio.
2. Create a Gemini API key.
3. In n8n, go to:

```txt
Credentials → New → Generic Credential Type → Header Auth
```

4. Set the header name to:

```txt
x-goog-api-key
```

5. Set the value to your Gemini API key.

The Gemini HTTP Request node uses this endpoint:

```txt
https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent
```

The request body sends the prompt created in the n8n Code node.

---

## 9. n8n Setup

1. Open n8n.
2. Import the workflow from:

```txt
n8n Workflow JSON/
```

3. Configure these credentials:

```txt
Google Drive OAuth2
Google Sheets OAuth2
Gmail OAuth2
Gemini Header Auth
```

4. Make sure the FastAPI server is running on port `8000`.

5. If n8n is running in Docker, the API URL should be:

```txt
http://host.docker.internal:8000
```

6. If n8n is running locally without Docker, use:

```txt
http://localhost:8000
```

---

## 10. Google Drive Setup

Create a Google Drive folder for incoming documents.

Upload test documents to this folder.

The workflow starts automatically when a new file is created in the folder.

The workflow also creates output JSON and Markdown files in a Google Drive output folder.

---

## 11. Google Sheets Setup

Create a Google Sheet with these headers:

```txt
document_id
filename
file_type
processed_at
classification
financial_department
sentiment
confidence_score
adjusted_confidence_score
summary
routing_tag
sensitivity
risk_level
action_items
entities
financial_details
```

The workflow appends one row for every processed document.

---

## 12. Gmail Notification

The Gmail node sends an email after a document is processed.

The email includes the document summary and important routing information such as classification, sensitivity, department, and routing tag.

A screenshot of a received email is included in:

```txt
Email Sample/
```

---

## 13. Output Files

The workflow creates two output files for each processed document:

```txt
JSON analysis report
Markdown summary report
```

These are uploaded to the Google Drive output folder.

Sample outputs are included in the repository.

---

## 14. Bonus Feature 1 — Live Dashboard

A live financial dashboard was added as a bonus feature.

It reads the Google Sheets results as CSV and displays:

- total processed documents
- high-risk document count
- confidential document count
- average confidence score
- documents by classification
- documents by department
- risk level distribution
- sensitivity distribution
- recent processed documents table

The dashboard file is located in:

```txt
Bonus/financial_dashboard.html
```

---

## 15. Bonus Feature 2 — Sensitivity Alerting

A sensitivity alerting branch was added to the n8n workflow.

If a document is classified as:

```txt
sensitivity = confidential
```

or:

```txt
risk_level = high
```

the workflow sends an additional high-priority Gmail alert.

Evidence is included in:

```txt
Bonus/
Email Sample/
```

---

## 16. Sample Documents

The project includes test files in:

```txt
Sample Documents/
```

Examples:

```txt
financial_invoice_test.txt
financial_expense_report_test.docx
financial_budget_proposal_test.pdf
confidential_financial_risk_report_test.pdf
```

---

## 17. Prompt Engineering

The final Gemini prompt and prompt iterations are included in:

```txt
Prompt Log/prompt_iterations.md
```

The prompt was improved to:

- return valid JSON only
- include filename and file type
- extract financial fields
- classify financial document type
- detect risk level
- generate action items
- improve Google Sheets and dashboard output
- reduce parsing errors in n8n

---

## 18. Security Notes

API keys and OAuth credentials are not included in this repository.

The following files/folders should not be uploaded:

```txt
.env
.venv/
__pycache__/
API keys
Google credential secrets
```

---

## 19. How to Test the Project

1. Start the FastAPI service:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

2. Start n8n.

3. Upload a financial document to the Google Drive input folder.

4. Confirm that:

- the workflow executes successfully
- Gemini returns structured JSON
- the metadata API enriches the result
- a row is added to Google Sheets
- JSON and Markdown reports are created
- Gmail summary email is received
- sensitivity alert email is sent for confidential/high-risk documents
- the dashboard updates from Google Sheets

---

## 20. Submission Contents

This repository includes:

- exported n8n workflow JSON
- Python FastAPI microservice
- sample input documents
- processed output examples
- Google Sheets evidence
- Gmail evidence
- architecture diagram
- prompt log
- live dashboard bonus
- sensitivity alerting bonus

---

## 21. Notes

This project does not include any API keys or private credentials. All credentials must be configured manually inside n8n before running the workflow.
