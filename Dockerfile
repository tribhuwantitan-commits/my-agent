FROM python:3.12-slim
WORKDIR /app
COPY . /app
# No pip install needed, stdlib only
CMD ["python3", "run_24x7.py"]
