# Use Python 3.11 slim image (Bookworm for stability)
FROM python:3.11-slim-bookworm

# Set working directory
WORKDIR /app

# Install system dependencies and Chromium for scraping
# Added curl and unzip for utility
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    unzip \
    chromium \
    chromium-driver \
    libnss3 \
    && rm -rf /var/lib/apt/lists/*

# Set environment variables for Chromium
ENV CHROME_BIN=/usr/bin/chromium
ENV CHROMEDRIVER_PATH=/usr/bin/chromedriver
ENV PYTHONUNBUFFERED=1

# Copy requirements first for better caching
COPY requirements.txt .

# Install CPU-only PyTorch first (Prevents installing massive GPU drivers)
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create uploads directory
RUN mkdir -p ./uploads

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/api/health', timeout=10)"

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
