from contextlib import closing

from airflow.providers.postgres.hooks.postgres import PostgresHook
from psycopg import sql
from psycopg.types.json import Jsonb


def ingestao_dados_raw(registros, nome_tabela, data_extracao):
    if not registros:
        raise ValueError("A carga completa precisa ter pelo menos um registro.")

    hook = PostgresHook(postgres_conn_id="vax_postgres")
    tabela = sql.Identifier("raw", nome_tabela)

    comando_criar_tabela = sql.SQL("""
        CREATE TABLE IF NOT EXISTS {} (
            dados JSONB NOT NULL,
            data_extracao DATE NOT NULL
        )
    """).format(tabela)

    comando_delete = sql.SQL("DELETE FROM {}").format(tabela)

    comando_insert = sql.SQL(
        "INSERT INTO {} (dados, data_extracao) VALUES (%s, %s)"
    ).format(tabela)

    with closing(hook.get_conn()) as conexao:
        conexao.autocommit = False

        with conexao.cursor() as cursor:
            cursor.execute("CREATE SCHEMA IF NOT EXISTS raw")
            cursor.execute(comando_criar_tabela)
            cursor.execute(comando_delete)

            for registro in registros:
                cursor.execute(comando_insert, (Jsonb(registro), data_extracao))

        conexao.commit()


def ingestao_incremental(
    registros, nome_tabela, data_extracao, campo_periodo, periodo
):
    if not registros:
        raise ValueError("A carga incremental precisa ter registros.")
    if any(not isinstance(registro, dict) or str(registro.get(campo_periodo)) != str(periodo) for registro in registros):
        raise ValueError("Todos os registros devem pertencer ao período informado.")

    hook = PostgresHook(postgres_conn_id="vax_postgres")
    tabela = sql.Identifier("raw", nome_tabela)

    consulta = sql.SQL("""
        SELECT EXISTS (
            SELECT 1 FROM {}
            WHERE dados ->> %s = %s
        )
    """).format(tabela)

    insercao = sql.SQL("""
        INSERT INTO {} (dados, data_extracao)
        VALUES (%s, %s)
    """).format(tabela)

    with closing(hook.get_conn()) as conexao:
        conexao.autocommit = False
        with conexao.cursor() as cursor:
            cursor.execute("CREATE SCHEMA IF NOT EXISTS raw")
            cursor.execute(sql.SQL("""
                CREATE TABLE IF NOT EXISTS {} (
                    dados JSONB NOT NULL,
                    data_extracao DATE NOT NULL
                )
            """).format(tabela))
            cursor.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"raw.{nome_tabela}",))
            cursor.execute(consulta, (campo_periodo, str(periodo)))
            if cursor.fetchone()[0]:
                print(f"Período {periodo} já carregado.")
                return False

            for registro in registros:
                cursor.execute(insercao, (Jsonb(registro), data_extracao))

        conexao.commit()
        return True


def periodos_carregados(nome_tabela, campo_periodo):
    """Consulta os períodos existentes sem alterar o banco."""
    hook = PostgresHook(postgres_conn_id="vax_postgres")
    tabela = sql.Identifier("raw", nome_tabela)
    with closing(hook.get_conn()) as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT to_regclass(%s)", (f"raw.{nome_tabela}",))
            if cursor.fetchone()[0] is None:
                return set()
            cursor.execute(
                sql.SQL("SELECT DISTINCT dados ->> %s FROM {}").format(tabela),
                (campo_periodo,),
            )
            return {linha[0] for linha in cursor.fetchall() if linha[0] is not None}
