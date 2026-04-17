FROM python:3.12-slim

WORKDIR /app
COPY note_server.py pyproject.toml ./

RUN pip install --no-cache-dir .

VOLUME /data
ENV NOTE_STORE_DB_PATH=/data/notes.db

EXPOSE 8000

CMD ["python", "note_server.py", "--transport", "sse"]
