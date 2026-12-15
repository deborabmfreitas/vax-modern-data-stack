# teste
import requests

def extract_pni():

    url = "https://apidadosabertos.saude.gov.br/vacinacao/doses-aplicadas-pni-2026"

    resposta = requests.get(
        url,
        params={"limit": 1000, "offset": 0},
        timeout=30
        )
    resposta.raise_for_status()

    dados = resposta.json()

    return dados