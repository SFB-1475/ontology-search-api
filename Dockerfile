FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV HF_HOME=/app/.cache/huggingface
ENV SENTENCE_TRANSFORMERS_HOME=/app/.cache/sentence_transformers

WORKDIR /app

ARG DEFAULT_MODEL=msmarco-MiniLM-L-12-v3

COPY requirements.txt data/requirements.txt ./
RUN pip install --upgrade pip && \
    pip install -r requirements.txt gunicorn

COPY app ./app
COPY data ./data
COPY wsgi.py config.example.ini ./
RUN cp config.example.ini config.ini
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('${DEFAULT_MODEL}')"

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--preload", "--timeout", "180", "wsgi:application"]
