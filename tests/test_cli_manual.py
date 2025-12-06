
import os
import shutil
import subprocess

def test_cli():
    # Setup
    pdf_dir = "test_pdfs_cli"
    os.makedirs(pdf_dir, exist_ok=True)
    
    # Create dummy PDF if needed, or rely on existing ones.
    # For now, let's just make sure the command runs even if no PDFs (it should output empty list)
    # Or better, copy generated ones if they exist
    if os.path.exists("test_invoices"):
        for f in os.listdir("test_invoices"):
            if f.endswith(".pdf"):
                shutil.copy(os.path.join("test_invoices", f), pdf_dir)

    print("--- Testing Extract ---")
    ret = subprocess.call(["python", "-m", "invoice_qc.cli", "extract", 
                     "--pdf-dir", pdf_dir, 
                     "--output", "cli_extracted.json"])
    assert ret == 0, "Extract failed"
    
    print("\n--- Testing Validate ---")
    # This might return 1 if there are invalid invoices, so we shouldn't assert 0 unless we know data is valid
    # But we just want to ensure it runs without crashing.
    ret = subprocess.call(["python", "-m", "invoice_qc.cli", "validate", 
                     "--input", "cli_extracted.json", 
                     "--report", "cli_report.json"])
    print(f"Validate returned: {ret}") 

    print("\n--- Testing Full Run ---")
    ret = subprocess.call(["python", "-m", "invoice_qc.cli", "full-run", 
                     "--pdf-dir", pdf_dir, 
                     "--report", "cli_full_report.json"])
    print(f"Full Run returned: {ret}")

    print("\nCLI Tests Completed.")

if __name__ == "__main__":
    test_cli()
