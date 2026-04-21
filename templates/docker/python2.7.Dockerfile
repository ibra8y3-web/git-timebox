FROM python:2.7-slim
WORKDIR /app
RUN pip install --upgrade pip
COPY . .
RUN pip install -e .
CMD ["python", "app.py"]
