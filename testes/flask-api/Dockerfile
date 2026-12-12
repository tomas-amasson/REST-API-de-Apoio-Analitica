FROM python:3.12.3
WORKDIR /api

ENV TZ=America/Sao_Paulo
COPY libraries.txt .
RUN pip install --no-cache-dir -r libraries.txt

EXPOSE 5000
CMD ["python3", "class_selector.py"]
