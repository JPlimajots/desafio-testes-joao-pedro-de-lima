"""Fixtures compartilhadas da suíte.

- `relogio_fixo`: congela `app.relogio.agora_utc` num instante conhecido, para que
  nenhum teste dependa do dia em que é executado (RN08, `criada_em`).
- `client`: cliente HTTP em processo, com o repositório vazio antes e depois de
  cada teste (isolamento: nenhum teste depende de outro ou da ordem de execução).
"""
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app import relogio, repositorio
from app.main import app

from tests.dados import AGORA_PADRAO


@pytest.fixture
def relogio_fixo(monkeypatch):
    """Fixa o relógio em AGORA_PADRAO e devolve uma função para mudar o instante.

    Uso: `relogio_fixo(datetime(2026, 3, 11, 1, 0, tzinfo=timezone.utc))`.
    """
    def fixar(instante: datetime) -> None:
        assert instante.tzinfo is not None, "use um datetime com fuso"
        monkeypatch.setattr(relogio, "agora_utc", lambda: instante.astimezone(timezone.utc))

    fixar(AGORA_PADRAO)
    return fixar


@pytest.fixture
def client(relogio_fixo):
    """Cliente isolado. `raise_server_exceptions=False` faz um erro 500 aparecer como
    status HTTP (e não como exceção no teste), igual ao que um cliente real veria."""
    repositorio.limpar()
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    repositorio.limpar()
