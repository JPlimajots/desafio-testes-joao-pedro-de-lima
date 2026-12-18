"""RN08 — data de partida: de hoje até hoje + 90 dias, com "hoje" em America/Recife.

O relógio é fixado pela fixture `relogio_fixo` (padrão: 10/03/2026 12h00 em
Recife). Nenhum teste depende do dia real de execução.
"""
from datetime import datetime, timezone

import pytest

from tests.dados import VIAGENS, campos_com_erro, dia, viagem

xfail = pytest.mark.xfail


# --- Valor-limite da janela -----------------------------------------------------
@pytest.mark.parametrize(
    "offset",
    [0, 1, 45, 89, pytest.param(90, marks=xfail(reason="DEF-09: partida em hoje + 90 dias é rejeitada"))],
    ids=["hoje", "amanha", "meio-da-janela", "hoje+89", "hoje+90"],
)
def test_data_de_partida_dentro_da_janela_e_aceita(client, offset):
    assert client.post(VIAGENS, json=viagem(data_partida=dia(offset))).status_code == 201


@pytest.mark.parametrize("offset", [-1, -30, 91, 365], ids=["ontem", "mes-passado", "hoje+91", "ano-que-vem"])
def test_data_de_partida_fora_da_janela_retorna_422(client, offset):
    r = client.post(VIAGENS, json=viagem(data_partida=dia(offset)))
    assert r.status_code == 422
    assert campos_com_erro(r) == {"data_partida"}


@pytest.mark.parametrize("data", ["10/03/2026", "2026-02-30", "amanha", ""])
def test_data_de_partida_em_formato_invalido_retorna_422(client, data):
    r = client.post(VIAGENS, json=viagem(data_partida=data))
    assert r.status_code == 422
    assert "data_partida" in campos_com_erro(r)


# --- Fuso de referência America/Recife (UTC-3, sem horário de verão) -----------
# 10/03/2026 22h00 em Recife = 11/03/2026 01h00 em UTC: "hoje" ainda é 10/03.
NOITE_EM_RECIFE = datetime(2026, 3, 11, 1, 0, tzinfo=timezone.utc)


@pytest.mark.xfail(reason="DEF-10: 'hoje' é calculado em UTC e não em America/Recife")
def test_as_22h_em_recife_partida_hoje_e_aceita(client, relogio_fixo):
    relogio_fixo(NOITE_EM_RECIFE)
    assert client.post(VIAGENS, json=viagem(data_partida="2026-03-10")).status_code == 201


def test_as_22h_em_recife_partida_ontem_e_rejeitada(client, relogio_fixo):
    relogio_fixo(NOITE_EM_RECIFE)
    r = client.post(VIAGENS, json=viagem(data_partida="2026-03-09"))
    assert r.status_code == 422
    assert campos_com_erro(r) == {"data_partida"}


def test_as_22h_em_recife_partida_amanha_e_aceita(client, relogio_fixo):
    relogio_fixo(NOITE_EM_RECIFE)
    assert client.post(VIAGENS, json=viagem(data_partida="2026-03-11")).status_code == 201

