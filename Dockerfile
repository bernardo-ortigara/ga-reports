FROM python:3.12-slim

# WeasyPrint system libraries (Pango, HarfBuzz) and fonts for the PDF.
# fonts-liberation: Liberation Sans has the same metrics as Arial, the email's font.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/
COPY api/ api/

CMD ["python", "-m", "app.main"]
