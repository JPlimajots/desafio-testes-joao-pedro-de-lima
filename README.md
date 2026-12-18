# Desafio de Engenharia de Testes — RotaCerta API v1.3

Avaliação de qualidade da versão 1.3 da RotaCerta (API de cotação de frete e agendamento de viagens de carga). O código do sistema em `app/` e os testes de `revisao_ia/` estão exatamente como foram recebidos: o trabalho é testar, não corrigir.

**Resultado em uma linha:** 17 defeitos reproduzidos (1 crítico, 9 altos), suíte com 235 testes (196 passam e 39 `xfail` documentam os defeitos), cobertura de 99% do pacote `app`. Recomendação: **não liberar** a 1.3 como está (ver [relatório final](entrega/06_relatorio_final.md)).

## Como executar a suíte localmente

Requisitos: Python 3.11 ou superior e Git.

```bash
# 1. Clonar e entrar na pasta
git clone <url-deste-repositorio>
cd desafio-testes-<nome>

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
source .venv/bin/activate            # Windows (cmd): .venv\Scripts\activate

# 3. Instalar as dependências (versões fixadas)
pip install -r requirements.txt

# 4. Rodar a suíte principal (não precisa de servidor)
pytest
```

Resultado esperado na versão 1.3: **`196 passed, 39 xfailed`**, sem falhas nem erros. Cada `xfailed` cita o defeito que encontrou (`DEF-NN`), listado no resumo ao final da execução.

Outros comandos úteis:

| Objetivo | Comando |
|---|---|
| Cobertura do pacote `app` no terminal | `pytest --cov=app --cov-report=term-missing` |
| Relatório HTML de cobertura (`htmlcov/index.html`) | `pytest --cov=app --cov-report=html` |
| Só os testes de uma regra | `pytest tests/test_status.py` ou `pytest -k carga_perigosa` |
| Ver a falha real de um defeito (ignora o `xfail`) | `pytest -k mopp_omitido --runxfail` |
| Testes originais gerados por IA (T6, fora da suíte principal) | `pytest revisao_ia -v` |
| Subir a API para testes manuais | `uvicorn app.main:app --reload` → http://127.0.0.1:8000/docs |

### Como ler o resultado
- **passed**: a regra está implementada conforme a especificação.
- **xfailed**: o teste verifica o comportamento especificado e falha porque encontrou um defeito conhecido. O `pytest.ini` usa `xfail_strict = true`: quando o defeito for corrigido, o teste passa a dar `XPASS(strict)` e a suíte falha, avisando que o marcador deve ser removido.
- Os testes não dependem da data de execução: o relógio (`app.relogio.agora_utc`) é fixado por fixture em 10/03/2026 12h00 de Recife.

## Integração contínua

O workflow [`.github/workflows/testes.yml`](.github/workflows/testes.yml) roda a cada push e pull request (e manualmente), em Python 3.11 e 3.13:
1. instala as dependências de `requirements.txt`;
2. executa `pytest` com cobertura do pacote `app` e relatório JUnit;
3. publica no resumo do job o resultado, a tabela de cobertura e a contagem de `xfail` por defeito;
4. guarda como artefato o log completo, o JUnit (`relatorio-testes.xml`), o `coverage.xml` e o HTML de cobertura.

## Organização do repositório

```
README.md                            este arquivo
.github/workflows/testes.yml         pipeline de CI (T7)
app/                                 sistema sob teste (inalterado)
revisao_ia/                          testes gerados por IA (inalterado)
tests/                               suíte automatizada (T4)
  conftest.py                        fixtures: relógio fixo e cliente isolado
  dados.py                           payloads padrão, CPFs de teste e helpers
  test_*.py                          um arquivo por grupo de regras
entrega/
  01_analise_especificacao.md        T1 lacunas, perguntas e premissas
  02_plano_de_testes.md              T2 estratégia, riscos e critérios
  03_casos_de_teste.md / .csv        T3 casos e matriz de rastreabilidade
  04_defeitos.md                     T5 relatórios DEF-01 a DEF-17
  05_revisao_testes_ia.md            T6 revisão do arquivo de testes gerado por IA
  06_relatorio_final.md              T8 relatório para o gerente de produto
  07_uso_de_ia.md                    T8 declaração de uso de IA
```

| Arquivo de teste | Regras |
|---|---|
| `test_cotacao_calculo.py` | RN06, RN07 |
| `test_cotacao_validacao.py` | RF01, RN04, RN05 |
| `test_viagem_agendamento.py` | RF02, RF03 |
| `test_viagem_validacao.py` | RN01, RN02, RN03, RN11 |
| `test_viagem_datas.py` | RN08 |
| `test_disponibilidade.py` | RN10 |
| `test_status.py` | RF05, RN09 |
| `test_listagem.py` | RF04 |
| `test_formato_erros.py` | Seção 2, RF06 |
| `test_revisao_ia_corrigido.py` | Versões corrigidas da T6 |
| `test_exemplo.py` | Exemplos originais do pacote |

## Decisões principais
- **Oráculo da especificação:** todo valor esperado foi calculado à mão a partir da spec (as contas estão nos comentários), nunca copiado da resposta da API.
- **Um defeito por `xfail`:** cada teste marcado exercita um único defeito, e os testes sem marcação evitam todos os gatilhos conhecidos. Validei isso numa cópia local do sistema, corrigindo os defeitos um de cada vez: a cada correção, só os testes daquele defeito mudam de resultado.
- **Sem dependência de mensagens:** os testes verificam status, formato e o `campo` do erro, não o texto da mensagem, que a spec não define.
