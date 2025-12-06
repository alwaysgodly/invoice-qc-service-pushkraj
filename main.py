import argparse
import json
import os
from invoice_qc.extractor import InvoiceExtractor

def main():
    parser = argparse.ArgumentParser(description="Extract data from invoice PDFs")
    parser.add_argument("input_folder", help="Folder containing PDF invoices")
    parser.add_argument("--output", default="output.json", help="Output JSON file path")
    
    args = parser.parse_args()
    
    extractor = InvoiceExtractor()
    results = extractor.process_folder(args.input_folder)
    
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"Extraction complete. Results saved to {args.output}")

if __name__ == "__main__":
    main()
