from datetime import datetime, timedelta, timezone
from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "data-engineer",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}
local_tz = timezone(timedelta(hours=5, minutes=30))

with DAG(
    dag_id="self_healing_executor",
    default_args=default_args,
    description="Executes approved data fixes",
    schedule_interval="*/2 * * * *",  # every 2 minutes
    start_date=datetime(2026, 5, 3, tzinfo=local_tz),
    catchup=False,
) as dag:

    run_executor = BashOperator(
        task_id="run_executor",
        bash_command="python /opt/airflow/consumer/executor.py"
    )

    run_executor