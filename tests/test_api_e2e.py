import subprocess
import time
import requests
import sys
import os
import signal

def test_api_e2e():
    # Start server
    print("Starting API server...")
    # Using python -m uvicorn ... to ensure we use the same python env
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "invoice_qc.api:app", "--port", "8001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.getcwd()
    )
    
    # Wait for startup
    time.sleep(5)
    
    base_url = "http://127.0.0.1:8001"
    
    try:
        # 1. Health
        print("Testing GET /health...")
        try:
            resp = requests.get(f"{base_url}/health")
            resp.raise_for_status()
            assert resp.json() == {"status": "ok"}
            print("  OK")
        except Exception as e:
            print(f"Health check failed: {e}")
            raise

        # 2. Validate JSON
        print("Testing POST /validate-json...")
        invoices = [
            {
                "invoice_number": "INV-001",
                "invoice_date": "2023-10-27",
                "gross_total": 100.0,
                "net_total": 84.03,
                "tax_amount": 15.97,
                "line_items": []
            }
        ]
        resp = requests.post(f"{base_url}/validate-json", json=invoices)
        resp.raise_for_status()
        data = resp.json()
        assert data["summary"]["total_invoices"] == 1
        print("  OK")

    finally:
        print("Stopping server...")
        server_process.terminate()
        server_process.wait()
        # Print server output if it failed early
        if server_process.returncode is not None and server_process.returncode != 0:
            print("Server Output:")
            print(server_process.stdout.read().decode())
            print(server_process.stderr.read().decode())

if __name__ == "__main__":
    test_api_e2e()
