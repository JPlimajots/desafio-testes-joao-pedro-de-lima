"""Versões corrigidas dos testes de `revisao_ia/test_gerado_por_ia.py` (tarefa T6).

O arquivo original não foi alterado. Cada teste aqui corresponde a um teste de
lá (mesmo nome com sufixo `_corrigido`); a análise está em entrega/05_revisao_testes_ia.md.
Correções gerais: fixture `client` isolada (sem estado global), relógio fixo,
CPFs válidos de verdade, oráculo calculado pela especificação e asserções
que checam status E conteúdo.
"""
import pytest

from tests.dados import COTACAO, VIAGENS, campos_com_erro, criar_viagem, dia, mudar_status, viagem

CARRETA_500 = {"tipo_veiculo": "CARRETA", "distancia_km": 500, "peso_carga_kg": 20000}


@pytest.mark.xfail(reason="DEF-01: adicional de carga perigosa aplicado sobre carga e descarga")
def test_frete_carreta_carga_perigosa_corrigido(client):
    r = client.post(COTACAO, json={"tipo_veiculo": "CARRETA", "distancia_km": 100,
                                   "peso_carga_kg": 10000, "carga_perigosa": True})
    assert r.status_code == 200
    # RN06: 4,90 x 100 = 490 x 1,2 = 588 + 260 = 848,00 (o teste original esperava 900,00)
    assert r.json()["frete_minimo"] == "848.00"


def test_criar_viagem_corrigido(client):
    r = client.post(VIAGENS, json=viagem(**CARRETA_500))
    assert r.status_code == 201
    corpo = r.json()
    assert corpo["status"] == "AGENDADA"
    assert corpo["frete_minimo"] == "2710.00"  # 4,90 x 500 + 260


def test_listar_viagens_retorna_a_viagem_criada_corrigido(client):
    criada = criar_viagem(client)
    corpo = client.get(VIAGENS).json()
    assert corpo["total_itens"] == 1
    assert [v["id"] for v in corpo["itens"]] == [criada["id"]]


@pytest.mark.xfail(reason="DEF-12: viagem EM_TRANSITO pode ser cancelada")
def test_cancelar_viagem_em_transito_corrigido(client):
    v = criar_viagem(client)
    assert mudar_status(client, v["id"], "EM_TRANSITO").status_code == 200
    r = mudar_status(client, v["id"], "CANCELADA")
    assert r.status_code == 409  # RN09: só AGENDADA pode ser cancelada
    assert client.get(f"{VIAGENS}/{v['id']}").json()["status"] == "EM_TRANSITO"


@pytest.mark.parametrize("placa", ["ABC1234", "ABC1D23", pytest.param(
    "abc1d23", marks=pytest.mark.xfail(reason="DEF-06: placa com letras minúsculas é rejeitada (normalização não converte para maiúsculas)"))])
def test_placas_validas_corrigido(client, placa):
    assert client.post(VIAGENS, json=viagem(placa=placa)).status_code == 201


def test_placa_invalida_corrigido(client):
    r = client.post(VIAGENS, json=viagem(placa="AB12345"))
    assert r.status_code == 422
    assert campos_com_erro(r) == {"placa"}


def test_cpf_valido_e_aceito_corrigido(client):
    r = client.post(VIAGENS, json=viagem(motorista_cpf="529.982.247-25"))
    assert r.status_code == 201
    assert r.json()["motorista_cpf"] == "52998224725"


def test_cpf_com_digito_errado_e_rejeitado_corrigido(client):
    r = client.post(VIAGENS, json=viagem(motorista_cpf="123.456.789-00"))
    assert r.status_code == 422
    assert campos_com_erro(r) == {"motorista_cpf"}


def test_peso_acima_do_maximo_carreta_corrigido(client):
    r = client.post(VIAGENS, json=viagem(**{**CARRETA_500, "peso_carga_kg": 33001}, data_partida=dia(10)))
    assert r.status_code == 422
    assert campos_com_erro(r) == {"peso_carga_kg"}


def test_tipo_veiculo_invalido_corrigido(client):
    r = client.post(COTACAO, json={"tipo_veiculo": "CAMINHONETE", "distancia_km": 10, "peso_carga_kg": 100})
    assert r.status_code == 422
    assert campos_com_erro(r) == {"tipo_veiculo"}
