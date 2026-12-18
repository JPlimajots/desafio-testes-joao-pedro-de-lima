# T5 — Relatórios de defeitos (RotaCerta v1.3.0)

Foram encontrados e reproduzidos **17 defeitos**. Todos foram confirmados com requisições reais à API (`uvicorn app.main:app`) e por testes automatizados marcados com `xfail` na suíte. As evidências abaixo são a saída real das requisições (campos repetidos abreviados com `...`).

## Resumo

| ID | Título | Regra | Severidade | Prioridade |
|---|---|---|---|---|
| [DEF-01](#def-01) | Adicional de carga perigosa incide também sobre carga e descarga | RN06 item 2 | Alta | Alta |
| [DEF-02](#def-02) | Desconto de longa distância não é aplicado em exatamente 1.000 km | RN06 item 4 | Média | Alta |
| [DEF-03](#def-03) | Arredondamento do frete não segue "meio para cima" (usa float e round) | RN06 item 5 | Baixa | Média |
| [DEF-04](#def-04) | Pedágio do BITREM cobrado com 6 eixos em vez de 7 | RN07 (tabela de RN04) | Alta | Alta |
| [DEF-05](#def-05) | Peso igual à carga máxima do veículo é rejeitado | RN04 | Alta | Alta |
| [DEF-06](#def-06) | Placa com letras minúsculas é rejeitada | RN01 | Média | Média |
| [DEF-07](#def-07) | CPF com os 11 dígitos iguais é aceito | RN02 | Alta | Alta |
| [DEF-08](#def-08) | CPF válido é rejeitado quando o dígito verificador vem de resto 10 | RN02 | Alta | Alta |
| [DEF-09](#def-09) | Partida em hoje + 90 dias é rejeitada | RN08 | Média | Média |
| [DEF-10](#def-10) | "Hoje" é calculado em UTC, não em America/Recife | RN08 e seção 2 (fuso de referência) | Alta | Alta |
| [DEF-11](#def-11) | Carga perigosa aceita quando motorista_mopp é omitido | RN11 e RF02 (padrão de motorista_mopp = false) | Crítica | Alta |
| [DEF-12](#def-12) | Viagem EM_TRANSITO pode ser cancelada | RN09 | Alta | Alta |
| [DEF-13](#def-13) | Viagem EM_TRANSITO não bloqueia novo agendamento do motorista na mesma data | RN10 | Alta | Alta |
| [DEF-14](#def-14) | Filtro por placa na listagem não normaliza a placa informada | RF04 (parâmetro placa, normalizado como em RN01) | Média | Média |
| [DEF-15](#def-15) | total_paginas ignora a última página incompleta | RF04 | Média | Média |
| [DEF-16](#def-16) | Status inexistente no PATCH derruba a requisição com erro 500 | RF05 e seção 5 | Alta | Alta |
| [DEF-17](#def-17) | Resposta 404 fora do formato padrão de erro | Seção 2 (formato padrão de erro) | Baixa | Baixa |

| Severidade | Quantidade | IDs |
|---|---|---|
| Crítica | 1 | DEF-11 |
| Alta | 9 | DEF-01, DEF-04, DEF-05, DEF-07, DEF-08, DEF-10, DEF-12, DEF-13, DEF-16 |
| Média | 5 | DEF-02, DEF-06, DEF-09, DEF-14, DEF-15 |
| Baixa | 2 | DEF-03, DEF-17 |

## Critérios usados

- **Severidade** (impacto se o defeito ocorrer): **Crítica** = risco à segurança de pessoas ou legal, sem contorno; **Alta** = valor financeiro errado de forma sistemática, operação legítima bloqueada sem contorno, regra de negócio central violada ou erro 500; **Média** = afeta um caso de borda ou tem contorno simples para o usuário; **Baixa** = diferença cosmética ou de contrato sem perda funcional.
- **Prioridade** (urgência de correção antes da liberação): considera severidade, frequência esperada e custo da correção.
- Os passos usam `curl` em bash (Git Bash no Windows) com a API em `http://127.0.0.1:8000`. Os comandos `pytest ... --runxfail` executam o teste ignorando o `xfail`, mostrando a falha.
- Os exemplos usam `data_partida = 2026-12-28` (dentro da janela em 18/12/2026, dia da execução). Se reproduzir em outra data, use qualquer data entre hoje e hoje + 89 dias.

## DEF-01 — Adicional de carga perigosa incide também sobre carga e descarga

| Campo | Valor |
|---|---|
| Regra violada | RN06 item 2 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_cotacao_calculo.py::test_adicional_carga_perigosa_incide_so_na_distancia (3 casos)`; `tests/test_revisao_ia_corrigido.py::test_frete_carreta_carga_perigosa_corrigido` |

**Pré-condições:** API no ar.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/cotacoes -H "Content-Type: application/json" -d '{"tipo_veiculo":"VUC","distancia_km":100,"peso_carga_kg":1000,"carga_perigosa":true}'
```

**Resultado esperado:** `frete_minimo = "332.00"`. RN06: componente de distância = 2,10 × 100 = 210,00; adicional de 20% **sobre o componente** = 252,00; + carga e descarga 80,00 = **332,00**.

**Resultado obtido:** `frete_minimo = "348.00"`, ou seja (210 + 80) × 1,2: os 20% também incidem sobre a carga e descarga.

**Evidência**
```
{"tipo_veiculo":"VUC","distancia_km":100.0,"carga_perigosa":true,"pracas_pedagio":0,"frete_minimo":"348.00","pedagio":"0.00","valor_total":"348.00"}
```

**Justificativa da severidade e da prioridade:** Toda cotação e todo agendamento com carga perigosa saem com valor acima do especificado (R$ 16 a R$ 68 por viagem, conforme o tipo: 20% da taxa de carga e descarga). É erro financeiro silencioso, sem mensagem de erro, e afeta um segmento inteiro de clientes. Não é crítica porque o valor fica acima, não abaixo, e não bloqueia o uso; prioridade alta porque é dinheiro cobrado do cliente.

**Causa provável:** `app/calculo.py:13-14`: o adicional é aplicado sobre `frete` (já somado à carga e descarga) em vez de sobre `componente_km`.

## DEF-02 — Desconto de longa distância não é aplicado em exatamente 1.000 km

| Campo | Valor |
|---|---|
| Regra violada | RN06 item 4 |
| Severidade | Média |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_cotacao_calculo.py::test_desconto_longa_distancia_vuc[1000km-com-desconto]` |

**Pré-condições:** API no ar.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/cotacoes -H "Content-Type: application/json" -d '{"tipo_veiculo":"VUC","distancia_km":1000,"peso_carga_kg":1000}'
```

**Resultado esperado:** `frete_minimo = "1962.00"`. RN06.4: "a partir de 1.000 km" inclui 1.000. (2,10 × 1.000 + 80) × 0,9 = 2.180 × 0,9 = **1.962,00**.

**Resultado obtido:** `frete_minimo = "2180.00"` (sem desconto). Com 1.000,1 km o desconto é aplicado (1.962,19), confirmando que o limite está exclusivo.

**Evidência**
```
{"tipo_veiculo":"VUC","distancia_km":1000.0,"carga_perigosa":false,"pracas_pedagio":0,"frete_minimo":"2180.00","pedagio":"0.00","valor_total":"2180.00"}
```

**Justificativa da severidade e da prioridade:** Afeta só viagens de exatamente 1.000,0 km, mas nesse ponto a diferença é de 10% do frete (R$ 218 no exemplo). Distâncias redondas são comuns em cotação. Média pela abrangência pequena; prioridade alta porque a correção é trivial (trocar `>` por `>=`) e o erro é visível para o cliente.

**Causa provável:** `app/calculo.py:15`: `if distancia > config.DISTANCIA_DESCONTO_KM` deveria ser `>=`.

## DEF-03 — Arredondamento do frete não segue "meio para cima" (usa float e round)

| Campo | Valor |
|---|---|
| Regra violada | RN06 item 5 |
| Severidade | Baixa |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_cotacao_calculo.py::test_arredondamento_meio_para_cima (1007.5km, 1012.5km)` |

**Pré-condições:** API no ar.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/cotacoes -H "Content-Type: application/json" -d '{"tipo_veiculo":"VUC","distancia_km":1007.5,"peso_carga_kg":1000}'
```

**Resultado esperado:** `frete_minimo = "1976.18"`. (2,10 × 1.007,5 + 80) × 0,9 = 2.195,75 × 0,9 = 1.976,175 → meio para cima = **1.976,18**.

**Resultado obtido:** `frete_minimo = "1976.17"`. Em `float`, 1.976,175 é representado como 1.976,17499…, e `round` arredonda para baixo.

**Evidência**
```
{"tipo_veiculo":"VUC","distancia_km":1007.5,"carga_perigosa":false,"pracas_pedagio":0,"frete_minimo":"1976.17","pedagio":"0.00","valor_total":"1976.17"}
```

**Justificativa da severidade e da prioridade:** Diferença de R$ 0,01, só em valores cuja terceira casa é exatamente 5 (encontrei vários entre 1.000 e 3.000 km para VUC). Baixa pelo impacto unitário; prioridade média porque divergência de centavos em valores financeiros gera conciliação manual e o uso de `float` para dinheiro pode produzir outros desvios.

**Causa provável:** `app/calculo.py:9-17`: conversão para `float` e `round(frete, 2)`. Deveria usar `Decimal` com `ROUND_HALF_UP`.

## DEF-04 — Pedágio do BITREM cobrado com 6 eixos em vez de 7

| Campo | Valor |
|---|---|
| Regra violada | RN07 (tabela de RN04) |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[BITREM-1], [BITREM-10]` |

**Pré-condições:** API no ar.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/cotacoes -H "Content-Type: application/json" -d '{"tipo_veiculo":"BITREM","distancia_km":100,"peso_carga_kg":40000,"pracas_pedagio":1}'
```

**Resultado esperado:** `pedagio = "51.80"` e `valor_total = "1011.80"`. RN07: 7,40 × 7 eixos (tabela RN04) × 1 praça = **51,80**; total = 960,00 + 51,80.

**Resultado obtido:** `pedagio = "44.40"` (7,40 × 6) e `valor_total = "1004.40"`.

**Evidência**
```
{"tipo_veiculo":"BITREM","distancia_km":100.0,"carga_perigosa":false,"pracas_pedagio":1,"frete_minimo":"960.00","pedagio":"44.40","valor_total":"1004.40"}
```

**Justificativa da severidade e da prioridade:** Todo pedágio de BITREM sai 1/7 menor (R$ 7,40 por praça). Em 50 praças são R$ 370 a menos por viagem. A transportadora repassa um custo menor que o real, gerando prejuízo. Alta por ser erro financeiro sistemático num tipo inteiro de veículo.

**Causa provável:** `app/config.py` `EIXOS_PEDAGIO = {..., "BITREM": 6}`: tabela paralela que diverge de `TIPOS_VEICULO["BITREM"]["eixos"] = 7`.

## DEF-05 — Peso igual à carga máxima do veículo é rejeitado

| Campo | Valor |
|---|---|
| Regra violada | RN04 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_cotacao_validacao.py::test_peso_igual_a_carga_maxima_e_aceito (5 tipos)` |

**Pré-condições:** API no ar.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/cotacoes -H "Content-Type: application/json" -d '{"tipo_veiculo":"VUC","distancia_km":100,"peso_carga_kg":3000}'
```

**Resultado esperado:** 200. RN04: o peso deve ser "menor ou igual à carga máxima" (VUC = 3.000 kg).

**Resultado obtido:** 422 com `{"campo":"peso_carga_kg","mensagem":"Peso acima do máximo de 3000 kg para VUC"}`. Acontece nos 5 tipos.

**Evidência**
```
{"erros":[{"campo":"peso_carga_kg","mensagem":"Peso acima do máximo de 3000 kg para VUC"}]}
```

**Justificativa da severidade e da prioridade:** Bloqueia um cenário de negócio legítimo e frequente (veículo lotado) em todos os tipos, sem contorno pelo usuário além de declarar um peso falso. Alta por impedir a operação; prioridade alta.

**Causa provável:** `app/regras.py:36`: `dados.peso_carga_kg >= tipo["carga_max_kg"]` deveria ser `>`.

## DEF-06 — Placa com letras minúsculas é rejeitada

| Campo | Valor |
|---|---|
| Regra violada | RN01 |
| Severidade | Média |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada (3 casos minúsculos)`; `tests/test_revisao_ia_corrigido.py::test_placas_validas_corrigido[abc1d23]` |

**Pré-condições:** API no ar, repositório limpo.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"abc1d23","motorista_cpf":"529.982.247-25"}'
```

**Resultado esperado:** 201 com `placa = "ABC1D23"`. RN01: antes de validar, o sistema converte as letras para maiúsculas.

**Resultado obtido:** 422 com `{"campo":"placa","mensagem":"Placa inválida"}`.

**Evidência**
```
{"erros":[{"campo":"placa","mensagem":"Placa inválida"}]}
```

**Justificativa da severidade e da prioridade:** O usuário tem contorno (digitar em maiúsculas), mas integrações e formulários que enviam minúsculas falham sem motivo claro. Média; prioridade média.

**Causa provável:** `app/validacoes.py` `normalizar_placa`: faz `strip()` e remove o hífen, mas não chama `upper()`.

## DEF-07 — CPF com os 11 dígitos iguais é aceito

| Campo | Valor |
|---|---|
| Regra violada | RN02 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422 (111.111.111-11, 000.000.000-00, 99999999999)` |

**Pré-condições:** API no ar, repositório limpo.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC1234","motorista_cpf":"111.111.111-11"}'
```

**Resultado esperado:** 422 com erro em `motorista_cpf`. RN02: "CPFs com os 11 dígitos iguais (por exemplo, 111.111.111-11) são inválidos".

**Resultado obtido:** 201: a viagem é criada com `motorista_cpf = "11111111111"`.

**Evidência**
```
{"id":1,"placa":"ABC1234",...,"motorista_cpf":"11111111111",...,"status":"AGENDADA",...}
```

**Justificativa da severidade e da prioridade:** Permite agendar viagem com motorista não identificado, o que fere a rastreabilidade da carga e anula a RN10 (vários motoristas fictícios com o mesmo CPF de placeholder). O exemplo citado na própria spec falha. Alta.

**Causa provável:** `app/validacoes.py` `cpf_valido`: não há verificação de dígitos repetidos. Todos os CPFs com dígitos iguais passam no cálculo de DV.

## DEF-08 — CPF válido é rejeitado quando o dígito verificador vem de resto 10

| Campo | Valor |
|---|---|
| Regra violada | RN02 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagem_validacao.py::test_cpf_valido_e_aceito_e_armazenado_so_com_digitos[dv1-zero-por-resto-10], [dv2-zero-por-resto-10]` |

**Pré-condições:** API no ar, repositório limpo.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC1234","motorista_cpf":"123.457.022-06"}'
```

**Resultado esperado:** 201. Algoritmo da Receita para a base 123.457.022: soma ponderada (pesos 10 a 2) = 10 + 18 + 24 + 28 + 30 + 35 + 0 + 6 + 4 = 155; 155 × 10 mod 11 = **10**, e resto 10 vale **0** → 1º DV = 0. 2º DV: pesos 11 a 2 sobre 1234570220 = 181; 1.810 mod 11 = 6 → 2º DV = 6. CPF 123.457.022-06 é válido.

**Resultado obtido:** 422 com `{"campo":"motorista_cpf","mensagem":"CPF inválido"}`.

**Evidência**
```
{"erros":[{"campo":"motorista_cpf","mensagem":"CPF inválido"}]}
```

**Justificativa da severidade e da prioridade:** Cada dígito verificador tem chance de cerca de 1/11 de vir de resto 10, então perto de 17% dos CPFs válidos (1 − (10/11)²) são rejeitados, sem contorno para o motorista. Alta; prioridade alta.

**Causa provável:** `app/validacoes.py` `_digito`: retorna `(soma * 10) % 11`, que pode ser 10; deveria mapear 10 para 0. Com 10, `f"{d1}{d2}"` vira três caracteres e nunca bate.

## DEF-09 — Partida em hoje + 90 dias é rejeitada

| Campo | Valor |
|---|---|
| Regra violada | RN08 |
| Severidade | Média |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagem_datas.py::test_data_de_partida_dentro_da_janela_e_aceita[hoje+90]` |

**Pré-condições:** Relógio do sistema conhecido. Pela API real a data depende do dia; o teste fixa o relógio em 10/03/2026 e usa 08/06/2026.

**Passos para reproduzir**
```bash
pytest "tests/test_viagem_datas.py::test_data_de_partida_dentro_da_janela_e_aceita[hoje+90]" --runxfail -q
# ou, pela API: data_partida = hoje + 90 dias (ex.: hoje 18/12/2026 -> 2027-03-18)
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","placa":"ABC1234","motorista_cpf":"529.982.247-25","data_partida":"2027-03-18"}'
```

**Resultado esperado:** 201. RN08: "no máximo 90 dias de hoje, inclusive".

**Resultado obtido:** 422 com `{"campo":"data_partida","mensagem":"A partida deve ocorrer em até 90 dias"}`. hoje + 89 é aceito.

**Evidência**
```
{"erros":[{"campo":"data_partida","mensagem":"A partida deve ocorrer em até 90 dias"}]}
```

**Justificativa da severidade e da prioridade:** Só o último dia da janela é afetado, e o usuário pode ajustar a data. Média; prioridade média (correção de uma linha).

**Causa provável:** `app/regras.py:66`: `(data_partida - hoje).days >= 90` deveria ser `> 90`.

## DEF-10 — "Hoje" é calculado em UTC, não em America/Recife

| Campo | Valor |
|---|---|
| Regra violada | RN08 e seção 2 (fuso de referência) |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagem_datas.py::test_as_22h_em_recife_partida_hoje_e_aceita` |

**Pré-condições:** Relógio às 22h00 de 10/03/2026 em Recife (01h00 de 11/03 em UTC). Reproduzível só com relógio controlado; pela API real, basta agendar uma viagem para hoje entre 21h00 e 23h59 de Recife.

**Passos para reproduzir**
```bash
pytest tests/test_viagem_datas.py::test_as_22h_em_recife_partida_hoje_e_aceita --runxfail -q
```

**Resultado esperado:** 201. Às 22h em Recife ainda é 10/03 (seção 2: "Hoje" é a data corrente em America/Recife), então partida em 10/03 é hoje.

**Resultado obtido:** 422 com `{"campo":"data_partida","mensagem":"A data de partida não pode estar no passado"}`: o sistema considera "hoje" = 11/03 (data UTC).

**Evidência**
```
assert 422 == 201  (saída do pytest com --runxfail)
```

**Justificativa da severidade e da prioridade:** Todos os dias, das 21h às 23h59 de Recife (3 horas, 12,5% do dia), não é possível agendar viagem para o mesmo dia, e a janela de 90 dias fica deslocada em um dia. É intermitente e difícil de diagnosticar pelo usuário. Alta.

**Causa provável:** `app/regras.py:63`: `relogio.agora_utc().date()` usa a data UTC; deveria converter para `ZoneInfo(config.FUSO_HORARIO)` antes de `.date()` (o `config.FUSO_HORARIO` existe mas não é usado).

## DEF-11 — Carga perigosa aceita quando motorista_mopp é omitido

| Campo | Valor |
|---|---|
| Regra violada | RN11 e RF02 (padrão de motorista_mopp = false) |
| Severidade | Crítica |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagem_validacao.py::test_carga_perigosa_com_mopp_omitido_retorna_422` |

**Pré-condições:** API no ar, repositório limpo.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC1234","motorista_cpf":"529.982.247-25","carga_perigosa":true}'
```

**Resultado esperado:** 422 com erro em `motorista_mopp`. RF02: `motorista_mopp` tem padrão `false`; RN11: carga perigosa exige `motorista_mopp = true`.

**Resultado obtido:** 201: viagem de carga perigosa agendada, e a própria resposta mostra `"motorista_mopp": false`.

**Evidência**
```
{"id":1,...,"motorista_mopp":false,...,"carga_perigosa":true,...,"status":"AGENDADA",...,"frete_minimo":"636.00",...}
```

**Justificativa da severidade e da prioridade:** Regra de segurança: permite que motorista sem curso MOPP transporte produto perigoso, com risco a pessoas, ao meio ambiente e de responsabilização legal da transportadora. Basta o cliente não enviar o campo. Por isso é a única Crítica. (O frete 636,00 da evidência também mostra o DEF-01: o esperado seria 3,50 × 100 × 1,2 + 180 = 600,00.)

**Causa provável:** `app/regras.py:69`: `dados.motorista_mopp is False` não trata `None` (campo omitido); `app/modelos.py` declara o padrão como `None` em vez de `False`.

## DEF-12 — Viagem EM_TRANSITO pode ser cancelada

| Campo | Valor |
|---|---|
| Regra violada | RN09 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[EM_TRANSITO->CANCELADA]`; `tests/test_revisao_ia_corrigido.py::test_cancelar_viagem_em_transito_corrigido` |

**Pré-condições:** Viagem 1 criada e em `EM_TRANSITO`.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC1234","motorista_cpf":"529.982.247-25"}'
curl -s -X PATCH http://127.0.0.1:8000/api/v1/viagens/1/status -H "Content-Type: application/json" -d '{"status":"EM_TRANSITO"}'
curl -s -X PATCH http://127.0.0.1:8000/api/v1/viagens/1/status -H "Content-Type: application/json" -d '{"status":"CANCELADA"}'
```

**Resultado esperado:** 409 no último passo, e a viagem continua `EM_TRANSITO`. RN09: "Só viagens AGENDADA podem ser canceladas".

**Resultado obtido:** 200 com `"status":"CANCELADA"`.

**Evidência**
```
{"id":1,...,"status":"CANCELADA",...}
```

**Justificativa da severidade e da prioridade:** Uma carga já na estrada passa a constar como cancelada: perde-se o acompanhamento, o motorista fica livre na RN10 e a entrega não pode mais ser registrada (CANCELADA é estado final). Alta.

**Causa provável:** `app/regras.py` `TRANSICOES[EM_TRANSITO]` inclui `CANCELADA`.

## DEF-13 — Viagem EM_TRANSITO não bloqueia novo agendamento do motorista na mesma data

| Campo | Valor |
|---|---|
| Regra violada | RN10 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_disponibilidade.py::test_status_da_primeira_viagem_define_se_ha_conflito[primeira-em-transito-bloqueia]` |

**Pré-condições:** Viagem 1 do CPF 529.982.247-25 em 2026-12-28, em `EM_TRANSITO`.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC1234","motorista_cpf":"529.982.247-25"}'
curl -s -X PATCH http://127.0.0.1:8000/api/v1/viagens/1/status -H "Content-Type: application/json" -d '{"status":"EM_TRANSITO"}'
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"XYZ9876","motorista_cpf":"529.982.247-25"}'
```

**Resultado esperado:** 409 no último passo. RN10: viagem ativa = `AGENDADA` ou `EM_TRANSITO`.

**Resultado obtido:** 201: segunda viagem criada para o mesmo motorista e a mesma data.

**Evidência**
```
{"id":2,"placa":"XYZ9876",...,"motorista_cpf":"52998224725",...,"data_partida":"2026-12-28","status":"AGENDADA",...} HTTP 201
```

**Justificativa da severidade e da prioridade:** Permite escalar um motorista que já está dirigindo para outra viagem no mesmo dia, ferindo a regra de disponibilidade (e possivelmente jornada de trabalho). Com AGENDADA a regra funciona, então o defeito aparece justamente no momento operacional. Alta.

**Causa provável:** `app/regras.py` `STATUS_ATIVOS = {StatusViagem.AGENDADA}` não inclui `EM_TRANSITO`.

## DEF-14 — Filtro por placa na listagem não normaliza a placa informada

| Campo | Valor |
|---|---|
| Regra violada | RF04 (parâmetro placa, normalizado como em RN01) |
| Severidade | Média |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_listagem.py::test_filtro_por_placa[com-hifen], [com-espacos]` |

**Pré-condições:** Viagem com placa ABC1234 cadastrada.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC-1234","motorista_cpf":"529.982.247-25"}'
curl -s 'http://127.0.0.1:8000/api/v1/viagens?placa=ABC1234'
curl -s 'http://127.0.0.1:8000/api/v1/viagens?placa=ABC-1234'
```

**Resultado esperado:** As duas consultas retornam a mesma viagem (`total_itens = 1`). RF04: a placa informada é normalizada como em RN01.

**Resultado obtido:** `?placa=ABC1234` retorna 1 item; `?placa=ABC-1234` retorna `{"itens":[],"total_itens":0,...}`.

**Evidência**
```
{"itens":[],"pagina":1,"tamanho":10,"total_itens":0,"total_paginas":0}
```

**Justificativa da severidade e da prioridade:** A busca falha justamente no formato em que a placa costuma ser digitada (com hífen), dando a impressão de que a viagem não existe. Há contorno (digitar sem hífen). Média.

**Causa provável:** `app/main.py` `listar_viagens`: compara `v["placa"] == placa` sem chamar `normalizar_placa(placa)`.

## DEF-15 — total_paginas ignora a última página incompleta

| Campo | Valor |
|---|---|
| Regra violada | RF04 |
| Severidade | Média |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_listagem.py::test_total_de_paginas[1-em-10], [11-em-10], [23-em-10]` |

**Pré-condições:** 1 viagem cadastrada.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC1234","motorista_cpf":"529.982.247-25"}'
curl -s 'http://127.0.0.1:8000/api/v1/viagens'
```

**Resultado esperado:** `total_paginas = 1` (1 item, tamanho 10). Com 23 itens: 3. RF04: número de páginas necessárias para exibir todos os itens.

**Resultado obtido:** `total_paginas = 0` com `total_itens = 1`; com 23 itens retorna 2.

**Evidência**
```
{"itens":[{"id":1,...}],"pagina":1,"tamanho":10,"total_itens":1,"total_paginas":0}
```

**Justificativa da severidade e da prioridade:** Um front-end que usa `total_paginas` para montar a navegação esconde os últimos itens (com menos de 10 viagens, não mostra nenhuma página). Não perde dados, mas os torna inacessíveis por paginação. Média.

**Causa provável:** `app/main.py:118`: `total // tamanho` (divisão inteira) em vez de arredondar para cima.

## DEF-16 — Status inexistente no PATCH derruba a requisição com erro 500

| Campo | Valor |
|---|---|
| Regra violada | RF05 e seção 5 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_status.py::test_status_inexistente_retorna_422 (XPTO, em_transito, vazio)` |

**Pré-condições:** Viagem 1 criada.

**Passos para reproduzir**
```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/_teste/reset
curl -s -X POST http://127.0.0.1:8000/api/v1/viagens -H "Content-Type: application/json" -d '{"tipo_veiculo":"TRUCK","distancia_km":100,"peso_carga_kg":8000,"motorista_nome":"Maria Teste","origem":"Recife","destino":"Caruaru","data_partida":"2026-12-28","placa":"ABC1234","motorista_cpf":"529.982.247-25"}'
curl -s -X PATCH http://127.0.0.1:8000/api/v1/viagens/1/status -H "Content-Type: application/json" -d '{"status":"XPTO"}'
```

**Resultado esperado:** 422 no formato padrão, com `campo = "status"`. RF05: "422 quando o status informado não existe".

**Resultado obtido:** HTTP 500 com corpo `Internal Server Error` (texto, fora do formato JSON).

**Evidência**
```
Internal Server Error HTTP 500
```

**Justificativa da severidade e da prioridade:** Erro não tratado: qualquer valor inesperado (inclusive minúsculas) gera 500, que aciona alertas, pode ser tratado como indisponibilidade pelos clientes e expõe falha de validação. Alta.

**Causa provável:** `app/main.py` `alterar_status`: `StatusViagem[entrada.status]` lança `KeyError`; `StatusEntrada.status` é `str` em vez do enum.

## DEF-17 — Resposta 404 fora do formato padrão de erro

| Campo | Valor |
|---|---|
| Regra violada | Seção 2 (formato padrão de erro) |
| Severidade | Baixa |
| Prioridade | Baixa |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_formato_erros.py::test_404_na_consulta_segue_formato_padrao, test_404_na_alteracao_de_status_segue_formato_padrao` |

**Pré-condições:** Nenhuma viagem com id 999.

**Passos para reproduzir**
```bash
curl -s -w ' HTTP %{http_code}' http://127.0.0.1:8000/api/v1/viagens/999
```

**Resultado esperado:** 404 com corpo `{"erros":[{"campo":"...","mensagem":"..."}]}`. Seção 2: toda resposta 404, 409 ou 422 tem esse corpo.

**Resultado obtido:** 404 com `{"detail":"Viagem não encontrada"}`. O status está correto; só o corpo diverge.

**Evidência**
```
{"detail":"Viagem não encontrada"} HTTP 404
```

**Justificativa da severidade e da prioridade:** Clientes que tratam erros pelo campo `erros` não leem a mensagem do 404, mas o status HTTP já permite o tratamento. Baixa; prioridade baixa.

**Causa provável:** `app/main.py`: `raise HTTPException(status_code=404, ...)` usa o handler padrão do FastAPI; só `RequestValidationError` tem handler próprio.
