FROM python:3.10-slim

WORKDIR /app

# Ensure we don't write python bytecode and force unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose ports for Hugging Face (7860) and the backend (8000)
EXPOSE 7860
EXPOSE 8000

# Start script
CMD ["python", "main.py"]
