FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
EXPOSE 80
COPY index.py /opt/simple-web/index.py
USER 10001:10001
WORKDIR /code
HEALTHCHECK --interval=30s --timeout=4s --start-period=5s \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1/healthz', timeout=2).read()"]
CMD ["python", "/opt/simple-web/index.py"]
