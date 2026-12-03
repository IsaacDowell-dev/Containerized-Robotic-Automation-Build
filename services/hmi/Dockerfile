FROM python:3.14
WORKDIR /app
COPY requirements.txt .
RUN apt-get update
RUN apt-get install -y iputils-ping
RUN pip install -r requirements.txt
COPY /app .
CMD ["python3", "server.py"]