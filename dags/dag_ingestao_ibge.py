from include.ingestion.ibge import extract_ibge
from include.utils.database import ingestao_dados_raw
import pendulum
from airflow.sdk import dag, task


@dag(
    dag_id="ingestao_dados_ibge",
    start_date=pendulum.datetime(2026, 12, 7, tz="America/Recife"),
    schedule=None,
    catchup=False,
)
def dag_ingestao_ibge():
    @task
    def extract():
        registros = extract_ibge()

        data_extracao = pendulum.now("America/Recife").date()
        
        ingestao_dados_raw(
            registros,
            nome_tabela="api_ibge_municipios",
            data_extracao=data_extracao,
        )

    extract()


dag_ingestao_ibge()