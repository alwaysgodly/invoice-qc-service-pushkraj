import argparse
import json
import sys
import os
from invoice_qc.extractor import InvoiceExtractor
from invoice_qc.validator import InvoiceValidator

def extract_command(args):
    print(f"Extracting invoices from {args.pdf_dir}...")
    extractor = InvoiceExtractor()
    invoices = extractor.process_folder(args.pdf_dir)
    
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(invoices, f, indent=2, default=str)
    
    print(f"Extraction complete. Saved {len(invoices)} invoices to {args.output}")

def validate_command(args):
    print(f"Validating invoices from {args.input}...")
    with open(args.input, 'r', encoding='utf-8') as f:
        invoices = json.load(f)
    
    validator = InvoiceValidator()
    results = validator.validate_batch(invoices)
    
    with open(args.report, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    summary = results["summary"]
    print("\nValidation Summary:")
    print(f"  Total Invoices:   {summary['total_invoices']}")
    print(f"  Valid Invoices:   {summary['valid_invoices']}")
    print(f"  Invalid Invoices: {summary['invalid_invoices']}")
    
    if summary["error_counts"]:
        print("\n  Top Errors:")
        for err, count in summary["error_counts"].items():
            print(f"    - {err}: {count}")
    
    if summary["invalid_invoices"] > 0:
        return 1
    return 0

def full_run_command(args):
    print("Starting Full Run...")
    
    # 1. Extract
    extractor = InvoiceExtractor()
    invoices = extractor.process_folder(args.pdf_dir)
    print(f"Extracted {len(invoices)} invoices.")
    
    # 2. Validate
    validator = InvoiceValidator()
    results = validator.validate_batch(invoices)
    
    # 3. Save Report
    with open(args.report, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    summary = results["summary"]
    print("\nValidation Summary:")
    print(f"  Total Invoices:   {summary['total_invoices']}")
    print(f"  Valid Invoices:   {summary['valid_invoices']}")
    print(f"  Invalid Invoices: {summary['invalid_invoices']}")

    if summary["invalid_invoices"] > 0:
        return 1
    return 0

def main():
    parser = argparse.ArgumentParser(description="Invoice QC CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Extract
    extract_parser = subparsers.add_parser("extract", help="Extract data from PDFs")
    extract_parser.add_argument("--pdf-dir", required=True, help="Directory containing PDFs")
    extract_parser.add_argument("--output", required=True, help="Output JSON file for extracted data")

    # Validate
    validate_parser = subparsers.add_parser("validate", help="Validate extracted data")
    validate_parser.add_argument("--input", required=True, help="Input JSON file with extracted data")
    validate_parser.add_argument("--report", required=True, help="Output JSON file for validation report")

    # Full Run
    full_parser = subparsers.add_parser("full-run", help="Extract and validate in one go")
    full_parser.add_argument("--pdf-dir", required=True, help="Directory containing PDFs")
    full_parser.add_argument("--report", required=True, help="Output JSON file for validation report")

    args = parser.parse_args()

    ret = 0
    if args.command == "extract":
        extract_command(args)
    elif args.command == "validate":
        ret = validate_command(args)
    elif args.command == "full-run":
        ret = full_run_command(args)
    
    sys.exit(ret)

if __name__ == "__main__":
    main()
