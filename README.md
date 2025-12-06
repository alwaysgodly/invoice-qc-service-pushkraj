# Invoice QC System

A system to extract structured data from PDF invoices and validate them against business rules.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Design: Schema & Validation

### 1. Invoice Schema
Based on B2B invoice samples, we utilize the following structured layout.

| Field | Type | Description |
| :--- | :--- | :--- |
| `invoice_number` | string | Primary identifier (Mandatory). |
| `external_reference` | string | Optional secondary reference. |
| `invoice_date` | date | Issue date (YYYY-MM-DD). |
| `due_date` | date | Payment due date (Optional). |
| `seller_name` | string | Legal name of seller. |
| `seller_tax_id` | string | GST/VAT number of seller (Optional). |
| `seller_address` | string | Address of seller (Optional). |
| `buyer_name` | string | Legal name of buyer. |
| `buyer_tax_id` | string | GST/VAT number of buyer (Optional). |
| `buyer_address` | string | Address of buyer (Optional). |
| `currency` | string | ISO-3 identifier (e.g., INR, EUR). |
| `net_total` | float | Sum of line amounts before tax. |
| `tax_amount` | float | Tax charged. |
| `gross_total` | float | Total payable (`net_total` + `tax_amount`). |
| `line_items` | list | List of objects with `description`, `quantity`, `unit_price`, `line_total`. |

### 2. Validation Rules
The system applies four categories of rules to ensure data integrity.

#### ✔️ Completeness & Format
*   **Invoice Number**: Must not be empty.
*   **Mandatory Parties**: `seller_name` and `buyer_name` required.
*   **Dates**: `invoice_date` must be valid and within range (2000 - present+1yr).
*   **Currency**: Must be a valid ISO code (e.g., EUR, USD, INR).

#### 💰 Business Logic
*   **Totals Match**: `abs((net_total + tax_amount) - gross_total) <= 1.0`.
*   **Line Items Match**: `abs(sum(line_item_totals) - net_total) <= 1.0` (if items exist).
*   **Due Date Logic**: `due_date >= invoice_date` (if both exist).
*   **Non-Negative**: Totals must be >= 0.

#### ⚠️ Anomaly Detection
*   **Tax Sanity**: `gross_total` should not be significantly less than `net_total`.

### 3. Design Rationale
*   **Realistic Schema**: Modeled after enterprise ERP standards to ensure compatibility.
*   **Financial Logic**: Validation rules mirror standard accounting practices.
*   **Quality Control**: Line item details are included to enable meaningful mathematical verification.
*   **Extensibility**: The system is designed to easily accommodate future rules (e.g., specific tax rate validation).

## Usage: CLI

The CLI (`invoice_qc/cli.py`) supports three modes:

### 1. Extract Only
Extracts data from a folder of PDFs to a JSON file.
```bash
python -m invoice_qc.cli extract --pdf-dir pdfs --output extracted_invoices.json
```

### 2. Validate Only
Validates a JSON file of extracted invoices and generates a report.
```bash
python -m invoice_qc.cli validate --input extracted_invoices.json --report validation_report.json
```

### 3. Full Run
Performs extraction and validation in one step.
```bash
python -m invoice_qc.cli full-run --pdf-dir pdfs --report full_report.json
```

## Usage: HTTP API

The API provides endpoints for validation and extraction.

1. Start the server:
   ```bash
   uvicorn invoice_qc.api:app --reload
   ```

2. Access the documentation:
   Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in your browser.

3. Available Endpoints:
   - `GET /health`: Check status.
   - `POST /validate-json`: Send a list of invoice JSON objects to validate.
   - `POST /extract-and-validate-pdfs`: Upload PDF files to extract and validate.

## Development

- **Run Tests**:
  ```bash
  python tests/test_cli_manual.py
  python tests/test_api_e2e.py
  python verify_validator.py
  ```

## Integration Guide

### How to Integrate into a Larger System
1.  **Document Processing Pipeline**:
    *   Trigger: New PDF arrives in an S3 bucket.
    *   Action: Lambda function calls `POST /extract-and-validate-pdfs`.
    *   Result: If valid, ingest extracted data into ERP. If invalid, tag S3 object as `quarantine`.

2.  **Queue Consumer**:
    *   A worker script can poll a queue (e.g., RabbitMQ, SQS) for invoice file paths.
    *   The worker uses the `InvoiceExtractor` and `InvoiceValidator` classes directly to process and Ack/Nack the message.

3.  **Dashboard Integration**:
    *   The API returns standard JSON. Any dashboard (Grafana with JSON datasource, Retool, or custom React app) can fetch queue statistics or validation results.

### Docker Support

Containerize the application for easy deployment:

1.  **Build**:
    ```bash
    docker build -t invoice-qc .
    ```

2.  **Run**:
    ```bash
    docker run -p 8000:80 invoice-qc
    ```
    Access the console at `http://localhost:8000`.
