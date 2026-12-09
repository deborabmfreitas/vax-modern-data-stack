import requests

def extract_ibge():
    url = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
    resposta = requests.get(url, timeout=10)
    resposta.raise_for_status()
    municipios_json = resposta.json()

    return municipios_json