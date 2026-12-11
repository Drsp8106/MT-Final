FROM node:22-alpine AS ui
WORKDIR /ui
COPY frontend/ ./
RUN npm install --no-audit --no-fund && npm run build
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home fridge
COPY backend/ .
COPY --from=ui /ui/dist ./dist
USER fridge
ENV PORT=8080
CMD ["sh","-c","flask --app app init-db && exec gunicorn --bind 0.0.0.0:$PORT app:app"]
