"""RF04 — listagem com filtros, paginação e ordenação."""
import pytest

from tests.dados import CPF_1, CPF_2, CPF_3, VIAGENS, campos_com_erro, criar_viagem, dia, mudar_status

xfail = pytest.mark.xfail
DEF14 = xfail(reason="DEF-14: filtro por placa não normaliza a placa informada")
DEF15 = xfail(reason="DEF-15: total_paginas usa divisão inteira e ignora a última página incompleta")


def _criar_n(client, n):
    """n viagens do mesmo motorista em datas distintas (não há conflito de RN10)."""
    return [criar_viagem(client, data_partida=dia(i)) for i in range(n)]


def test_lista_vazia(client):
    assert client.get(VIAGENS).json() == {"itens": [], "pagina": 1, "tamanho": 10, "total_itens": 0, "total_paginas": 0}


def test_ordenacao_por_data_de_partida_e_depois_por_id(client):
    a = criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(3))
    b = criar_viagem(client, motorista_cpf=CPF_1, data_partida=dia(1))
    c = criar_viagem(client, motorista_cpf=CPF_2, data_partida=dia(2))
    d = criar_viagem(client, motorista_cpf=CPF_3, data_partida=dia(1))  # empata com b
    ids = [v["id"] for v in client.get(VIAGENS).json()["itens"]]
    assert ids == [b["id"], d["id"], c["id"], a["id"]]


def test_filtro_por_status(client):
    v1, v2, _ = _criar_n(client, 3)
    mudar_status(client, v1["id"], "CANCELADA")
    mudar_status(client, v2["id"], "EM_TRANSITO")
    corpo = client.get(VIAGENS, params={"status": "CANCELADA"}).json()
    assert [v["id"] for v in corpo["itens"]] == [v1["id"]]
    assert corpo["total_itens"] == 1


def test_filtro_por_status_inexistente_retorna_422(client):
    r = client.get(VIAGENS, params={"status": "PERDIDA"})
    assert r.status_code == 422
    assert campos_com_erro(r) == {"status"}


@pytest.mark.parametrize(
    "filtro",
    ["ABC1234", pytest.param("ABC-1234", marks=DEF14), pytest.param("  ABC1234 ", marks=DEF14)],
    ids=["normalizada", "com-hifen", "com-espacos"],
)
def test_filtro_por_placa(client, filtro):
    alvo = criar_viagem(client, placa="ABC1234", data_partida=dia(1))
    criar_viagem(client, placa="XYZ9876", data_partida=dia(2))
    corpo = client.get(VIAGENS, params={"placa": filtro}).json()
    assert [v["id"] for v in corpo["itens"]] == [alvo["id"]]


def test_filtros_combinados_status_e_placa(client):
    alvo = criar_viagem(client, placa="ABC1234", data_partida=dia(1))
    outra = criar_viagem(client, placa="ABC1234", data_partida=dia(2))
    criar_viagem(client, placa="XYZ9876", data_partida=dia(3))
    mudar_status(client, outra["id"], "CANCELADA")
    corpo = client.get(VIAGENS, params={"placa": "ABC1234", "status": "AGENDADA"}).json()
    assert [v["id"] for v in corpo["itens"]] == [alvo["id"]]


@pytest.mark.parametrize(
    "n, tamanho, paginas",
    [
        (10, 10, 1),
        (20, 10, 2),
        (3, 1, 3),
        pytest.param(1, 10, 1, marks=DEF15),
        pytest.param(11, 10, 2, marks=DEF15),
        pytest.param(23, 10, 3, marks=DEF15),
    ],
    ids=["10-em-10", "20-em-10", "3-em-1", "1-em-10", "11-em-10", "23-em-10"],
)
def test_total_de_paginas(client, n, tamanho, paginas):
    _criar_n(client, n)
    corpo = client.get(VIAGENS, params={"tamanho": tamanho}).json()
    assert corpo["total_itens"] == n
    assert corpo["total_paginas"] == paginas


def test_paginacao_devolve_a_fatia_correta(client):
    criadas = _criar_n(client, 23)
    p3 = client.get(VIAGENS, params={"pagina": 3, "tamanho": 10}).json()
    assert [v["id"] for v in p3["itens"]] == [v["id"] for v in criadas[20:23]]
    assert (p3["pagina"], p3["tamanho"], p3["total_itens"]) == (3, 10, 23)


def test_pagina_alem_da_ultima_retorna_lista_vazia(client):
    _criar_n(client, 2)
    corpo = client.get(VIAGENS, params={"pagina": 5}).json()
    assert corpo["itens"] == []
    assert corpo["total_itens"] == 2


@pytest.mark.parametrize("tamanho", [1, 50])
def test_tamanho_nos_limites_e_aceito(client, tamanho):
    assert client.get(VIAGENS, params={"tamanho": tamanho}).status_code == 200


@pytest.mark.parametrize("params, campo", [({"tamanho": 0}, "tamanho"), ({"tamanho": 51}, "tamanho"),
                                           ({"pagina": 0}, "pagina"), ({"pagina": "a"}, "pagina")])
def test_parametros_de_paginacao_invalidos_retornam_422(client, params, campo):
    r = client.get(VIAGENS, params=params)
    assert r.status_code == 422
    assert campos_com_erro(r) == {campo}
