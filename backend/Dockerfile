FROM python:3.9-slim

WORKDIR /app

# Copy requirements from current directory (backend/)
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire backend directory content into /app/backend
# Because our import structure is `from backend.app...`
COPY . /app/backend

# Set PYTHONPATH to /app so `backend` package is found
ENV PYTHONPATH=/app

# Command to run from /app
CMD ["uvicorn", "backend.main:socket_app", "--host", "0.0.0.0", "--port", "8000"]
