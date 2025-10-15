FROM public.ecr.aws/docker/library/python:3.10.15-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
ENV PYTHONUNBUFFERED=1
# default command opens the help
ENTRYPOINT ["python", "app/secure_encryptor.py"]
CMD ["-h"]
