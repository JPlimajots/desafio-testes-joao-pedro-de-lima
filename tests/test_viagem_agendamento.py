"""RF02 / RF03 — agendamento e consulta de viagem (contrato e normalização)."""
import pytest

from tests.dados import (AGORA_PADRAO, COTACAO, CPF_1, CPF_2, VIAGENS, campos_com_erro,
                         criar_viagem, dia, sem, viagem)

CAMPOS_OBRIGATORIOS = ["tipo_veiculo", "distancia_km", "peso_carga_kg", "placa", "motorista_nome",
                       "motorista_cpf", "origem", "destino", "data_partida"]


def test_agendamento_valido_retorna_201_com_a_viagem(client):
    r = client.post(VIAGENS, json=viagem(placa="ABC-1234", motorista_cpf="529.982.247-25", pracas_pedagio=2))
    assert r.status_code == 201
    v = r.json()
    assert isinstance(v["id"], int)
    assert v["status"] == "AGENDADA"
    assert v["placa"] == "ABC1234"            # RN01: armazenada normalizada
    assert v["motorista_cpf"] == "52998224725"  # RN02: só os 11 dígitos
    assert v["motorista_mopp"] is False       # padrão
    assert v["carga_perigosa"] is False       # padrão
    assert v["data_partida"] == dia(5)
    assert (v["tipo_veiculo"], v["distancia_km"], v["peso_carga_kg"]) == ("TRUCK", 100, 8000)
    assert (v["origem"], v["destino"]) == ("Recife", "Caruaru")
    # 3,50 x 100 + 180 = 530,00 | 7,40 x 3 x 2 = 44,40
    assert (v["frete_minimo"], v["pedagio"], v["valor_total"]) == ("530.00", "44.40", "574.40")
    assert "criada_em" in v


def test_criada_em_usa_o_relogio_do_sistema(client):
    v = criar_viagem(client)
    assert v["criada_em"].startswith(AGORA_PADRAO.date().isoformat())


def test_ids_sao_sequenciais(client):
    a = criar_viagem(client, motorista_cpf=CPF_1)
    b = criar_viagem(client, motorista_cpf=CPF_2)
    assert b["id"] == a["id"] + 1


def test_valores_do_agendamento_iguais_aos_da_cotacao(client):
    entrada = {"tipo_veiculo": "CARRETA", "distancia_km": 500, "peso_carga_kg": 20000, "pracas_pedagio": 10}
    cot = client.post(COTACAO, json=entrada).json()
    v = criar_viagem(client, **entrada)
    for campo in ("frete_minimo", "pedagio", "valor_total"):
        assert v[campo] == cot[campo]
    assert v["valor_total"] == "3080.00"  # 2.710,00 + 370,00, calculado à mão


@pytest.mark.parametrize("campo", CAMPOS_OBRIGATORIOS)
def test_campo_obrigatorio_ausente_retorna_422(client, campo):
    r = client.post(VIAGENS, json=sem(viagem(), campo))
    assert r.status_code == 422
    assert campo in campos_com_erro(r)


def test_agendamento_invalido_nao_cria_viagem(client):
    client.post(VIAGENS, json=viagem(placa="INVALIDA"))
    assert client.get(VIAGENS).json()["total_itens"] == 0


def test_consultar_viagem_existente(client):
    criada = criar_viagem(client)
    r = client.get(f"{VIAGENS}/{criada['id']}")
    assert r.status_code == 200
    assert r.json() == criada


@pytest.mark.parametrize("viagem_id", [1, 999])
def test_consultar_viagem_inexistente_retorna_404(client, viagem_id):
    assert client.get(f"{VIAGENS}/{viagem_id}").status_code == 404
