from include.ingestion.sidra import extract_sidra
from include.utils.database import ingestao_incremental, periodos_carregados
import pendulum
from airflow.sdk import dag, task


@dag(
    dag_id="ingestao_dados_sidra",
    start_date=pendulum.datetime(2026, 12, 7, tz="America/Recife"),
    schedule="0 0 30 9 *",
    catchup=False,
    max_active_runs=1,
)
def dag_ingestao_sidra():
    @task
    def extract():
        data_extracao = pendulum.now("America/Recife").date()
        tabela = "api_sidra_populacao"
        carregados = periodos_carregados(tabela, "D3C")

        for ano in range(2024, data_extracao.year + 1):
            if str(ano) in carregados:
                continue
            registros = extract_sidra(ano)
            ingestao_incremental(registros, tabela, data_extracao, "D3C", ano)

    extract()


dag_ingestao_sidra()
