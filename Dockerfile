FROM python:3.12-slim
WORKDIR /app


COPY DAY20/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY DAY20/app/DAY20


WORKDIR /app/DAY20

EXPOSE 8000


CMD[
    "uvicorn",
    "main:app",
    "--host",
    "0.0.0.0",
    "--port",
    "8000"
]


