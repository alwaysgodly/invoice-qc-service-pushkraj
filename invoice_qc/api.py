from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from invoice_qc.validator import InvoiceValidator
from invoice_qc.extractor import InvoiceExtractor
import tempfile
import os
import shutil

from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from invoice_qc.validator import InvoiceValidator
from invoice_qc.extractor import InvoiceExtractor
import tempfile
import os
import shutil

app = FastAPI(title="Invoice QC API")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return RedirectResponse(url="/static/index.html")

class Invoice(BaseModel):
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    gross_total: Optional[float] = None
    net_total: Optional[float] = None
    tax_amount: Optional[float] = None
    line_items: List[Dict[str, Any]] = []
    # Allow other fields
    class Config:
        extra = "allow"

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/validate-json")
def validate_json(invoices: List[Dict[str, Any]]):
    """
    Validates a list of invoice objects.
    """
    validator = InvoiceValidator()
    results = validator.validate_batch(invoices)
    return results

@app.post("/extract-and-validate-pdfs")
def extract_and_validate_pdfs(files: List[UploadFile] = File(...)):
    """
    Accepts PDF file uploads, extracts data, and runs validation.
    """
    extractor = InvoiceExtractor()
    validator = InvoiceValidator()
    
    # Create a unique temp folder for this request
    with tempfile.TemporaryDirectory() as tmpdirname:
        saved_files = []
        for file in files:
            if not file.filename.lower().endswith('.pdf'):
                continue
            
            file_path = os.path.join(tmpdirname, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_files.append(file_path)
        
        # Extract (reuses existing process_folder logic)
        extracted_data = extractor.process_folder(tmpdirname)
        
        # Validate
        validation_results = validator.validate_batch(extracted_data)
        
        return {
            "extracted_data": extracted_data,
            "validation_results": validation_results
        }
