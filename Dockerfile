FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /data
EXPOSE 8300
CMD ["sh", "-c", "python -c 'import app; app.init_db()' && gunicorn -w 2 -b 0.0.0.0:8300 --timeout 60 app:app"]
