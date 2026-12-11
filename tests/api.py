"Testa cada rota da API rodando em localhost (suba a API antes: uvicorn script.server.main:app)"
import os
import requests
from pathlib import Path
from dotenv import load_dotenv

#Lê o API_KEY do .env da raiz do projeto
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

BASE_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY")
HEADERS = {"Authorization": f"Bearer {API_KEY}"}
TIMEOUT = 60

FEATURES = ["open_time", "open", "high", "low", "close", "volume", "close_time", "before_close"]


def check(name:str, condition:bool) -> None:

    print(f"{'PASS' if condition else 'FAIL'} - {name}")

    if not condition:

        raise AssertionError(name)


def call(method:str, path:str, headers:dict|None=HEADERS, **kwargs) -> requests.Response:

    return requests.request(method, f"{BASE_URL}{path}", headers=headers, timeout=TIMEOUT, **kwargs)


def test_auth() -> None:

    #Middleware
    response = call("GET", "/health/", headers=None)
    check("sem Authorization retorna 401", response.status_code == 401)

    response = call("GET", "/health/", headers={"Authorization": "Bearer chave-errada"})
    check("Authorization inválido retorna 401", response.status_code == 401)


def test_health() -> None:

    response = call("GET", "/health/")
    check("GET /health retorna 200", response.status_code == 200)
    check("GET /health retorna status True", response.json() == {"status": True})


def test_predict() -> None:

    #GET devolve a config do modelo
    response = call("GET", "/predict/")
    check("GET /predict retorna 200", response.status_code == 200)

    config = response.json()
    check("GET /predict tem as features do modelo", config.get("features") == FEATURES)

    for key in ["threshold", "range", "retry", "acerts"]:

        check(f"GET /predict tem a chave {key}", key in config)

    #POST pega o candle de ontem e faz o predict
    response = call("POST", "/predict/")
    check("POST /predict retorna 200", response.status_code == 200)

    body = response.json()
    check("POST /predict retorna predict numérico", isinstance(body.get("predict"), float))
    check("POST /predict retorna predict positivo", body["predict"] > 0)
    check("POST /predict retorna todas as features", list(body.get("features", {})) == FEATURES)


def test_pipeline() -> None:

    #POST roda até a camada escolhida
    for layer in ["bronze", "silver", "gold"]:

        response = call("POST", "/pipeline/", params={"layer": layer})
        check(f"POST /pipeline layer={layer} retorna 200", response.status_code == 200)

    response = call("POST", "/pipeline/", params={"layer": "inexistente"})
    check("POST /pipeline com layer inválida retorna 422", response.status_code == 422)

    #PATCH executa o pipeline completo (faz request externo e sobrescreve os dados)
    response = call("PATCH", "/pipeline/")
    check("PATCH /pipeline retorna 200", response.status_code == 200)


def test_not_found() -> None:

    response = call("GET", "/rota-que-nao-existe/")
    check("rota inexistente retorna 404", response.status_code == 404)


def main() -> None:

    check("API_KEY definida no ambiente", API_KEY is not None)

    test_auth()
    test_health()
    test_predict()
    test_pipeline()
    test_not_found()

    print("Todos os testes passaram")


if __name__ == "__main__":

    main()
