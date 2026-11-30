FROM python:3.12-slim
EXPOSE 80
WORKDIR /code
COPY index.py .
CMD ["python", "index.py"]
