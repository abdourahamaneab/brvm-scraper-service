# Dockerfile Simple - BRVM Scraper (Python/Flask)
FROM python:3.11-slim
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    libnss3 \
    libxss1 \
    libasound2 \
    fonts-liberation \
    libappindicator3-1 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers (sans install-deps)
RUN playwright install chromium --with-deps || playwright install chromium

# Copy application
COPY . .

EXPOSE 5000
CMD ["python", "app.py"]
