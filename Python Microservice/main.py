from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from typing import Dict, List, Any
import uuid
import datetime
import fitz
from docx import Document
import io
import pdfplumber
app = FastAPI(title="Student Metadata API")


class GeminiResult(BaseModel):
    filename: str | None = None
    file_type: str | None = None
    classification: str
    sentiment: str
    confidence_score: float
    summary: str | None = None
    entities: Dict[str, Any] = {}
    action_items: List[str] = []

@app.post("/extract-docx")
async def extract_docx_only(file: UploadFile = File(...)):
    file_bytes = await file.read()

    try:
        doc = Document(io.BytesIO(file_bytes))
        text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

        return {
            "success": True,
            "filename": file.filename,
            "file_type": "docx",
            "extracted_text": text.strip()
        }

    except Exception as e:
        return {
            "success": False,
            "filename": file.filename,
            "error": str(e)
        }

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/categories")
def categories():
    return {
        "business": ["invoice", "contract", "purchase_order", "vendor_agreement", "report", "other"],
        "financial": ["financial_report", "budget_proposal", "expense_report", "invoice", "other"]
    }


def detect_sensitivity(data: GeminiResult):
    text = str(data.entities).lower() + " " + str(data.summary).lower()

    confidential_keywords = [
        "salary", "bank", "iban", "credit card", "account number",
        "confidential", "private", "tax", "revenue", "profit", "loss"
    ]

    internal_keywords = [
        "invoice", "contract", "budget", "expense", "vendor", "purchase"
    ]

    if any(word in text for word in confidential_keywords):
        return "confidential"

    if any(word in text for word in internal_keywords):
        return "internal"

    return "public"

def create_routing_tag(confidence_score: float, sensitivity: str):
    if sensitivity == "confidential":
        return "escalate"

    if confidence_score < 0.7:
        return "needs-review"

    return "auto-approved"


@app.post("/sensitivity")
def sensitivity(data: GeminiResult):
    return {
        "sensitivity": detect_sensitivity(data)
    }

@app.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    file_bytes = await file.read()

    try:
        text = ""

        # Method 1: PyMuPDF
        try:
            pdf = fitz.open(stream=file_bytes, filetype="pdf")
            for page in pdf:
                page_text = page.get_text("text")
                if page_text:
                    text += page_text + "\n"
        except Exception:
            text = ""

        # Method 2: pdfplumber fallback if PyMuPDF result is weak
        if len(text.strip()) < 50:
            text = ""
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

        if not text.strip():
            return {
                "success": False,
                "filename": file.filename,
                "file_type": "pdf",
                "error": "No text could be extracted from PDF. It may be scanned/image-based."
            }

        return {
            "success": True,
            "filename": file.filename,
            "file_type": "pdf",
            "extracted_text": text.strip()
        }

    except Exception as e:
        return {
            "success": False,
            "filename": file.filename,
            "file_type": "pdf",
            "error": str(e)
        }


@app.post("/enrich")
def enrich(data: GeminiResult):
    sensitivity_level = detect_sensitivity(data)
    routing_tag = create_routing_tag(data.confidence_score, sensitivity_level)

    adjusted_confidence = data.confidence_score

    if not data.entities:
        adjusted_confidence -= 0.1

    if not data.action_items:
        adjusted_confidence -= 0.05

    adjusted_confidence = max(0.0, min(1.0, adjusted_confidence))

    department_map = {
        "financial_report": "Finance",
        "budget_proposal": "Finance Planning",
        "expense_report": "Accounting",
        "invoice": "Accounts Payable",
        "accounting_statement": "Accounting",
        "earnings_summary": "Finance",
        "tax_document": "Tax Department",
        "other": "Finance"
    }

    return {
        "document_id": str(uuid.uuid4()),
        "financial_department": department_map.get(data.classification, "Finance"),
        "sensitivity": sensitivity_level,
        "routing_tag": routing_tag,
        "adjusted_confidence_score": adjusted_confidence,
        "processed_at": datetime.datetime.utcnow().isoformat()
    }