"""RF01 / RN04 / RN05 — validação de entrada da cotação.

Técnicas: partição de equivalência (tipos válidos x inválidos) e análise de
valor-limite (distância, peso, praças). Os testes verificam o status e o CAMPO
apontado no erro, nunca o texto da mensagem (que a especificação não define).
"""
import pytest

from tests.dados import COTACAO, campos_com_erro, cotacao, sem

xfail = pytest.mark.xfail

CARGA_MAXIMA = {"VUC": 3000, "TOCO": 6000, "TRUCK": 14000, "CARRETA": 33000, "BITREM": 45000}


def _status_e_campos(client, payload):
    r = client.post(COTACAO, json=payload)
    return r.status_code, (campos_com_erro(r) if r.status_code == 422 else set())


# --- RN04: tipo de veículo -----------------------------------------------------
@pytest.mark.parametrize("tipo", list(CARGA_MAXIMA))
def test_tipos_de_veiculo_validos_sao_aceitos(client, tipo):
    assert client.post(COTACAO, json=cotacao(tipo_veiculo=tipo, peso_carga_kg=100)).status_code == 200


@pytest.mark.parametrize("tipo", ["MOTO", "", "CAMINHAO"])
def test_tipo_de_veiculo_inexistente_retorna_422(client, tipo):
    assert _status_e_campos(client, cotacao(tipo_veiculo=tipo)) == (422, {"tipo_veiculo"})


# --- RN04: peso da carga (valor-limite em 0 e na carga máxima de cada tipo) ----
@pytest.mark.parametrize("peso", [0, -1])
def test_peso_zero_ou_negativo_retorna_422(client, peso):
    assert _status_e_campos(client, cotacao(peso_carga_kg=peso)) == (422, {"peso_carga_kg"})


def test_peso_minimo_de_1_kg_e_aceito(client):
    assert client.post(COTACAO, json=cotacao(peso_carga_kg=1)).status_code == 200


@pytest.mark.parametrize("tipo, maximo", CARGA_MAXIMA.items())
def test_peso_um_abaixo_da_carga_maxima_e_aceito(client, tipo, maximo):
    assert client.post(COTACAO, json=cotacao(tipo_veiculo=tipo, peso_carga_kg=maximo - 1)).status_code == 200


@pytest.mark.xfail(reason="DEF-05: peso igual à carga máxima do veículo é rejeitado")
@pytest.mark.parametrize("tipo, maximo", CARGA_MAXIMA.items())
def test_peso_igual_a_carga_maxima_e_aceito(client, tipo, maximo):
    assert client.post(COTACAO, json=cotacao(tipo_veiculo=tipo, peso_carga_kg=maximo)).status_code == 200


@pytest.mark.parametrize("tipo, maximo", CARGA_MAXIMA.items())
def test_peso_acima_da_carga_maxima_retorna_422(client, tipo, maximo):
    assert _status_e_campos(client, cotacao(tipo_veiculo=tipo, peso_carga_kg=maximo + 1)) == (422, {"peso_carga_kg"})


def test_peso_nao_inteiro_retorna_422(client):
    assert _status_e_campos(client, cotacao(peso_carga_kg=10.5)) == (422, {"peso_carga_kg"})


# --- RN05: distância entre 1 e 3.000 km, no máximo uma casa decimal ------------
@pytest.mark.parametrize("distancia", [1, 1.0, 10.5, 2999.9, 3000])
def test_distancia_dentro_da_faixa_e_aceita(client, distancia):
    assert client.post(COTACAO, json=cotacao(distancia_km=distancia)).status_code == 200


@pytest.mark.parametrize(
    "distancia",
    [0, 0.9, -1, 3000.1, 3001, 10.55, 1.01],
    ids=["zero", "0.9-abaixo-do-minimo", "negativa", "3000.1-acima-do-maximo", "3001", "duas-casas", "1.01-duas-casas"],
)
def test_distancia_invalida_retorna_422(client, distancia):
    assert _status_e_campos(client, cotacao(distancia_km=distancia)) == (422, {"distancia_km"})


def test_distancia_nao_numerica_retorna_422(client):
    assert _status_e_campos(client, cotacao(distancia_km="cem")) == (422, {"distancia_km"})


# --- RF01: praças de pedágio entre 0 e 50 ------------------------------------
@pytest.mark.parametrize("pracas", [0, 1, 49, 50])
def test_pracas_dentro_da_faixa_sao_aceitas(client, pracas):
    assert client.post(COTACAO, json=cotacao(pracas_pedagio=pracas)).status_code == 200


@pytest.mark.parametrize("pracas", [-1, 51])
def test_pracas_fora_da_faixa_retornam_422(client, pracas):
    assert _status_e_campos(client, cotacao(pracas_pedagio=pracas)) == (422, {"pracas_pedagio"})


# --- RF01: campos obrigatórios e várias violações ------------------------------
@pytest.mark.parametrize("campo", ["tipo_veiculo", "distancia_km", "peso_carga_kg"])
def test_campo_obrigatorio_ausente_retorna_422(client, campo):
    status, campos = _status_e_campos(client, sem(cotacao(), campo))
    assert status == 422
    assert campo in campos


def test_uma_entrada_de_erro_por_campo_invalido(client):
    payload = cotacao(distancia_km=0, peso_carga_kg=0, pracas_pedagio=51)
    assert _status_e_campos(client, payload) == (422, {"distancia_km", "peso_carga_kg", "pracas_pedagio"})


def test_cotacao_com_carga_perigosa_nao_exige_mopp(client):
    # Premissa AMB-06: RN11 vale só para o agendamento (a cotação não tem motorista).
    assert client.post(COTACAO, json=cotacao(carga_perigosa=True)).status_code == 200
