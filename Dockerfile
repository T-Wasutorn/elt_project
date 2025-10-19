FROM apache/airflow:2.9.3

USER root 

RUN apt-get update && apt-get install -y postgresql-client && rm -rf /var/lib/apt/lists/*
    # && pip install apache-airflow-providers-http \
    # && pip install apache-airflow-providers-airbyte 

USER airflow