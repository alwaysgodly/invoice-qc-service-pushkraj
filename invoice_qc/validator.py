from collections import defaultdict

class InvoiceValidator:
    def __init__(self):
        pass

    def validate_invoice(self, invoice):
        """
        Validates a single invoice dictionary against defined rules.
        Returns a dictionary with validation results.
        """
        invoice_id = invoice.get("invoice_number", "UNKNOWN_ID")
        errors = []
        
        # Rule 1: Missing Fields
        required_fields = ["invoice_number", "invoice_date", "gross_total"]
        for field in required_fields:
            if not invoice.get(field):
                errors.append(f"missing_field: {field}")

        # Rule 2: Empty Line Items
        if not invoice.get("line_items"):
            errors.append("data_quality: no_line_items")

        # Rule 3: Totals Mismatch
        # We need to be careful with None values for math operations
        net_total = invoice.get("net_total")
        tax_amount = invoice.get("tax_amount")
        gross_total = invoice.get("gross_total")
        line_items = invoice.get("line_items", [])

        # Check 3a: Sum of line items vs Net Total
        if net_total is not None:
            calculated_net = sum(item.get("line_total", 0.0) or 0.0 for item in line_items)
            if abs(calculated_net - net_total) > 0.05:
                # Provide more context in debug if needed, but simple error for now
                errors.append("business_rule_failed: line_items_sum_mismatch")

        # Check 3b: Net + Tax vs Gross
        if net_total is not None and tax_amount is not None and gross_total is not None:
            calculated_gross = net_total + tax_amount
            if abs(calculated_gross - gross_total) > 0.05:
                errors.append("business_rule_failed: gross_total_mismatch")

        return {
            "invoice_id": invoice_id,
            "is_valid": len(errors) == 0,
            "errors": errors
        }

    def validate_batch(self, invoices):
        """
        Validates a list of invoices and returns a summary and detailed results.
        """
        details = []
        summary = {
            "total_invoices": 0,
            "valid_invoices": 0,
            "invalid_invoices": 0,
            "error_counts": defaultdict(int)
        }

        for invoice in invoices:
            result = self.validate_invoice(invoice)
            details.append(result)

            summary["total_invoices"] += 1
            if result["is_valid"]:
                summary["valid_invoices"] += 1
            else:
                summary["invalid_invoices"] += 1
                for error in result["errors"]:
                    summary["error_counts"][error] += 1
        
        # Convert defaultdict to regular dict for clean output
        summary["error_counts"] = dict(summary["error_counts"])
        
        return {
            "summary": summary,
            "details": details
        }
