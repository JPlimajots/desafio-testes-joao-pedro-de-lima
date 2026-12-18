"""RF05 / RN09 — ciclo de vida da viagem (teste de transição de estados).

    AGENDADA ──► EM_TRANSITO ──► ENTREGUE
        └──────► CANCELADA

Cobre as 3 transições válidas (todas as arestas) e as 13 inválidas (todos os
pares restantes da tabela estado x evento, incluindo "para o mesmo status").
"""
import pytest

from tests.dados import VIAGENS, campos_com_erro, criar_viagem, mudar_status

STATUS = ["AGENDADA", "EM_TRANSITO", "ENTREGUE", "CANCELADA"]
CAMINHO_ATE = {
    "AGENDADA": [],
    "EM_TRANSITO": ["EM_TRANSITO"],
    "ENTREGUE": ["EM_TRANSITO", "ENTREGUE"],
    "CANCELADA": ["CANCELADA"],
}
VALIDAS = {("AGENDADA", "EM_TRANSITO"), ("EM_TRANSITO", "ENTREGUE"), ("AGENDADA", "CANCELADA")}
DEF12 = pytest.mark.xfail(reason="DEF-12: viagem EM_TRANSITO pode ser cancelada")
DEF16 = pytest.mark.xfail(reason="DEF-16: status inexistente no PATCH causa erro 500 em vez de 422")


def _viagem_no_status(client, status):
    v = criar_viagem(client)
    for passo in CAMINHO_ATE[status]:
        assert mudar_status(client, v["id"], passo).status_code == 200
    return v["id"]


@pytest.mark.parametrize("atual, novo", sorted(VALIDAS), ids=lambda s: s)
def test_transicao_permitida_retorna_200(client, atual, novo):
    vid = _viagem_no_status(client, atual)
    r = mudar_status(client, vid, novo)
    assert r.status_code == 200
    assert r.json()["status"] == novo
    assert client.get(f"{VIAGENS}/{vid}").json()["status"] == novo


INVALIDAS = [
    pytest.param(a, n, marks=DEF12, id=f"{a}->{n}") if (a, n) == ("EM_TRANSITO", "CANCELADA")
    else pytest.param(a, n, id=f"{a}->{n}")
    for a in STATUS for n in STATUS if (a, n) not in VALIDAS
]


@pytest.mark.parametrize("atual, novo", INVALIDAS)
def test_transicao_nao_permitida_retorna_409_e_mantem_status(client, atual, novo):
    vid = _viagem_no_status(client, atual)
    r = mudar_status(client, vid, novo)
    assert r.status_code == 409
    assert campos_com_erro(r) == {"status"}
    assert client.get(f"{VIAGENS}/{vid}").json()["status"] == atual


def test_alterar_status_de_viagem_inexistente_retorna_404(client):
    assert mudar_status(client, 999, "EM_TRANSITO").status_code == 404


@pytest.mark.parametrize("status", [pytest.param("XPTO", marks=DEF16),
                                    pytest.param("em_transito", marks=DEF16),
                                    pytest.param("", marks=DEF16)])
def test_status_inexistente_retorna_422(client, status):
    vid = _viagem_no_status(client, "AGENDADA")
    r = mudar_status(client, vid, status)
    assert r.status_code == 422
    assert campos_com_erro(r) == {"status"}


def test_corpo_sem_status_retorna_422(client):
    vid = _viagem_no_status(client, "AGENDADA")
    r = client.patch(f"{VIAGENS}/{vid}/status", json={})
    assert r.status_code == 422
    assert "status" in campos_com_erro(r)
