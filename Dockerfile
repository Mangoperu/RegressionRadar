# The website by default. For the API, see the README.
FROM python:3.13-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
COPY radar radar
COPY evals evals
COPY app app
COPY alerts alerts
EXPOSE 8501 8000
CMD ["streamlit", "run", "app/site.py", "--server.address=0.0.0.0", "--server.headless=true"]
