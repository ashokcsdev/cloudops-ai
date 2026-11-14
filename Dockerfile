FROM python:3.12-slim

WORKDIR /app

RUN python -m pip install --no-cache-dir fastapi==0.162.4 uvicorn==0.54.0

COPY src/cloudops_ai/ ./cloudops_ai/

USER 10001:10001

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "cloudops_ai.main:app", "--host", "0.0.0.0", "--port", "8000"]