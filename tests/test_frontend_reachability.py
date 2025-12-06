import subprocess
import time
import requests
import sys
import os

def test_frontend():
    print("Starting API server for frontend test...")
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "invoice_qc.api:app", "--port", "8002"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.getcwd()
    )
    time.sleep(5)
    
    base_url = "http://127.0.0.1:8002"
    
    try:
        # 1. Check Root Redirect
        print("Testing GET / ...")
        resp = requests.get(base_url, allow_redirects=False)
        # Should be a redirect
        if resp.status_code == 307:
            print("  Redirects OK")
        else:
             print(f"  Unexpected status: {resp.status_code}")

        # 2. Check Index HTML
        print("Testing GET /static/index.html ...")
        resp = requests.get(f"{base_url}/static/index.html")
        assert resp.status_code == 200
        assert "<title>Invoice QC Console</title>" in resp.text
        print("  index.html OK")

    finally:
        print("Stopping server...")
        server_process.terminate()
        server_process.wait()

if __name__ == "__main__":
    test_frontend()
