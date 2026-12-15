import requests

def extract_sidra(ano: int):
    if ano < 2024:
        raise ValueError("O ano deve ser 2024 ou posterior.")

    url = (
        "https://apisidra.ibge.gov.br/values/"
        f"t/6579/n6/all/v/9324/p/{ano}"
    )

    resposta = requests.get(url, timeout=10)
    resposta.raise_for_status()
    dados = resposta.json()
    if not isinstance(dados, list) or not dados:
        raise ValueError(f"Resposta vazia ou inválida para o ano {ano}.")
    if len(dados) == 1:
        raise ValueError(
            f"O SIDRA não retornou registros para {ano}. O ano pode ainda não "
            "estar disponível; confira a fonte e execute a DAG novamente."
        )

    registros = dados[1:]
    codigos = set()
    for registro in registros:
        if not isinstance(registro, dict) or registro.get("D3C") != str(ano):
            raise ValueError(f"Registro inválido para o ano {ano}.")
        codigo = registro.get("D1C")
        if not isinstance(codigo, str) or not codigo.isdigit() or codigo in codigos:
            raise ValueError(f"Código de município ausente ou duplicado em {ano}.")
        codigos.add(codigo)

    return registros
