FROM node:22-bookworm-slim AS ui
WORKDIR /src
COPY desktop/frontend/package*.json ./
RUN npm ci
COPY desktop/frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 FXJ_HOSTED=1 SIVAAHO_SERVE_UI=1 SIVAAHO_DATA_DIR=/data
WORKDIR /opt/journal/backend
COPY cloud-deployment/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && groupadd -g 10001 journal && useradd -u 10001 -g journal journal && mkdir -p /data && chown journal:journal /data
COPY windows/app/backend/ ./
COPY --from=ui /src/dist/ /opt/journal/dist/
USER journal
EXPOSE 8000
CMD ["python","run_server.py"]
