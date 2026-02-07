FROM python:3.11-slim
WORKDIR /app
RUN pip install fastapi uvicorn psutil docker python-jose[cryptography] passlib[bcrypt] python-multipart
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
