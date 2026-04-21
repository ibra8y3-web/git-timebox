FROM python:3.8-slim
WORKDIR /app
COPY . .
RUN pip install -e .
CMD ["python", "app.py"]
