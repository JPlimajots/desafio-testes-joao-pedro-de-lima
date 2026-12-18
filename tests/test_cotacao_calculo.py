"""RF01 / RN06 / RN07 — cálculo de frete mínimo, pedágio e total.

Todos os valores esperados foram calculados à mão a partir da especificação
(a conta está ao lado de cada caso). Nenhum valor foi copiado da resposta da API.
"""
import re

import pytest

from tests.dados import COTACAO, VIAGENS, cotacao

xfail = pytest.mark.xfail


def _cotar(client, **campos):
    r = client.post(COTACAO, json=cotacao(**campos))
    assert r.status_code == 200, r.text
    return r.json()


# --- RN06 itens 1, 3 e 5: frete base (sem adicional e sem desconto) -------------
# Partição de equivalência: um caso por tipo de veículo.
@pytest.mark.parametrize(
    "tipo, distancia, peso, frete",
    [
        ("VUC", 100, 1000, "290.00"),       # 2,10 x 100 + 80,00
        ("TOCO", 250, 5000, "820.00"),      # 2,80 x 250 + 120,00
        ("TRUCK", 100, 8000, "530.00"),     # 3,50 x 100 + 180,00
        ("CARRETA", 10.5, 20000, "311.45"),  # 4,90 x 10,5 = 51,45 + 260,00
        ("BITREM", 100, 40000, "960.00"),   # 6,20 x 100 + 340,00
    ],
    ids=["VUC", "TOCO", "TRUCK", "CARRETA-decimal", "BITREM"],
)
def test_frete_base_por_tipo_de_veiculo(client, tipo, distancia, peso, frete):
    corpo = _cotar(client, tipo_veiculo=tipo, distancia_km=distancia, peso_carga_kg=peso)
    assert corpo["frete_minimo"] == frete
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == frete


# --- RN06 item 4: desconto de 10% a partir de 1.000 km (valor-limite) -----------
@pytest.mark.parametrize(
    "distancia, frete",
    [
        (999.9, "2179.79"),   # 2,10 x 999,9 = 2.099,79 + 80 = 2.179,79 (sem desconto)
        pytest.param(1000, "1962.00", marks=xfail(reason="DEF-02: desconto não aplicado em exatamente 1.000 km")),
        # (2,10 x 1.000 + 80) x 0,9 = 2.180 x 0,9 = 1.962,00
        (1000.1, "1962.19"),  # (2.100,21 + 80) x 0,9 = 1.962,189 -> 1.962,19
        (3000, "5742.00"),    # (6.300 + 80) x 0,9 = 5.742,00
    ],
    ids=["999.9km-sem-desconto", "1000km-com-desconto", "1000.1km", "3000km"],
)
def test_desconto_longa_distancia_vuc(client, distancia, frete):
    corpo = _cotar(client, tipo_veiculo="VUC", distancia_km=distancia, peso_carga_kg=1000)
    assert corpo["frete_minimo"] == frete


# --- RN06 item 2: adicional de 20% só sobre o componente de distância -----------
@pytest.mark.xfail(reason="DEF-01: adicional de carga perigosa aplicado sobre carga e descarga")
@pytest.mark.parametrize(
    "tipo, distancia, peso, frete",
    [
        ("VUC", 100, 1000, "332.00"),       # 2,10 x 100 x 1,2 = 252 + 80
        ("CARRETA", 100, 10000, "848.00"),  # 4,90 x 100 x 1,2 = 588 + 260
        ("VUC", 2000, 1000, "4608.00"),     # (4.200 x 1,2 + 80) x 0,9 = 5.120 x 0,9
    ],
    ids=["VUC-100km", "CARRETA-100km", "VUC-2000km-com-desconto"],
)
def test_adicional_carga_perigosa_incide_so_na_distancia(client, tipo, distancia, peso, frete):
    corpo = _cotar(client, tipo_veiculo=tipo, distancia_km=distancia, peso_carga_kg=peso, carga_perigosa=True)
    assert corpo["frete_minimo"] == frete


# --- RN06 item 5: arredondamento "meio para cima" sem arredondar intermediários --
@pytest.mark.xfail(reason="DEF-03: arredondamento com float não segue 'meio para cima'")
@pytest.mark.parametrize(
    "distancia, frete",
    [
        (1007.5, "1976.18"),  # (2,10 x 1.007,5 + 80) x 0,9 = 2.195,75 x 0,9 = 1.976,175 -> 1.976,18
        (1012.5, "1985.63"),  # (2.126,25 + 80) x 0,9 = 1.985,625 -> 1.985,63
    ],
    ids=["1007.5km", "1012.5km"],
)
def test_arredondamento_meio_para_cima(client, distancia, frete):
    corpo = _cotar(client, tipo_veiculo="VUC", distancia_km=distancia, peso_carga_kg=1000)
    assert corpo["frete_minimo"] == frete


# --- RN07: pedágio = 7,40 x eixos x praças ------------------------------------
@pytest.mark.parametrize(
    "tipo, peso, pracas, pedagio",
    [
        ("VUC", 1000, 3, "44.40"),        # 7,40 x 2 x 3
        ("TOCO", 1000, 1, "14.80"),       # 7,40 x 2 x 1
        ("TRUCK", 8000, 0, "0.00"),       # limite inferior de praças
        ("TRUCK", 8000, 2, "44.40"),      # 7,40 x 3 x 2
        ("CARRETA", 20000, 50, "1850.00"),  # limite superior: 7,40 x 5 x 50
        pytest.param("BITREM", 40000, 1, "51.80",
                     marks=xfail(reason="DEF-04: pedágio do BITREM calculado com 6 eixos em vez de 7")),
        pytest.param("BITREM", 40000, 10, "518.00",
                     marks=xfail(reason="DEF-04: pedágio do BITREM calculado com 6 eixos em vez de 7")),
    ],
    ids=["VUC-3", "TOCO-1", "TRUCK-0", "TRUCK-2", "CARRETA-50", "BITREM-1", "BITREM-10"],
)
def test_pedagio_por_eixos_e_pracas(client, tipo, peso, pracas, pedagio):
    corpo = _cotar(client, tipo_veiculo=tipo, peso_carga_kg=peso, pracas_pedagio=pracas)
    assert corpo["pedagio"] == pedagio


def test_valor_total_e_frete_mais_pedagio(client):
    # Frete: 4,90 x 500 + 260 = 2.710,00 | Pedágio: 7,40 x 5 x 10 = 370,00 | Total: 3.080,00
    corpo = _cotar(client, tipo_veiculo="CARRETA", distancia_km=500, peso_carga_kg=20000, pracas_pedagio=10)
    assert (corpo["frete_minimo"], corpo["pedagio"], corpo["valor_total"]) == ("2710.00", "370.00", "3080.00")


# --- RF01: contrato da resposta ------------------------------------------------
def test_resposta_da_cotacao_ecoa_entrada_e_aplica_padroes(client):
    corpo = _cotar(client, tipo_veiculo="TOCO", distancia_km=250, peso_carga_kg=5000)
    assert corpo["tipo_veiculo"] == "TOCO"
    assert corpo["distancia_km"] == 250
    assert corpo["carga_perigosa"] is False  # padrão
    assert corpo["pracas_pedagio"] == 0      # padrão
    assert set(corpo) == {"tipo_veiculo", "distancia_km", "carga_perigosa", "pracas_pedagio",
                          "frete_minimo", "pedagio", "valor_total"}


def test_valores_monetarios_sao_strings_com_duas_casas(client):
    corpo = _cotar(client, tipo_veiculo="CARRETA", distancia_km=10.5, peso_carga_kg=20000, pracas_pedagio=1)
    for campo in ("frete_minimo", "pedagio", "valor_total"):
        assert isinstance(corpo[campo], str)
        assert re.fullmatch(r"\d+\.\d{2}", corpo[campo]), corpo[campo]


def test_cotacao_nao_cria_viagem(client):
    _cotar(client)
    assert client.get(VIAGENS).json()["total_itens"] == 0
