FROM python:3.12-alpine

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY app.py /app/app.py

RUN adduser -D -u 10001 appuser
USER appuser

EXPOSE 8000

CMD ["python", "/app/app.py"]
