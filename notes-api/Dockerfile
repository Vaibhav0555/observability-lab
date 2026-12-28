# Small official Python image
FROM python:3.13-slim

# Work inside /app in the container
WORKDIR /app

# Install dependencies first (Docker caches this layer if requirements don't change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app code
COPY app.py .

# The app listens on port 8000
EXPOSE 8000

# Start the web server
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
