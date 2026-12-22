FROM python:3.12-slim
WORKDIR /app
COPY requirements-cloud.txt .
RUN pip install --no-cache-dir -r requirements-cloud.txt && useradd --create-home pilot
COPY safeguards.py agent.py app.py ledger.py knowledge.py workflow.py cloud.py cloud_store.py index.html LICENSE LICENSE-MIT-v1.0 ./
USER pilot
CMD ["python","-u","cloud.py"]
