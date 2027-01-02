# The box that runs the backend. The code itself isn't copied in:
# docker-compose.yml shares the backend folder with the box.
FROM python:3.13-slim

WORKDIR /code/backend

# Install PyTorch for ordinary processors first. The default Linux version
# also brings several gigabytes for NVIDIA graphics cards.
RUN pip install --no-cache-dir torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--reload"]
