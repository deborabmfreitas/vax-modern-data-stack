# Ingestão de dados

Os módulos desta pasta consultam as fontes. As DAGs definem as execuções e `include/utils/database.py` concentra as funções de carga no PostgreSQL analítico.

As tabelas raw armazenam cada registro original em `dados` (JSONB) e a data local da extração em `data_extracao` (DATE). A conexão Airflow utilizada é `vax_postgres`.

## IBGE: municípios

- Fonte: API de Localidades do IBGE, endpoint `https://servicodados.ibge.gov.br/api/v1/localidades/municipios`.
- Extração: `include/ingestion/ibge.py`.
- DAG: `dags/dag_ingestao_ibge.py`, atualmente sem agendamento automático.
- Destino: `raw.api_ibge_municipios`.
- Carga: substituição completa dos dados existentes pela resposta recebida, em uma transação.

## SIDRA: população

- Fonte: API SIDRA, tabela 6579, variável 9324, nível territorial 6 (município).
- Endpoint por ano: `https://apisidra.ibge.gov.br/values/t/6579/n6/all/v/9324/p/{ano}`.
- Extração e validação: `include/ingestion/sidra.py`. O primeiro objeto, com nomes das colunas, é retirado antes da carga.
- DAG: `dags/dag_ingestao_sidra.py`, agendada para 30 de setembro às 00h, horário de Recife.
- Destino: `raw.api_sidra_populacao`.
- Carga: busca anos ausentes desde 2024 até o ano da execução e adiciona cada ano em uma transação. Os anos já presentes são preservados.
- A presença de uma linha faz o código considerar o ano carregado; isso não comprova que uma carga anterior está completa. Alterações em anos já presentes não são atualizadas automaticamente.
- Se a resposta tiver somente o cabeçalho, a tarefa falha com mensagem de possível indisponibilidade. Após conferir a fonte, a DAG pode ser disparada novamente.