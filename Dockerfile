FROM python:3.12-slim
WORKDIR /app
COPY app.py index.html ./
EXPOSE 8080
USER 65534:65534
CMD ["python", "-u", "app.py"]
