FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY ui ./ui
COPY evals ./evals
COPY rubrics ./rubrics

EXPOSE 8000 8501 8502
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
