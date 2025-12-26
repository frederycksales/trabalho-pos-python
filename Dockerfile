FROM python:3.11-slim-bullseye

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Padrão: roda os testes
CMD ["pytest", "--maxfail=1", "--disable-warnings", "-q"]
