from fastapi.testclient import TestClient
from invoice_qc.api import app
import json

client = TestClient(app)

def test_api():
    print("Testing GET /health...")
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    print("  OK")

    print("Testing POST /validate-json...")
    invoices = [
        {
            "invoice_number": "INV-001",
            "invoice_date": "2023-10-27",
            "gross_total": 100.0,
            "net_total": 84.03, # roughly 100/1.19
            "tax_amount": 15.97,
            "line_items": [] # Warning case
        }, 
        {
            "invoice_number": "INV-002" 
            # Invalid
        }
    ]
    response = client.post("/validate-json", json=invoices)
    assert response.status_code == 200
    data = response.json()
    
    summary = data["summary"]
    details = data["details"]
    
    assert summary["total_invoices"] == 2
    assert summary["valid_invoices"] == 0 # First one invalid due to empty line items rule I added
    assert summary["invalid_invoices"] == 2
    
    # Check specific error for first one
    assert "data_quality: no_line_items" in details[0]["errors"]
    
    print("  OK")
    
    print("\nAPI Tests Completed.")

if __name__ == "__main__":
    test_api()
