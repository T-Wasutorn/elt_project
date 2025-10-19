from datetime import datetime
from airflow import DAG
from docker.types import Mount

# from airflow.operators.python import PythonOperator
# from airflow.operators.bash import BashOperator

from airflow.utils.dates import days_ago
from airflow.providers.airbyte.operators.airbyte import AirbyteTriggerSyncOperator

from airflow.providers.docker.operators.docker import DockerOperator
import subprocess

CONN_ID = 'b1e7f58d-e230-4712-b9d2-1eeb6f723ba7'

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
}

# def run_elt_script():
#     script_path = "/opt/airflow/elt/elt_script.py"
#     result = subprocess.run(["python", script_path],
#                             capture_output=True, text=True)
#     if result.returncode != 0:
#         raise Exception(f"Script failed with error: {result.stderr}")
#     else:
#         print(result.stdout)
    
dag = DAG(
    'elt_and_dbt',
    default_args = default_args,
    description = 'An ELT workflow with dbt',
    start_date = datetime(2025, 10, 15),
    catchup = False
)

t1 = AirbyteTriggerSyncOperator(
    task_id = "airbyte_postgres_postgres",
    airbyte_conn_id = 'airbyte',
    connection_id = CONN_ID,
    asynchronous = False,
    timeout = 3600,
    wait_seconds = 3,
    dag = dag
)

t2 = DockerOperator(
    task_id = "dbt_run",
    image = "ghcr.io/dbt-labs/dbt-postgres:1.4.7",
    command = [
        "run",
        "--profiles-dir",
        "/root/.dbt",
        "--project-dir",
        "/opt/airflow/dbt",
        "--full-refresh"
    ],
    auto_remove = True,
    docker_url = "unix://var/run/docker.sock",
    network_mode = "elt_network",
    mounts = [
        Mount(source="/c/Users/adimn/elt/custom_postgres", target="/opt/airflow/dbt", type="bind"),
        Mount(source="/c/Users/adimn/.dbt", target="/root/.dbt", type="bind")
    ],
    mount_tmp_dir=False,
    dag = dag
)

t1 >> t2