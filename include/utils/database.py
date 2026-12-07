from contextlib import closing

from airflow.providers.postgres.hooks.postgres import PostgresHook
from psycopg import sql
from psycopg.types.json import Jsonb


def ingestao_dados_raw(registros, nome_tabela, data_extracao):
    hook = PostgresHook(postgres_conn_id="vax_postgres")

    comando = sql.SQL(
        "INSERT INTO {} (dados, data_extracao) VALUES (%s, %s)"
    ).format(sql.Identifier("raw", nome_tabela))

    with closing(hook.get_conn()) as conexao:
        with conexao.cursor() as cursor:
            for municipio in registros[:2]:
                cursor.execute(comando, (Jsonb(municipio), data_extracao))

        conexao.commit()