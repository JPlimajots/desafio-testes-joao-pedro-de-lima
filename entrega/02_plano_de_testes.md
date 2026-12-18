# T2 — Plano de testes — RotaCerta v1.3

**Objetivo:** dar ao time e ao gerente de produto evidência objetiva para decidir a liberação da versão 1.3, priorizando as regras cujo erro custa mais caro: valores financeiros, segurança (carga perigosa) e integridade do agendamento.

## 1. Objetivo e escopo

### 1.1 Dentro do escopo
- Todos os requisitos funcionais RF01 a RF06 e regras RN01 a RN11 da especificação v1.3.
- Contrato da API: status HTTP, formato padrão de erro (seção 2), formato dos valores monetários e datas.
- Comportamento dependente de data e fuso (RN08 com `America/Recife`), usando relógio simulado.
- Revisão dos testes gerados por IA (`revisao_ia/`) e integração contínua.

### 1.2 Fora do escopo (e por quê)
| Item | Motivo |
|---|---|
| Desempenho e carga | Armazenamento em memória e processo único: resultados não representariam produção; sem requisito não funcional na spec. |
| Concorrência (agendamentos simultâneos do mesmo motorista) | Relevante para RN10, mas exige servidor real e ferramenta de carga; fica como risco remanescente. |
| Segurança (autenticação, injeção) | A spec não define autenticação; a API não persiste em banco. |
| Persistência e reinício | A spec declara que os dados são apagados ao reiniciar. |
| Documentação OpenAPI gerada | Não faz parte da especificação de requisitos. |
| Correção do código | Proibido pelas regras: o objetivo é testar. |

## 2. Análise de riscos

Probabilidade estimada pela complexidade da regra e por sinais no código (por exemplo, uso de `float` em dinheiro, tabelas duplicadas em `config.py`). Impacto pela consequência para o cliente. Prioridade = probabilidade × impacto (1 a 9).

| # | Risco | Regras | Prob. | Impacto | Prioridade | Como será tratado |
|---|---|---|---|---|---|---|
| R1 | Frete ou pedágio calculado errado (cobrança indevida, prejuízo) | RN06, RN07 | Alta (3) | Alto (3) | **9** | Casos calculados à mão por tipo, valores-limite em 1.000 km, adicional, arredondamento e pedágio por eixos; busca exaustiva de distâncias para arredondamento |
| R2 | Carga perigosa com motorista sem MOPP | RN11 | Média (2) | Alto (3) | **6** | Tabela de decisão completa carga perigosa × MOPP (incluindo campo omitido) |
| R3 | Agendamento indevido ou bloqueado por data e fuso | RN08 | Alta (3) | Médio (2) | **6** | Relógio fixo; limites hoje−1, hoje, hoje+89, hoje+90, hoje+91; simulação das 22h em Recife |
| R4 | Motorista com duas viagens ativas no mesmo dia | RN10 | Média (2) | Alto (3) | **6** | Tabela de decisão por status da primeira viagem; CPF com e sem pontuação; precedência 422 × 409 |
| R5 | Ciclo de vida inconsistente (cancelar carga em trânsito, reabrir final) | RN09, RF05 | Média (2) | Alto (3) | **6** | Teste de transição de estados cobrindo os 16 pares estado × evento |
| R6 | Cadastro com identificação inválida (CPF, placa) | RN01, RN02 | Média (2) | Médio (2) | **4** | Partição de equivalência de formatos; CPFs com DV 0 por resto 10 e dígitos repetidos |
| R7 | Operação legítima bloqueada (peso no limite, nome no limite) | RN03, RN04, RN05 | Média (2) | Médio (2) | **4** | Valor-limite em todas as faixas numéricas e de tamanho |
| R8 | Listagem incompleta ou filtrada errado | RF04 | Média (2) | Médio (2) | **4** | Filtros, ordenação com empate, paginação com última página parcial |
| R9 | Erro não tratado (500) ou fora do contrato | §2, §5, RF05 | Média (2) | Baixo (1) | **2** | Verificação do formato padrão em 404/409/422 e entradas fora do domínio |
| R10 | Testes não determinísticos ou dependentes de ordem (falsos positivos/negativos) | — | Alta (3) | Médio (2) | **6** | Relógio fixo, repositório limpo por teste, nenhum estado global; validação da suíte contra versão corrigida |

A ordem de execução e o tempo dedicado seguem essa prioridade: R1 recebeu mais casos (25), seguido de RN11, RN08, RN09 e RN10.

## 3. Abordagem

### 3.1 Níveis e tipos de teste
- **Teste de API (sistema, caixa-preta)** via `TestClient` do FastAPI, em processo, sem servidor: é a suíte principal (`pytest`). Valida o comportamento especificado, não o atual.
- **Leitura do código (caixa-branca leve)** para direcionar casos e localizar a causa provável dos defeitos (sem alterar `app/`).
- **Teste exploratório manual** com `uvicorn` e `curl`, para reproduzir defeitos e gerar evidências.
- **Teste de regressão automatizado** no CI a cada push.

### 3.2 Técnicas de projeto de casos
| Técnica | Onde |
|---|---|
| Partição de equivalência | Tipos de veículo, formatos de placa e CPF, status, filtros |
| Análise de valor-limite | Distância (0,9 / 1 / 2.999,9 / 3.000 / 3.000,1), desconto (999,9 / 1.000 / 1.000,1), peso (0 / 1 / máx−1 / máx / máx+1), praças (−1 / 0 / 50 / 51), nome (0 / 1 / 100 / 101), data (hoje−1 / hoje / +89 / +90 / +91), paginação (`tamanho` 0 / 1 / 50 / 51) |
| Tabela de decisão | RN11 (carga perigosa × MOPP), RN10 (mesmo CPF × mesma data × status da 1ª viagem) |
| Transição de estados | RN09: 3 transições válidas e 13 inválidas (todos os pares) |
| Suposição de erro (*error guessing*) | Arredondamento com `float`, CPF com resto 10, fuso UTC × Recife, status em minúsculas |

### 3.3 Manual × automatizado
Todo caso do documento de casos de teste (T3) é automatizado. O manual se limita à exploração inicial e à coleta de evidências com `curl` para os relatórios de defeito.

### 3.4 Convenção para defeitos
Teste que encontra defeito é marcado com `@pytest.mark.xfail(reason="DEF-NN: ...")` e, com `xfail_strict = true`, passa a falhar quando o defeito for corrigido. Cada teste `xfail` exercita **um único defeito**; isso foi verificado aplicando cada correção isoladamente numa cópia local do sistema.

## 4. Ambiente e dados de teste

- **Ambiente:** Python 3.11+ (validado em 3.13), dependências fixadas em `requirements.txt`, Windows (máquina local) e Ubuntu (GitHub Actions).
- **Relógio:** `app.relogio.agora_utc` substituído por `monkeypatch`; padrão 10/03/2026 12h00 em Recife (15h00 UTC), em que a data UTC e a local coincidem. Os testes de fuso usam 22h00 em Recife (01h00 UTC do dia seguinte).
- **Isolamento:** repositório em memória limpo antes e depois de cada teste.
- **Dados:** fictícios (regra 8). CPFs gerados com o algoritmo da Receita (ex.: `529.982.247-25`, `111.444.777-35`); CPFs-limite com DV 0 por resto 10 (`123.457.022-06`, `123.456.826-80`); placas antiga e Mercosul. Payload padrão escolhido para não acionar nenhum defeito conhecido (TRUCK, 100 km, 8.000 kg, sem carga perigosa).

## 5. Critérios de entrada, de saída e de suspensão

| Critério | Definição |
|---|---|
| Entrada | Pacote original versionado; `pytest` de exemplo verde (3 testes); especificação v1.3 lida. |
| Saída (da atividade de teste) | Todos os RF/RN com pelo menos um caso na matriz de rastreabilidade; `pytest` sem falhas (só `xfailed`); cobertura de linhas do pacote `app` ≥ 90%; todo defeito com relatório e teste. |
| Suspensão | Ambiente que não sobe ou defeito que impeça testar um fluxo inteiro (ex.: agendamento sempre 500). Nenhum ocorreu. |
| Recomendação de liberação | Não liberar com defeito **Crítico** aberto ou com defeito **Alto** em cálculo financeiro, segurança ou ciclo de vida. |

## 6. Cronograma (dentro das 10 horas) e métricas de acompanhamento

| Bloco (horário de Brasília) | Atividade |
|---|---|
| 14h00–15h45 | Leitura, setup, exploração e versão inicial deste plano |
| 15h45–16h30 | T1 análise da especificação |
| 16h30–19h45 | T4 automação por prioridade de risco (R1 → R9) |
| 19h45–20h45 | T5 relatórios de defeitos com evidência |
| 20h45–21h50 | T3 casos e rastreabilidade; T6 revisão dos testes de IA |
| 21h50–22h50 | T7 CI e README; T8 relatório final e uso de IA |
| 22h50–23h30 | Revisão final, tag `entrega-final` |

**Métricas:**
- Regras cobertas / total de regras (meta 17/17: RF01–RF06 e RN01–RN11).
- Casos automatizados / casos projetados (meta 100%).
- Defeitos por severidade e por regra.
- Cobertura de linhas do pacote `app` (`pytest --cov=app`).
- Resultado da suíte por versão: atual (passed + xfailed, sem falhas) e corrigida localmente (todos os xfail viram XPASS).
