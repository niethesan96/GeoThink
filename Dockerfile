FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8 GEOTHINK_HOST=0.0.0.0
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt "whitebox>=2.3,<3"
# Install the official executable during image construction, not during a request.
RUN python -c "import whitebox; whitebox.WhiteboxTools()"
COPY *.py /app/
COPY data/doc_cache/*.md /app/data/doc_cache/
RUN mkdir -p /app/outputs
EXPOSE 8000 7860
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
