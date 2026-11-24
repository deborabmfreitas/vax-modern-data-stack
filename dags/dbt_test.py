# Airflow DAG using Astronomer Cosmos

from datetime import datetime
from pathlib import Path

from cosmos import DbtDag, ProjectConfig, ProfileConfig
from cosmos.profiles import PostgresUserPasswordProfileMapping

dbt_test = DbtDag(
    dag_id="dbt_test",
    project_config=ProjectConfig(
        Path("/usr/local/airflow/dbt")
    ),
    profile_config=ProfileConfig(
        profile_name="vax_dbt",
        target_name="dev",
        profile_mapping=PostgresUserPasswordProfileMapping(
            conn_id="vax_postgres",
            profile_args={"schema": "public"},
        ),
    ),
    schedule=None,
    start_date=datetime(2026, 1, 1),
    catchup=False,
)