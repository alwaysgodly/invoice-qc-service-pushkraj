from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import os

def create_invoice(filename, data):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    
    # Header
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, data["seller_name"])
    
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 80, "Invoice # " + data["invoice_number"])
    c.drawString(50, height - 100, "Invoice Date: " + data["invoice_date"])
    c.drawString(50, height - 120, "Due Date: " + data["due_date"])
    
    c.drawString(300, height - 80, "Bill To:")
    c.drawString(300, height - 100, data["buyer_name"])
    
    # Line Items Header
    y = height - 180
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Description")
    c.drawString(300, y, "Qty")
    c.drawString(350, y, "Unit Price")
    c.drawString(450, y, "Total")
    
    # Line Items
    y -= 20
    c.setFont("Helvetica", 12)
    for item in data["line_items"]:
        c.drawString(50, y, item["description"])
        c.drawString(300, y, str(item["quantity"]))
        c.drawString(350, y, f"{item['unit_price']:.2f}")
        c.drawString(450, y, f"{item['line_total']:.2f}")
        y -= 20
        
    # Totals
    y -= 40
    c.drawString(350, y, "Net Total:")
    c.drawString(450, y, f"{data['net_total']:.2f}")
    y -= 20
    c.drawString(350, y, "Tax (19%):")
    c.drawString(450, y, f"{data['tax_amount']:.2f}")
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(350, y, "Gross Total:")
    c.drawString(450, y, f"{data['gross_total']:.2f}")
    
    c.save()

def main():
    os.makedirs("test_invoices", exist_ok=True)
    
    invoice_1 = {
        "invoice_number": "INV-1001",
        "invoice_date": "2024-05-20",
        "due_date": "2024-06-20",
        "seller_name": "Tech Solutions Inc.",
        "buyer_name": "Global Corp",
        "net_total": 100.0,
        "tax_amount": 19.0,
        "gross_total": 119.0,
        "line_items": [
            {"description": "Consulting Service", "quantity": 1, "unit_price": 100.0, "line_total": 100.0}
        ]
    }
    
    invoice_2 = {
        "invoice_number": "INV-1002",
        "invoice_date": "2024-05-21",
        "due_date": "2024-06-21",
        "seller_name": "Widget Factory",
        "buyer_name": "Small Biz LLC",
        "net_total": 200.0,
        "tax_amount": 38.0,
        "gross_total": 238.0,
        "line_items": [
            {"description": "Widget A", "quantity": 10, "unit_price": 10.0, "line_total": 100.0},
            {"description": "Widget B", "quantity": 5, "unit_price": 20.0, "line_total": 100.0}
        ]
    }
    
    create_invoice("test_invoices/invoice_1.pdf", invoice_1)
    create_invoice("test_invoices/invoice_2.pdf", invoice_2)
    print("Test invoices created in 'test_invoices/'")

if __name__ == "__main__":
    main()
