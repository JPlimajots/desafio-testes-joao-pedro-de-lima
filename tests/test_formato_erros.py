"""Seção 2 (formato padrão de erro) e RF06 (rotas de apoio)."""
import pytest

from tests.dados import COTACAO, VIAGENS, cotacao, criar_viagem, dia, mudar_status, viagem

DEF17 = pytest.mark.xfail(reason="DEF-17: resposta 404 fora do formato padrão {'erros': [...]}")


def _formato_padrao(corpo) -> bool:
    return (
        isinstance(corpo, dict) and set(corpo) == {"erros"}
        and isinstance(corpo["erros"], list) and len(corpo["erros"]) >= 1
        and all(set(e) == {"campo", "mensagem"} and isinstance(e["campo"], str) and isinstance(e["mensagem"], str)
                for e in corpo["erros"])
    )


def test_422_de_regra_de_negocio_segue_formato_padrao(client):
    assert _formato_padrao(client.post(COTACAO, json=cotacao(peso_carga_kg=0)).json())


def test_422_de_tipo_incompativel_segue_formato_padrao(client):
    assert _formato_padrao(client.post(COTACAO, json=cotacao(distancia_km="x")).json())


def test_409_de_transicao_segue_formato_padrao(client):
    v = criar_viagem(client)
    r = mudar_status(client, v["id"], "ENTREGUE")
    assert r.status_code == 409 and _formato_padrao(r.json())


def test_409_de_conflito_de_motorista_segue_formato_padrao(client):
    criar_viagem(client, data_partida=dia(5))
    r = client.post(VIAGENS, json=viagem(placa="XYZ9876", data_partida=dia(5)))
    assert r.status_code == 409 and _formato_padrao(r.json())


@DEF17
def test_404_na_consulta_segue_formato_padrao(client):
    r = client.get(f"{VIAGENS}/999")
    assert r.status_code == 404 and _formato_padrao(r.json())


@DEF17
def test_404_na_alteracao_de_status_segue_formato_padrao(client):
    r = mudar_status(client, 999, "EM_TRANSITO")
    assert r.status_code == 404 and _formato_padrao(r.json())


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert isinstance(r.json()["versao"], str) and r.json()["versao"]


def test_reset_retorna_204_e_apaga_viagens(client):
    criar_viagem(client)
    r = client.post("/api/v1/_teste/reset")
    assert r.status_code == 204
    assert client.get(VIAGENS).json()["total_itens"] == 0

