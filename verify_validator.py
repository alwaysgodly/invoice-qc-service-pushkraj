from invoice_qc.validator import InvoiceValidator
import json

def run_tests():
    validator = InvoiceValidator()
    
    # Case 1: Valid Invoice
    valid_invoice = {
        "invoice_number": "INV-001",
        "invoice_date": "2023-10-27",
        "net_total": 100.0,
        "tax_amount": 19.0,
        "gross_total": 119.0,
        "line_items": [
            {"line_total": 50.0},
            {"line_total": 50.0}
        ]
    }
    
    # Case 2: Missing Fields
    missing_fields_invoice = {
        "invoice_number": "INV-002",
        # Missing date
        "net_total": 100.0,
        "gross_total": 119.0,
        "line_items": [{"line_total": 100.0}]
    }
    
    # Case 3: Math Error (Line items)
    math_error_invoice = {
        "invoice_number": "INV-003",
        "invoice_date": "2023-10-27",
        "net_total": 100.0,
        "tax_amount": 19.0,
        "gross_total": 119.0,
        "line_items": [
            {"line_total": 40.0}, # Sums to 80, not 100
            {"line_total": 40.0}
        ]
    }
    
    # Case 4: Math Error (Gross)
    gross_error_invoice = {
        "invoice_number": "INV-004",
        "invoice_date": "2023-10-27",
        "net_total": 100.0,
        "tax_amount": 19.0,
        "gross_total": 120.0, # Should be 119
        "line_items": [
            {"line_total": 50.0},
            {"line_total": 50.0}
        ]
    }

    batch = [valid_invoice, missing_fields_invoice, math_error_invoice, gross_error_invoice]
    
    print("Running Batch Validation...")
    results = validator.validate_batch(batch)
    
    print(json.dumps(results, indent=2))
    
    # Assertions
    summary = results["summary"]
    assert summary["total_invoices"] == 4, f"Expected 4 invoices, got {summary['total_invoices']}"
    assert summary["valid_invoices"] == 1, f"Expected 1 valid invoice, got {summary['valid_invoices']}"
    assert summary["invalid_invoices"] == 3, f"Expected 3 invalid invoices, got {summary['invalid_invoices']}"
    
    print("\nSUCCESS: All validation logic tests passed!")

if __name__ == "__main__":
    run_tests()
