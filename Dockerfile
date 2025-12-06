FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Create directory for PDFs if needed
RUN mkdir -p pdfs

# Expose port (FastAPI default)
EXPOSE 80

# Run the application
CMD ["uvicorn", "invoice_qc.api:app", "--host", "0.0.0.0", "--port", "80"]
