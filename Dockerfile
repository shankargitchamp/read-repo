FROM python:3.10-slim
WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

# Default command runs the orchestrator. Override to run other services.
CMD ["python", "orchestrator.py"]
