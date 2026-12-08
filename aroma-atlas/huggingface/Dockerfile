FROM python:3.11-slim
RUN pip install --no-cache-dir fastapi "uvicorn[standard]" requests huggingface_hub
RUN useradd -m -u 1000 user
USER user
WORKDIR /home/user/app
COPY --chown=user app.py .
ENV PYTHONUNBUFFERED=1
CMD ["python", "app.py"]
