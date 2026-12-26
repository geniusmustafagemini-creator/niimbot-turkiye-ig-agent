FROM python:3.12-slim

# Modern ajans tipografisi (Montserrat + Inter) ve Türkçe karakter desteği
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core fonts-inter fonts-montserrat \
    && rm -rf /var/lib/apt/lists/*

# Hugging Face Spaces (UID 1000) ve Render uyumlu non-root kullanıcı
RUN useradd -m -u 1000 user
WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY niimbot_agent /app/niimbot_agent
COPY .env.example /app/.env.example

RUN mkdir -p /app/data /app/output && chown -R user:user /app
USER user

ENV PYTHONUNBUFFERED=1
ENV PORT=7860

EXPOSE 7860

CMD ["sh", "-c", "uvicorn niimbot_agent.api:app --host 0.0.0.0 --port ${PORT:-7860}"]
