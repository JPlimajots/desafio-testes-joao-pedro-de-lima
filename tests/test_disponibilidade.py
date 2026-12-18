"""RN10 — um motorista (CPF) não pode ter duas viagens ATIVAS na mesma data.

Ativas = AGENDADA ou EM_TRANSITO. A checagem vem depois das validações (422 antes de 409).
"""
import pytest

from tests.dados import CPF_1, CPF_2, VIAGENS, campos_com_erro, criar_viagem, dia, mudar_status, viagem


def _segunda_viagem(client, **campos):
    return client.post(VIAGENS, json=viagem(placa="XYZ9876", **campos))


def test_mesmo_motorista_mesma_data_com_viagem_agendada_retorna_409(client):
    criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    r = _segunda_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    assert r.status_code == 409
    assert campos_com_erro(r) == {"motorista_cpf"}


def test_conflito_nao_cria_a_segunda_viagem(client):
    criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    _segunda_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    assert client.get(VIAGENS).json()["total_itens"] == 1


def test_cpf_e_comparado_normalizado(client):
    criar_viagem(client, motorista_cpf="529.982.247-25", data_partida=dia(5))
    assert _segunda_viagem(client, motorista_cpf="52998224725", data_partida=dia(5)).status_code == 409


def test_mesmo_motorista_em_outra_data_e_aceito(client):
    criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    assert _segunda_viagem(client, motorista_cpf=CPF_1, data_partida=dia(6)).status_code == 201


def test_outro_motorista_na_mesma_data_e_aceito(client):
    criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    assert _segunda_viagem(client, motorista_cpf=CPF_2, data_partida=dia(5)).status_code == 201


@pytest.mark.parametrize(
    "caminho, esperado",
    [
        pytest.param(["EM_TRANSITO"], 409,
                     marks=pytest.mark.xfail(reason="DEF-13: viagem EM_TRANSITO não é considerada ativa na RN10")),
        (["CANCELADA"], 201),
        (["EM_TRANSITO", "ENTREGUE"], 201),
    ],
    ids=["primeira-em-transito-bloqueia", "primeira-cancelada-libera", "primeira-entregue-libera"],
)
def test_status_da_primeira_viagem_define_se_ha_conflito(client, caminho, esperado):
    primeira = criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    for status in caminho:
        assert mudar_status(client, primeira["id"], status).status_code == 200
    assert _segunda_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5)).status_code == esperado


def test_validacao_tem_precedencia_sobre_conflito(client):
    # Premissa AMB-08: RN10 só é verificada depois de RN01 a RN08 e RN11.
    criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5))
    r = _segunda_viagem(client, motorista_cpf=CPF_1, data_partida=dia(5), peso_carga_kg=0)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"peso_carga_kg"}
