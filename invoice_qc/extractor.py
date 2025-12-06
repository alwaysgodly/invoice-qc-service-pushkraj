import re
import pdfplumber
import json
import os
from dateutil import parser
from datetime import datetime

class InvoiceExtractor:
    def __init__(self):
        pass

    def extract_text(self, pdf_path):
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading {pdf_path}: {e}")
        return text

    def parse_date(self, date_str):
        if not date_str:
            return None
        try:
            dt = parser.parse(date_str, fuzzy=True)
            return dt.strftime("%Y-%m-%d")
        except:
            return None

    def parse_currency(self, amount_str):
        if not amount_str:
            return None
        # Remove currency symbols and non-numeric chars except dot and comma
        clean_str = re.sub(r'[^\d.,]', '', amount_str)
        
        # European format: 1.234,56 -> 1234.56
        # US format: 1,234.56 -> 1234.56
        
        if ',' in clean_str and '.' in clean_str:
            last_comma = clean_str.rfind(',')
            last_dot = clean_str.rfind('.')
            if last_comma > last_dot: # 1.234,56
                clean_str = clean_str.replace('.', '').replace(',', '.')
            else: # 1,234.56
                clean_str = clean_str.replace(',', '')
        elif ',' in clean_str: # 123,45 or 1,234
            # If it has 3 digits after comma, it's likely a thousand separator, unless it's exactly 3 decimal places (rare in currency)
            # But usually 2 decimal places. 
            parts = clean_str.split(',')
            if len(parts[-1]) == 2: # Likely decimal
                clean_str = clean_str.replace(',', '.')
            else:
                clean_str = clean_str.replace(',', '') # Thousand separator
        
        try:
            return float(clean_str)
        except:
            return None

    def extract_fields(self, text):
        data = {
            "invoice_number": None,
            "invoice_date": None,
            "due_date": None,
            "seller_name": None,
            "buyer_name": None,
            "currency": "EUR", 
            "net_total": None,
            "tax_amount": None,
            "gross_total": None,
            "line_items": []
        }

        lines = text.split('\n')

        # Invoice Number
        # English: Invoice #, Invoice Number
        # German: Rechnung Nr., Rechnungsnummer, Bestellung (Order)
        inv_num_match = re.search(r'(?i)(?:invoice|rechnung|bestellung)\s*(?:nr\.?|#|nummer)?\s*[:.]?\s*([A-Z0-9-]+)', text)
        if inv_num_match:
            data["invoice_number"] = inv_num_match.group(1)

        # Dates
        # English: Invoice Date, Date
        # German: Rechnungsdatum, Datum, Lieferdatum
        date_match = re.search(r'(?i)(?:invoice\s*date|rechnungsdatum|datum|date)\s*[:.]?\s*(\d{4}[-/\.]\d{1,2}[-/\.]\d{1,2}|\d{1,2}[-/\.]\d{1,2}[-/\.]\d{2,4})', text)
        if date_match:
            data["invoice_date"] = self.parse_date(date_match.group(1))
            
        due_date_match = re.search(r'(?i)(?:due\s*date|fällig|zahlbar)\s*[:.]?\s*(\d{4}[-/\.]\d{1,2}[-/\.]\d{1,2}|\d{1,2}[-/\.]\d{1,2}[-/\.]\d{2,4})', text)
        if due_date_match:
            data["due_date"] = self.parse_date(due_date_match.group(1))

        # Totals
        for line in lines:
            line_lower = line.lower()
            # Gross Total
            if ("total" in line_lower or "gesamtwert" in line_lower or "brutto" in line_lower or "endbetrag" in line_lower) and "net" not in line_lower and "mwst" not in line_lower and "tax" not in line_lower:
                 # Look for "inkl. MwSt" which is gross
                amounts = re.findall(r'\d+[.,]\d{2}', line)
                if amounts:
                    data["gross_total"] = self.parse_currency(amounts[-1])
            
            # Specific case for "Gesamtwert inkl. MwSt."
            if "gesamtwert inkl. mwst" in line_lower:
                 amounts = re.findall(r'\d+[.,]\d{2}', line)
                 if amounts:
                    data["gross_total"] = self.parse_currency(amounts[-1])

            # Tax
            if ("tax" in line_lower or "vat" in line_lower or "mwst" in line_lower) and "inkl" not in line_lower:
                amounts = re.findall(r'\d+[.,]\d{2}', line)
                if amounts:
                    data["tax_amount"] = self.parse_currency(amounts[-1])
            
            # Net Total
            if "net" in line_lower or "subtotal" in line_lower or "netto" in line_lower or ("gesamtwert" in line_lower and "inkl" not in line_lower):
                amounts = re.findall(r'\d+[.,]\d{2}', line)
                if amounts:
                    data["net_total"] = self.parse_currency(amounts[-1])

        # Seller Name (First non-empty line that isn't a page number)
        clean_lines = [l.strip() for l in lines if l.strip()]
        for l in clean_lines:
            if "seite" in l.lower() and "von" in l.lower():
                continue
            data["seller_name"] = l
            break
        
        # Buyer Name
        bill_to_idx = -1
        for i, line in enumerate(lines):
            if "bill to" in line.lower() or "empfänger" in line.lower() or "kunden" in line.lower():
                bill_to_idx = i
                break
        
        if bill_to_idx != -1:
            line = lines[bill_to_idx]
            match = re.search(r'(?i)(?:bill\s*to|empfänger)\s*[:.]?\s*(.*)', line)
            if match:
                candidate = match.group(1).strip()
                if candidate and len(candidate) > 1:
                    data["buyer_name"] = candidate
            
            if not data["buyer_name"] and bill_to_idx + 1 < len(lines):
                next_line = lines[bill_to_idx + 1]
                if "invoice date" in next_line.lower() or "datum" in next_line.lower():
                     pass
                else:
                    data["buyer_name"] = next_line.strip()

        # Dates - Aggressive fallback
        if not data["invoice_date"]:
             # Look for any date pattern dd.mm.yyyy
             date_matches = re.findall(r'(\d{2}\.\d{2}\.\d{4})', text)
             if date_matches:
                 data["invoice_date"] = self.parse_date(date_matches[0])

        # Line Items
        for line in lines:
            if ("total" in line.lower() or "gesamtwert" in line.lower() or "summe" in line.lower()) and "net" not in line.lower():
                continue 
            
            match = re.search(r'^\s*(\d+)?\s*(.+?)\s+(\d+(?:[.,]\d+)?)\s*(?:VE|Stück|Stk|pcs)?.*?\s+(\d+[.,]\d{2})\s*$', line)
            if match:
                description = match.group(2).strip()
                if "description" in description.lower() or "bezeichnung" in description.lower():
                    continue
                
                # Exclude tax lines that look like line items
                if "mwst" in description.lower() or "tax" in description.lower() or "vat" in description.lower():
                    continue

                qty_str = match.group(3).replace(',', '.')
                try:
                    qty = float(qty_str)
                except:
                    qty = 1.0
                
                line_total = self.parse_currency(match.group(4))
                
                # Estimate unit price
                unit_price = 0.0
                if qty > 0 and line_total:
                    unit_price = line_total / qty

                data["line_items"].append({
                    "description": description,
                    "quantity": qty,
                    "unit_price": unit_price,
                    "line_total": line_total
                })
        
        return data

    def process_folder(self, folder_path):
        results = []
        if not os.path.exists(folder_path):
            print(f"Folder not found: {folder_path}")
            return results

        for filename in os.listdir(folder_path):
            if filename.lower().endswith(".pdf"):
                file_path = os.path.join(folder_path, filename)
                print(f"Processing {filename}...")
                text = self.extract_text(file_path)
                data = self.extract_fields(text)
                # Ensure filename is tracked if needed, or just append to list
                results.append(data)
        
        return results
