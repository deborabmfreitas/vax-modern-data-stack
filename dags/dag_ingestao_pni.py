from include.ingestion.pni import extract_pni
import pendulum
from airflow.sdk import dag, task

@dag(
    dag_id="ingestao_dados_pni",
    start_date=pendulum.datetime(2026, 12, 7, tz="America/Recife"),
    schedule=None,
    catchup=False,
)

def dag_ingestao_pni():
    pass