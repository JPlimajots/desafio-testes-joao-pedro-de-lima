"""Dados de teste e fábricas de payload.

Os payloads padrão são escolhidos para NÃO acionar nenhum defeito conhecido
(sem carga perigosa, abaixo de 1.000 km, sem BITREM, peso abaixo do máximo,
placa já em maiúsculas, data no meio da janela). Assim, um teste sem `xfail`
passa na versão atual e na versão corrigida.
"""
from datetime import date, datetime, timedelta, timezone

# 12h00 em America/Recife (UTC-3). Nesse horário a data em UTC e em Recife é a
# mesma, então só os testes de fuso (RN08) exercitam a diferença entre elas.
AGORA_PADRAO = datetime(2026, 3, 10, 15, 0, tzinfo=timezone.utc)
HOJE = date(2026, 3, 10)

# CPFs fictícios com dígitos verificadores válidos (algoritmo da Receita Federal).
CPF_1 = "529.982.247-25"
CPF_2 = "111.444.777-35"
CPF_3 = "123.456.700-88"
CPF_4 = "123.456.707-54"

COTACAO = "/api/v1/cotacoes"
VIAGENS = "/api/v1/viagens"


def dia(offset: int) -> str:
    """Data ISO relativa ao HOJE fixo da suíte."""
    return (HOJE + timedelta(days=offset)).isoformat()


def cotacao(**sobrescritas) -> dict:
    base = {"tipo_veiculo": "TRUCK", "distancia_km": 100, "peso_carga_kg": 8000}
    base.update(sobrescritas)
    return base


def viagem(**sobrescritas) -> dict:
    base = {
        "tipo_veiculo": "TRUCK",
        "distancia_km": 100,
        "peso_carga_kg": 8000,
        "placa": "ABC1234",
        "motorista_nome": "Maria Teste",
        "motorista_cpf": CPF_1,
        "origem": "Recife",
        "destino": "Caruaru",
        "data_partida": dia(5),
    }
    base.update(sobrescritas)
    return base


def sem(payload: dict, campo: str) -> dict:
    """Cópia do payload sem um campo (para testar obrigatoriedade)."""
    return {k: v for k, v in payload.items() if k != campo}


def criar_viagem(client, **sobrescritas) -> dict:
    """Cria uma viagem válida e devolve o corpo. Falha cedo se o setup não funcionar."""
    r = client.post(VIAGENS, json=viagem(**sobrescritas))
    assert r.status_code == 201, f"setup falhou: {r.status_code} {r.text}"
    return r.json()


def mudar_status(client, viagem_id: int, status: str):
    return client.patch(f"{VIAGENS}/{viagem_id}/status", json={"status": status})


def campos_com_erro(resposta) -> set[str]:
    return {e["campo"] for e in resposta.json()["erros"]}
