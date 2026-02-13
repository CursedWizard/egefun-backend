FROM python:3.10.1
ENV PYTHONUNBUFFERED=1
WORKDIR /egefun
COPY requirements.txt .
EXPOSE 8000
RUN pip3 install -r requirements.txt
RUN apt-get update
RUN apt install -y netcat

