FROM python:3.6-slim
WORKDIR /app
COPY . .
RUN pip install -e .
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0"]
