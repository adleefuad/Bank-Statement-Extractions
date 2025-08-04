FROM python:3.11-bullseye
RUN apt-get update -y && apt-get install curl libgomp1 vim -y
RUN mkdir /main
WORKDIR /main
COPY requirements.txt /main/
RUN pip install -r requirements.txt
COPY ./ /main
RUN ln -s /usr/bin/python3 /usr/bin/python
ENV AWS_DEFAULT_REGION=ap-southeast-1
ENV GIT_PYTHON_REFRESH=quiet