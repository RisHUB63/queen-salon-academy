FROM python:3.12-slim
WORKDIR /app
COPY server.py .
COPY public ./public
ENV DATA_DIR=/data PORT=8000
VOLUME /data
EXPOSE 8000
CMD ["python3", "server.py"]
