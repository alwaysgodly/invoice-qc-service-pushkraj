import pdfplumber
import sys

def print_text(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            print(f"--- Page {page.page_number} ---")
            print(page.extract_text())
            print("----------------")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print_text(sys.argv[1])
    else:
        print("Usage: python debug_text.py <pdf_file>")
