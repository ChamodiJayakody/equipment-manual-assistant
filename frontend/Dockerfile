# The box that runs the web page. The code itself isn't copied in:
# docker-compose.yml shares the frontend folder with the box.
FROM python:3.13-slim

WORKDIR /code/frontend

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

CMD ["streamlit", "run", "web_page.py", "--server.address=0.0.0.0", "--server.headless=true", "--browser.gatherUsageStats=false"]
