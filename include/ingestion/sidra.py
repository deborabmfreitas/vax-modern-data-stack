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
    return resposta.json()