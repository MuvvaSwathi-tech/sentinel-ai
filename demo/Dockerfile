FROM python:3.11-slim
WORKDIR /app
COPY demo/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY demo ./demo
EXPOSE 8000
CMD ["uvicorn", "payment_service:app", "--host", "0.0.0.0", "--port", "8000", "--app-dir", "demo"]
