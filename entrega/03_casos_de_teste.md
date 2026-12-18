# T3 — Casos de teste — RotaCerta v1.3

São **235 casos**, todos automatizados em `tests/` (o nome do teste é o *node id* do pytest, que pode ser executado diretamente com `pytest "<nome>"`). A versão em planilha está em [`03_casos_de_teste.csv`](03_casos_de_teste.csv).

Os resultados esperados foram calculados a partir da especificação (contas detalhadas nos comentários de `tests/test_cotacao_calculo.py`), nunca a partir da resposta do sistema. A coluna **Defeito** indica os casos que falham na versão 1.3 e estão marcados com `xfail` (ver `04_defeitos.md`).

**Pré-condição padrão (P0):** repositório vazio e relógio fixo em 10/03/2026 12h00 em Recife (15h00 UTC). **Viagem padrão:** TRUCK, 100 km, 8.000 kg, placa ABC1234, CPF 529.982.247-25, Recife → Caruaru, partida em hoje + 5. Cada entrada descreve só o que muda em relação ao padrão.

## Técnicas por grupo

| Grupo | Técnica(s) | Casos |
|---|---|---|
| Cálculo | Partição de equivalência, Valor-limite | CT-001 a CT-023 (23) |
| Cotação | Contrato | CT-024 a CT-026 (3) |
| Validação da cotação | Partição de equivalência, Valor-limite | CT-027 a CT-078 (52) |
| Agendamento | Contrato, Partição de equivalência | CT-079 a CT-095 (17) |
| Validação da viagem | Partição de equivalência, Valor-limite | CT-096 a CT-140 (45) |
| Carga perigosa (RN11) | Tabela de decisão | CT-141 a CT-146 (6) |
| Datas | Partição de equivalência, Valor-limite | CT-147 a CT-162 (16) |
| Disponibilidade | Tabela de decisão | CT-163 a CT-171 (9) |
| Status | Partição de equivalência, Transição de estados | CT-172 a CT-192 (21) |
| Listagem | Contrato, Partição de equivalência, Valor-limite | CT-193 a CT-214 (22) |
| Formato de erro | Contrato | CT-215 a CT-220 (6) |
| Apoio | Contrato | CT-221 a CT-223 (3) |
| Revisão T6 | Partição de equivalência, Transição de estados, Valor-limite | CT-224 a CT-235 (12) |

Exemplos de como cada técnica foi aplicada:

- **Partição de equivalência:** tipos válidos (5 classes) × inválidos; placas antiga, Mercosul, com hífen, minúsculas × formatos inválidos; CPFs válidos × DV errado, tamanho errado, dígitos repetidos.
- **Valor-limite:** distância 0,9 / 1 / 2.999,9 / 3.000 / 3.000,1; desconto 999,9 / 1.000 / 1.000,1; peso 0 / 1 / máx−1 / máx / máx+1 para os 5 tipos; praças −1 / 0 / 50 / 51; nome 0 / 1 / 100 / 101; data hoje−1 / hoje / +89 / +90 / +91; `tamanho` 0 / 1 / 50 / 51; `total_paginas` com última página cheia e parcial.
- **Tabela de decisão:** RN11 (carga perigosa × MOPP true/false/omitido, 6 regras) e RN10 (mesmo CPF × mesma data × status da 1ª viagem).
- **Transição de estados:** RN09 com os 4 estados × 4 eventos = 16 pares (3 válidos, 13 inválidos, incluindo "para o mesmo status").

### Tabela de decisão RN11

| Regra | carga_perigosa | motorista_mopp | Resultado | Casos |
|---|---|---|---|---|
| 1 | false | omitido | 201 | CT-141 |
| 2 | false | false | 201 | CT-142 |
| 3 | false | true | 201 | CT-143 |
| 4 | true | true | 201 | CT-144 |
| 5 | true | false | 422 (motorista_mopp) | CT-145 |
| 6 | true | omitido (= false) | 422 (motorista_mopp) | CT-146 (DEF-11) |

### Transição de estados RN09

| Atual \ Novo | AGENDADA | EM_TRANSITO | ENTREGUE | CANCELADA |
|---|---|---|---|---|
| **AGENDADA** | 409 (CT-175) | 200 (CT-173) | 409 (CT-176) | 200 (CT-172) |
| **EM_TRANSITO** | 409 (CT-177) | 409 (CT-178) | 200 (CT-174) | 409 (CT-179, DEF-12) |
| **ENTREGUE** | 409 (CT-180) | 409 (CT-181) | 409 (CT-182) | 409 (CT-183) |
| **CANCELADA** | 409 (CT-184) | 409 (CT-185) | 409 (CT-186) | 409 (CT-187) |

## Cálculo

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-001 | RN06 | Partição de equivalência | P0 | VUC, 100 km, 1000 kg, sem perigosa, 0 praças | 200; frete = total = 290.00, pedágio 0.00 |  | `tests/test_cotacao_calculo.py::test_frete_base_por_tipo_de_veiculo[VUC]` |
| CT-002 | RN06 | Partição de equivalência | P0 | TOCO, 250 km, 5000 kg, sem perigosa, 0 praças | 200; frete = total = 820.00, pedágio 0.00 |  | `tests/test_cotacao_calculo.py::test_frete_base_por_tipo_de_veiculo[TOCO]` |
| CT-003 | RN06 | Partição de equivalência | P0 | TRUCK, 100 km, 8000 kg, sem perigosa, 0 praças | 200; frete = total = 530.00, pedágio 0.00 |  | `tests/test_cotacao_calculo.py::test_frete_base_por_tipo_de_veiculo[TRUCK]` |
| CT-004 | RN06 | Partição de equivalência | P0 | CARRETA, 10.5 km, 20000 kg, sem perigosa, 0 praças | 200; frete = total = 311.45, pedágio 0.00 |  | `tests/test_cotacao_calculo.py::test_frete_base_por_tipo_de_veiculo[CARRETA-decimal]` |
| CT-005 | RN06 | Partição de equivalência | P0 | BITREM, 100 km, 40000 kg, sem perigosa, 0 praças | 200; frete = total = 960.00, pedágio 0.00 |  | `tests/test_cotacao_calculo.py::test_frete_base_por_tipo_de_veiculo[BITREM]` |
| CT-006 | RN06.4 | Valor-limite | P0 | VUC, 999.9 km, 1.000 kg | 200; frete 2179.79 |  | `tests/test_cotacao_calculo.py::test_desconto_longa_distancia_vuc[999.9km-sem-desconto]` |
| CT-007 | RN06.4 | Valor-limite | P0 | VUC, 1000 km, 1.000 kg | 200; frete 1962.00 | DEF-02 | `tests/test_cotacao_calculo.py::test_desconto_longa_distancia_vuc[1000km-com-desconto]` |
| CT-008 | RN06.4 | Valor-limite | P0 | VUC, 1000.1 km, 1.000 kg | 200; frete 1962.19 |  | `tests/test_cotacao_calculo.py::test_desconto_longa_distancia_vuc[1000.1km]` |
| CT-009 | RN06.4 | Valor-limite | P0 | VUC, 3000 km, 1.000 kg | 200; frete 5742.00 |  | `tests/test_cotacao_calculo.py::test_desconto_longa_distancia_vuc[3000km]` |
| CT-010 | RN06.2 | Partição de equivalência | P0 | VUC, 100 km, 1000 kg, carga perigosa | 200; frete 332.00 | DEF-01 | `tests/test_cotacao_calculo.py::test_adicional_carga_perigosa_incide_so_na_distancia[VUC-100km]` |
| CT-011 | RN06.2 | Partição de equivalência | P0 | CARRETA, 100 km, 10000 kg, carga perigosa | 200; frete 848.00 | DEF-01 | `tests/test_cotacao_calculo.py::test_adicional_carga_perigosa_incide_so_na_distancia[CARRETA-100km]` |
| CT-012 | RN06.2 | Partição de equivalência | P0 | VUC, 2000 km, 1000 kg, carga perigosa | 200; frete 4608.00 | DEF-01 | `tests/test_cotacao_calculo.py::test_adicional_carga_perigosa_incide_so_na_distancia[VUC-2000km-com-desconto]` |
| CT-013 | RN06.5 | Valor-limite | P0 | VUC, 1007.5 km, 1.000 kg | 200; frete 1976.18 (meio para cima) | DEF-03 | `tests/test_cotacao_calculo.py::test_arredondamento_meio_para_cima[1007.5km]` |
| CT-014 | RN06.5 | Valor-limite | P0 | VUC, 1012.5 km, 1.000 kg | 200; frete 1985.63 (meio para cima) | DEF-03 | `tests/test_cotacao_calculo.py::test_arredondamento_meio_para_cima[1012.5km]` |
| CT-015 | RN07 | Partição de equivalência | P0 | VUC, 1000 kg, 3 praças | 200; pedágio 44.40 |  | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[VUC-3]` |
| CT-016 | RN07 | Partição de equivalência | P0 | TOCO, 1000 kg, 1 praças | 200; pedágio 14.80 |  | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[TOCO-1]` |
| CT-017 | RN07 | Partição de equivalência | P0 | TRUCK, 8000 kg, 0 praças | 200; pedágio 0.00 |  | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[TRUCK-0]` |
| CT-018 | RN07 | Partição de equivalência | P0 | TRUCK, 8000 kg, 2 praças | 200; pedágio 44.40 |  | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[TRUCK-2]` |
| CT-019 | RN07 | Partição de equivalência | P0 | CARRETA, 20000 kg, 50 praças | 200; pedágio 1850.00 |  | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[CARRETA-50]` |
| CT-020 | RN07 | Partição de equivalência | P0 | BITREM, 40000 kg, 1 praças | 200; pedágio 51.80 | DEF-04 | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[BITREM-1]` |
| CT-021 | RN07 | Partição de equivalência | P0 | BITREM, 40000 kg, 10 praças | 200; pedágio 518.00 | DEF-04 | `tests/test_cotacao_calculo.py::test_pedagio_por_eixos_e_pracas[BITREM-10]` |
| CT-022 | RN07 | Partição de equivalência | P0 | CARRETA, 500 km, 20.000 kg, 10 praças | 200; 2710.00 + 370.00 = 3080.00 |  | `tests/test_cotacao_calculo.py::test_valor_total_e_frete_mais_pedagio` |
| CT-023 | RN06, RN07 | Partição de equivalência | P0 | TRUCK, 100 km, 8.000 kg, 2 praças | 200; frete 530.00, pedágio 44.40, total 574.40 |  | `tests/test_exemplo.py::test_cotacao_truck_sem_adicionais` |

## Cotação

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-024 | RF01 | Contrato | P0 | TOCO, 250 km, 5.000 kg (sem opcionais) | 200; ecoa entrada, carga_perigosa false, praças 0, só os 7 campos de RF01 |  | `tests/test_cotacao_calculo.py::test_resposta_da_cotacao_ecoa_entrada_e_aplica_padroes` |
| CT-025 | §2 | Contrato | P0 | CARRETA, 10,5 km, 1 praça | valores são strings no formato 0.00 |  | `tests/test_cotacao_calculo.py::test_valores_monetarios_sao_strings_com_duas_casas` |
| CT-026 | RF01 | Contrato | P0 | cotação válida, depois GET /viagens | total_itens 0 |  | `tests/test_cotacao_calculo.py::test_cotacao_nao_cria_viagem` |

## Validação da cotação

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-027 | RN04 | Partição de equivalência | P0 | tipo VUC, 100 kg | 200 |  | `tests/test_cotacao_validacao.py::test_tipos_de_veiculo_validos_sao_aceitos[VUC]` |
| CT-028 | RN04 | Partição de equivalência | P0 | tipo TOCO, 100 kg | 200 |  | `tests/test_cotacao_validacao.py::test_tipos_de_veiculo_validos_sao_aceitos[TOCO]` |
| CT-029 | RN04 | Partição de equivalência | P0 | tipo TRUCK, 100 kg | 200 |  | `tests/test_cotacao_validacao.py::test_tipos_de_veiculo_validos_sao_aceitos[TRUCK]` |
| CT-030 | RN04 | Partição de equivalência | P0 | tipo CARRETA, 100 kg | 200 |  | `tests/test_cotacao_validacao.py::test_tipos_de_veiculo_validos_sao_aceitos[CARRETA]` |
| CT-031 | RN04 | Partição de equivalência | P0 | tipo BITREM, 100 kg | 200 |  | `tests/test_cotacao_validacao.py::test_tipos_de_veiculo_validos_sao_aceitos[BITREM]` |
| CT-032 | RN04 | Partição de equivalência | P0 | tipo 'MOTO' | 422, campo tipo_veiculo |  | `tests/test_cotacao_validacao.py::test_tipo_de_veiculo_inexistente_retorna_422[MOTO]` |
| CT-033 | RN04 | Partição de equivalência | P0 | tipo '' | 422, campo tipo_veiculo |  | `tests/test_cotacao_validacao.py::test_tipo_de_veiculo_inexistente_retorna_422[]` |
| CT-034 | RN04 | Partição de equivalência | P0 | tipo 'CAMINHAO' | 422, campo tipo_veiculo |  | `tests/test_cotacao_validacao.py::test_tipo_de_veiculo_inexistente_retorna_422[CAMINHAO]` |
| CT-035 | RN04 | Valor-limite | P0 | peso 0 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_zero_ou_negativo_retorna_422[0]` |
| CT-036 | RN04 | Valor-limite | P0 | peso -1 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_zero_ou_negativo_retorna_422[-1]` |
| CT-037 | RN04 | Valor-limite | P0 | peso 1 | 200 |  | `tests/test_cotacao_validacao.py::test_peso_minimo_de_1_kg_e_aceito` |
| CT-038 | RN04 | Valor-limite | P0 | VUC, peso 3000−1 | 200 |  | `tests/test_cotacao_validacao.py::test_peso_um_abaixo_da_carga_maxima_e_aceito[VUC-3000]` |
| CT-039 | RN04 | Valor-limite | P0 | TOCO, peso 6000−1 | 200 |  | `tests/test_cotacao_validacao.py::test_peso_um_abaixo_da_carga_maxima_e_aceito[TOCO-6000]` |
| CT-040 | RN04 | Valor-limite | P0 | TRUCK, peso 14000−1 | 200 |  | `tests/test_cotacao_validacao.py::test_peso_um_abaixo_da_carga_maxima_e_aceito[TRUCK-14000]` |
| CT-041 | RN04 | Valor-limite | P0 | CARRETA, peso 33000−1 | 200 |  | `tests/test_cotacao_validacao.py::test_peso_um_abaixo_da_carga_maxima_e_aceito[CARRETA-33000]` |
| CT-042 | RN04 | Valor-limite | P0 | BITREM, peso 45000−1 | 200 |  | `tests/test_cotacao_validacao.py::test_peso_um_abaixo_da_carga_maxima_e_aceito[BITREM-45000]` |
| CT-043 | RN04 | Valor-limite | P0 | VUC, peso 3000 | 200 | DEF-05 | `tests/test_cotacao_validacao.py::test_peso_igual_a_carga_maxima_e_aceito[VUC-3000]` |
| CT-044 | RN04 | Valor-limite | P0 | TOCO, peso 6000 | 200 | DEF-05 | `tests/test_cotacao_validacao.py::test_peso_igual_a_carga_maxima_e_aceito[TOCO-6000]` |
| CT-045 | RN04 | Valor-limite | P0 | TRUCK, peso 14000 | 200 | DEF-05 | `tests/test_cotacao_validacao.py::test_peso_igual_a_carga_maxima_e_aceito[TRUCK-14000]` |
| CT-046 | RN04 | Valor-limite | P0 | CARRETA, peso 33000 | 200 | DEF-05 | `tests/test_cotacao_validacao.py::test_peso_igual_a_carga_maxima_e_aceito[CARRETA-33000]` |
| CT-047 | RN04 | Valor-limite | P0 | BITREM, peso 45000 | 200 | DEF-05 | `tests/test_cotacao_validacao.py::test_peso_igual_a_carga_maxima_e_aceito[BITREM-45000]` |
| CT-048 | RN04 | Valor-limite | P0 | VUC, peso 3000+1 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_acima_da_carga_maxima_retorna_422[VUC-3000]` |
| CT-049 | RN04 | Valor-limite | P0 | TOCO, peso 6000+1 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_acima_da_carga_maxima_retorna_422[TOCO-6000]` |
| CT-050 | RN04 | Valor-limite | P0 | TRUCK, peso 14000+1 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_acima_da_carga_maxima_retorna_422[TRUCK-14000]` |
| CT-051 | RN04 | Valor-limite | P0 | CARRETA, peso 33000+1 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_acima_da_carga_maxima_retorna_422[CARRETA-33000]` |
| CT-052 | RN04 | Valor-limite | P0 | BITREM, peso 45000+1 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_acima_da_carga_maxima_retorna_422[BITREM-45000]` |
| CT-053 | RN04, §5 | Partição de equivalência | P0 | peso 10.5 | 422, campo peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_peso_nao_inteiro_retorna_422` |
| CT-054 | RN05 | Valor-limite | P0 | distância 1 | 200 |  | `tests/test_cotacao_validacao.py::test_distancia_dentro_da_faixa_e_aceita[1]` |
| CT-055 | RN05 | Valor-limite | P0 | distância 1.0 | 200 |  | `tests/test_cotacao_validacao.py::test_distancia_dentro_da_faixa_e_aceita[1.0]` |
| CT-056 | RN05 | Valor-limite | P0 | distância 10.5 | 200 |  | `tests/test_cotacao_validacao.py::test_distancia_dentro_da_faixa_e_aceita[10.5]` |
| CT-057 | RN05 | Valor-limite | P0 | distância 2999.9 | 200 |  | `tests/test_cotacao_validacao.py::test_distancia_dentro_da_faixa_e_aceita[2999.9]` |
| CT-058 | RN05 | Valor-limite | P0 | distância 3000 | 200 |  | `tests/test_cotacao_validacao.py::test_distancia_dentro_da_faixa_e_aceita[3000]` |
| CT-059 | RN05 | Valor-limite | P0 | distância 0 | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_invalida_retorna_422[zero]` |
| CT-060 | RN05 | Valor-limite | P0 | distância 0.9 | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_invalida_retorna_422[0.9-abaixo-do-minimo]` |
| CT-061 | RN05 | Valor-limite | P0 | distância -1 | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_invalida_retorna_422[negativa]` |
| CT-062 | RN05 | Valor-limite | P0 | distância 3000.1 | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_invalida_retorna_422[3000.1-acima-do-maximo]` |
| CT-063 | RN05 | Valor-limite | P0 | distância 3001 | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_invalida_retorna_422[3001]` |
| CT-064 | RN05 | Valor-limite | P0 | distância 10.55 | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_invalida_retorna_422[duas-casas]` |
| CT-065 | RN05 | Valor-limite | P0 | distância 1.01 | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_invalida_retorna_422[1.01-duas-casas]` |
| CT-066 | RN05, §5 | Partição de equivalência | P0 | distância "cem" | 422, campo distancia_km |  | `tests/test_cotacao_validacao.py::test_distancia_nao_numerica_retorna_422` |
| CT-067 | RF01 | Valor-limite | P0 | praças 0 | 200 |  | `tests/test_cotacao_validacao.py::test_pracas_dentro_da_faixa_sao_aceitas[0]` |
| CT-068 | RF01 | Valor-limite | P0 | praças 1 | 200 |  | `tests/test_cotacao_validacao.py::test_pracas_dentro_da_faixa_sao_aceitas[1]` |
| CT-069 | RF01 | Valor-limite | P0 | praças 49 | 200 |  | `tests/test_cotacao_validacao.py::test_pracas_dentro_da_faixa_sao_aceitas[49]` |
| CT-070 | RF01 | Valor-limite | P0 | praças 50 | 200 |  | `tests/test_cotacao_validacao.py::test_pracas_dentro_da_faixa_sao_aceitas[50]` |
| CT-071 | RF01 | Valor-limite | P0 | praças -1 | 422, campo pracas_pedagio |  | `tests/test_cotacao_validacao.py::test_pracas_fora_da_faixa_retornam_422[-1]` |
| CT-072 | RF01 | Valor-limite | P0 | praças 51 | 422, campo pracas_pedagio |  | `tests/test_cotacao_validacao.py::test_pracas_fora_da_faixa_retornam_422[51]` |
| CT-073 | RF01, §5 | Partição de equivalência | P0 | cotação sem tipo_veiculo | 422, erro em tipo_veiculo |  | `tests/test_cotacao_validacao.py::test_campo_obrigatorio_ausente_retorna_422[tipo_veiculo]` |
| CT-074 | RF01, §5 | Partição de equivalência | P0 | cotação sem distancia_km | 422, erro em distancia_km |  | `tests/test_cotacao_validacao.py::test_campo_obrigatorio_ausente_retorna_422[distancia_km]` |
| CT-075 | RF01, §5 | Partição de equivalência | P0 | cotação sem peso_carga_kg | 422, erro em peso_carga_kg |  | `tests/test_cotacao_validacao.py::test_campo_obrigatorio_ausente_retorna_422[peso_carga_kg]` |
| CT-076 | §5 | Partição de equivalência | P0 | distância 0, peso 0, praças 51 | 422 com exatamente distancia_km, peso_carga_kg, pracas_pedagio |  | `tests/test_cotacao_validacao.py::test_uma_entrada_de_erro_por_campo_invalido` |
| CT-077 | RN11, RF01 | Partição de equivalência | P0 | cotação com carga perigosa | 200 (premissa AMB-06) |  | `tests/test_cotacao_validacao.py::test_cotacao_com_carga_perigosa_nao_exige_mopp` |
| CT-078 | RN04 | Partição de equivalência | P0 | tipo MOTO | 422, campo tipo_veiculo |  | `tests/test_exemplo.py::test_tipo_de_veiculo_inexistente` |

## Agendamento

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-079 | RF02, RN01, RN02 | Contrato | P0 | viagem padrão, placa ABC-1234, 2 praças | 201; id, AGENDADA, placa ABC1234, CPF 52998224725, padrões false, 530.00/44.40/574.40 |  | `tests/test_viagem_agendamento.py::test_agendamento_valido_retorna_201_com_a_viagem` |
| CT-080 | RF02 | Contrato | P0 | viagem padrão | criada_em começa com 2026-03-10 |  | `tests/test_viagem_agendamento.py::test_criada_em_usa_o_relogio_do_sistema` |
| CT-081 | RF02 | Contrato | P0 | 2 viagens | id2 = id1 + 1 |  | `tests/test_viagem_agendamento.py::test_ids_sao_sequenciais` |
| CT-082 | RF02, RN06, RN07 | Contrato | P0 | mesma entrada em cotação e viagem | valores iguais; total 3080.00 |  | `tests/test_viagem_agendamento.py::test_valores_do_agendamento_iguais_aos_da_cotacao` |
| CT-083 | RF02, §5 | Partição de equivalência | P0 | viagem sem tipo_veiculo | 422, erro em tipo_veiculo |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[tipo_veiculo]` |
| CT-084 | RF02, §5 | Partição de equivalência | P0 | viagem sem distancia_km | 422, erro em distancia_km |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[distancia_km]` |
| CT-085 | RF02, §5 | Partição de equivalência | P0 | viagem sem peso_carga_kg | 422, erro em peso_carga_kg |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[peso_carga_kg]` |
| CT-086 | RF02, §5 | Partição de equivalência | P0 | viagem sem placa | 422, erro em placa |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[placa]` |
| CT-087 | RF02, §5 | Partição de equivalência | P0 | viagem sem motorista_nome | 422, erro em motorista_nome |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[motorista_nome]` |
| CT-088 | RF02, §5 | Partição de equivalência | P0 | viagem sem motorista_cpf | 422, erro em motorista_cpf |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[motorista_cpf]` |
| CT-089 | RF02, §5 | Partição de equivalência | P0 | viagem sem origem | 422, erro em origem |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[origem]` |
| CT-090 | RF02, §5 | Partição de equivalência | P0 | viagem sem destino | 422, erro em destino |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[destino]` |
| CT-091 | RF02, §5 | Partição de equivalência | P0 | viagem sem data_partida | 422, erro em data_partida |  | `tests/test_viagem_agendamento.py::test_campo_obrigatorio_ausente_retorna_422[data_partida]` |
| CT-092 | RF02 | Partição de equivalência | P0 | placa inválida; GET /viagens | total_itens 0 |  | `tests/test_viagem_agendamento.py::test_agendamento_invalido_nao_cria_viagem` |
| CT-093 | RF03 | Partição de equivalência | P0 + 1 viagem padrão criada | GET /viagens/{id} | 200, corpo igual ao criado |  | `tests/test_viagem_agendamento.py::test_consultar_viagem_existente` |
| CT-094 | RF03 | Partição de equivalência | P0 | GET /viagens/1 | 404 |  | `tests/test_viagem_agendamento.py::test_consultar_viagem_inexistente_retorna_404[1]` |
| CT-095 | RF03 | Partição de equivalência | P0 | GET /viagens/999 | 404 |  | `tests/test_viagem_agendamento.py::test_consultar_viagem_inexistente_retorna_404[999]` |

## Validação da viagem

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-096 | RN01 | Partição de equivalência | P0 | placa 'ABC1234' | 201, armazenada ABC1234 |  | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada[antiga]` |
| CT-097 | RN01 | Partição de equivalência | P0 | placa 'ABC-1234' | 201, armazenada ABC1234 |  | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada[antiga-com-hifen]` |
| CT-098 | RN01 | Partição de equivalência | P0 | placa '  ABC1234  ' | 201, armazenada ABC1234 |  | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada[espacos-nas-pontas]` |
| CT-099 | RN01 | Partição de equivalência | P0 | placa 'ABC1D23' | 201, armazenada ABC1D23 |  | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada[mercosul]` |
| CT-100 | RN01 | Partição de equivalência | P0 | placa 'abc1234' | 201, armazenada ABC1234 | DEF-06 | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada[antiga-minuscula]` |
| CT-101 | RN01 | Partição de equivalência | P0 | placa 'abc1d23' | 201, armazenada ABC1D23 | DEF-06 | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada[mercosul-minuscula]` |
| CT-102 | RN01 | Partição de equivalência | P0 | placa ' abc-1234 ' | 201, armazenada ABC1234 | DEF-06 | `tests/test_viagem_validacao.py::test_placa_valida_e_aceita_e_normalizada[minuscula-hifen-espacos]` |
| CT-103 | RN01 | Partição de equivalência | P0 | placa '' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[]` |
| CT-104 | RN01 | Partição de equivalência | P0 | placa 'AB12345' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[AB12345]` |
| CT-105 | RN01 | Partição de equivalência | P0 | placa 'ABCD123' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[ABCD123]` |
| CT-106 | RN01 | Partição de equivalência | P0 | placa 'ABC123' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[ABC123]` |
| CT-107 | RN01 | Partição de equivalência | P0 | placa 'ABC12345' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[ABC12345]` |
| CT-108 | RN01 | Partição de equivalência | P0 | placa '1BC1234' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[1BC1234]` |
| CT-109 | RN01 | Partição de equivalência | P0 | placa 'ABC1DD3' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[ABC1DD3]` |
| CT-110 | RN01 | Partição de equivalência | P0 | placa 'ABC12D3' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[ABC12D3]` |
| CT-111 | RN01 | Partição de equivalência | P0 | placa 'ABC 1234' | 422, só campo placa |  | `tests/test_viagem_validacao.py::test_placa_invalida_retorna_422[ABC 1234]` |
| CT-112 | RN02 | Partição de equivalência | P0 | CPF 529.982.247-25 | 201, armazenado 52998224725 |  | `tests/test_viagem_validacao.py::test_cpf_valido_e_aceito_e_armazenado_so_com_digitos[com-pontuacao]` |
| CT-113 | RN02 | Partição de equivalência | P0 | CPF 52998224725 | 201, armazenado 52998224725 |  | `tests/test_viagem_validacao.py::test_cpf_valido_e_aceito_e_armazenado_so_com_digitos[sem-pontuacao]` |
| CT-114 | RN02 | Partição de equivalência | P0 | CPF 111.444.777-35 | 201, armazenado 11144477735 |  | `tests/test_viagem_validacao.py::test_cpf_valido_e_aceito_e_armazenado_so_com_digitos[outro-valido]` |
| CT-115 | RN02 | Partição de equivalência | P0 | CPF 123.457.022-06 | 201, armazenado 12345702206 | DEF-08 | `tests/test_viagem_validacao.py::test_cpf_valido_e_aceito_e_armazenado_so_com_digitos[dv1-zero-por-resto-10]` |
| CT-116 | RN02 | Partição de equivalência | P0 | CPF 123.456.826-80 | 201, armazenado 12345682680 | DEF-08 | `tests/test_viagem_validacao.py::test_cpf_valido_e_aceito_e_armazenado_so_com_digitos[dv2-zero-por-resto-10]` |
| CT-117 | RN02 | Partição de equivalência | P0 | CPF '529.982.247-24' | 422, só campo motorista_cpf |  | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[529.982.247-24]` |
| CT-118 | RN02 | Partição de equivalência | P0 | CPF '529.982.247-15' | 422, só campo motorista_cpf |  | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[529.982.247-15]` |
| CT-119 | RN02 | Partição de equivalência | P0 | CPF '5299822472' | 422, só campo motorista_cpf |  | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[5299822472]` |
| CT-120 | RN02 | Partição de equivalência | P0 | CPF '529982247250' | 422, só campo motorista_cpf |  | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[529982247250]` |
| CT-121 | RN02 | Partição de equivalência | P0 | CPF 'abc.def.ghi-jk' | 422, só campo motorista_cpf |  | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[abc.def.ghi-jk]` |
| CT-122 | RN02 | Partição de equivalência | P0 | CPF '' | 422, só campo motorista_cpf |  | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[]` |
| CT-123 | RN02 | Partição de equivalência | P0 | CPF '111.111.111-11' | 422, só campo motorista_cpf | DEF-07 | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[111.111.111-11]` |
| CT-124 | RN02 | Partição de equivalência | P0 | CPF '000.000.000-00' | 422, só campo motorista_cpf | DEF-07 | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[000.000.000-00]` |
| CT-125 | RN02 | Partição de equivalência | P0 | CPF '99999999999' | 422, só campo motorista_cpf | DEF-07 | `tests/test_viagem_validacao.py::test_cpf_invalido_retorna_422[99999999999]` |
| CT-126 | RN03 | Valor-limite | P0 | nome com 1 caracteres | 201 |  | `tests/test_viagem_validacao.py::test_nome_do_motorista_valido[1-caractere]` |
| CT-127 | RN03 | Valor-limite | P0 | nome com 100 caracteres | 201 |  | `tests/test_viagem_validacao.py::test_nome_do_motorista_valido[100-caracteres]` |
| CT-128 | RN03 | Valor-limite | P0 | nome com 100 caracteres (com espaços nas pontas) | 201 |  | `tests/test_viagem_validacao.py::test_nome_do_motorista_valido[100-com-espacos-nas-pontas]` |
| CT-129 | RN03 | Valor-limite | P0 | nome com 5 caracteres (com espaços nas pontas) | 201 |  | `tests/test_viagem_validacao.py::test_nome_do_motorista_valido[espacos-nas-pontas]` |
| CT-130 | RN03 | Valor-limite | P0 | nome vazio | 422, só motorista_nome |  | `tests/test_viagem_validacao.py::test_nome_do_motorista_invalido_retorna_422[vazio]` |
| CT-131 | RN03 | Valor-limite | P0 | nome só espaços | 422, só motorista_nome |  | `tests/test_viagem_validacao.py::test_nome_do_motorista_invalido_retorna_422[so-espacos]` |
| CT-132 | RN03 | Valor-limite | P0 | nome com 101 caracteres | 422, só motorista_nome |  | `tests/test_viagem_validacao.py::test_nome_do_motorista_invalido_retorna_422[101-caracteres]` |
| CT-133 | RN03 | Partição de equivalência | P0 | origem = '' | 422, erro em origem |  | `tests/test_viagem_validacao.py::test_origem_ou_destino_vazio_retorna_422[vazio-origem]` |
| CT-134 | RN03 | Partição de equivalência | P0 | destino = '' | 422, erro em destino |  | `tests/test_viagem_validacao.py::test_origem_ou_destino_vazio_retorna_422[vazio-destino]` |
| CT-135 | RN03 | Partição de equivalência | P0 | origem = '   ' | 422, erro em origem |  | `tests/test_viagem_validacao.py::test_origem_ou_destino_vazio_retorna_422[so-espacos-origem]` |
| CT-136 | RN03 | Partição de equivalência | P0 | destino = '   ' | 422, erro em destino |  | `tests/test_viagem_validacao.py::test_origem_ou_destino_vazio_retorna_422[so-espacos-destino]` |
| CT-137 | RN03 | Partição de equivalência | P0 | origem Recife, destino 'Recife' | 422, só destino |  | `tests/test_viagem_validacao.py::test_destino_igual_a_origem_sem_distinguir_maiusculas_retorna_422[Recife]` |
| CT-138 | RN03 | Partição de equivalência | P0 | origem Recife, destino 'recife' | 422, só destino |  | `tests/test_viagem_validacao.py::test_destino_igual_a_origem_sem_distinguir_maiusculas_retorna_422[recife]` |
| CT-139 | RN03 | Partição de equivalência | P0 | origem Recife, destino 'RECIFE' | 422, só destino |  | `tests/test_viagem_validacao.py::test_destino_igual_a_origem_sem_distinguir_maiusculas_retorna_422[RECIFE]` |
| CT-140 | §5 | Partição de equivalência | P0 | placa X, CPF 123, nome vazio, peso 0 | 422 com exatamente esses 4 campos |  | `tests/test_viagem_validacao.py::test_varios_campos_invalidos_geram_uma_entrada_por_campo` |

## Carga perigosa (RN11)

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-141 | RN11 | Tabela de decisão | P0 | perigosa false, MOPP omitido | 201 |  | `tests/test_viagem_validacao.py::test_carga_comum_nao_exige_mopp[mopp-omitido]` |
| CT-142 | RN11 | Tabela de decisão | P0 | perigosa false, MOPP false | 201 |  | `tests/test_viagem_validacao.py::test_carga_comum_nao_exige_mopp[mopp-false]` |
| CT-143 | RN11 | Tabela de decisão | P0 | perigosa false, MOPP true | 201 |  | `tests/test_viagem_validacao.py::test_carga_comum_nao_exige_mopp[mopp-true]` |
| CT-144 | RN11 | Tabela de decisão | P0 | perigosa true, MOPP true | 201 |  | `tests/test_viagem_validacao.py::test_carga_perigosa_com_mopp_e_aceita` |
| CT-145 | RN11 | Tabela de decisão | P0 | perigosa true, MOPP false | 422, só motorista_mopp |  | `tests/test_viagem_validacao.py::test_carga_perigosa_sem_mopp_retorna_422` |
| CT-146 | RN11, RF02 | Tabela de decisão | P0 | perigosa true, MOPP omitido (padrão false) | 422, só motorista_mopp | DEF-11 | `tests/test_viagem_validacao.py::test_carga_perigosa_com_mopp_omitido_retorna_422` |

## Datas

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-147 | RN08 | Valor-limite | P0 | partida hoje+0 | 201 |  | `tests/test_viagem_datas.py::test_data_de_partida_dentro_da_janela_e_aceita[hoje]` |
| CT-148 | RN08 | Valor-limite | P0 | partida hoje+1 | 201 |  | `tests/test_viagem_datas.py::test_data_de_partida_dentro_da_janela_e_aceita[amanha]` |
| CT-149 | RN08 | Valor-limite | P0 | partida hoje+45 | 201 |  | `tests/test_viagem_datas.py::test_data_de_partida_dentro_da_janela_e_aceita[meio-da-janela]` |
| CT-150 | RN08 | Valor-limite | P0 | partida hoje+89 | 201 |  | `tests/test_viagem_datas.py::test_data_de_partida_dentro_da_janela_e_aceita[hoje+89]` |
| CT-151 | RN08 | Valor-limite | P0 | partida hoje+90 | 201 | DEF-09 | `tests/test_viagem_datas.py::test_data_de_partida_dentro_da_janela_e_aceita[hoje+90]` |
| CT-152 | RN08 | Valor-limite | P0 | partida hoje-1 | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_fora_da_janela_retorna_422[ontem]` |
| CT-153 | RN08 | Valor-limite | P0 | partida hoje-30 | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_fora_da_janela_retorna_422[mes-passado]` |
| CT-154 | RN08 | Valor-limite | P0 | partida hoje+91 | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_fora_da_janela_retorna_422[hoje+91]` |
| CT-155 | RN08 | Valor-limite | P0 | partida hoje+365 | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_fora_da_janela_retorna_422[ano-que-vem]` |
| CT-156 | RN08, §2 | Partição de equivalência | P0 | partida '10/03/2026' | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_em_formato_invalido_retorna_422[10/03/2026]` |
| CT-157 | RN08, §2 | Partição de equivalência | P0 | partida '2026-02-30' | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_em_formato_invalido_retorna_422[2026-02-30]` |
| CT-158 | RN08, §2 | Partição de equivalência | P0 | partida 'amanha' | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_em_formato_invalido_retorna_422[amanha]` |
| CT-159 | RN08, §2 | Partição de equivalência | P0 | partida '' | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_data_de_partida_em_formato_invalido_retorna_422[]` |
| CT-160 | RN08, §2 fuso | Valor-limite | Relógio 10/03/2026 22h Recife (01h UTC 11/03) | partida 2026-03-10 | 201 | DEF-10 | `tests/test_viagem_datas.py::test_as_22h_em_recife_partida_hoje_e_aceita` |
| CT-161 | RN08, §2 fuso | Valor-limite | idem | partida 2026-03-09 | 422, campo data_partida |  | `tests/test_viagem_datas.py::test_as_22h_em_recife_partida_ontem_e_rejeitada` |
| CT-162 | RN08, §2 fuso | Valor-limite | idem | partida 2026-03-11 | 201 |  | `tests/test_viagem_datas.py::test_as_22h_em_recife_partida_amanha_e_aceita` |

## Disponibilidade

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-163 | RN10 | Tabela de decisão | P0 + viagem AGENDADA do CPF_1 em hoje+5 | 2ª viagem CPF_1, hoje+5 | 409, campo motorista_cpf |  | `tests/test_disponibilidade.py::test_mesmo_motorista_mesma_data_com_viagem_agendada_retorna_409` |
| CT-164 | RN10 | Tabela de decisão | idem | 2ª viagem em conflito; GET /viagens | total_itens 1 |  | `tests/test_disponibilidade.py::test_conflito_nao_cria_a_segunda_viagem` |
| CT-165 | RN10, RN02 | Tabela de decisão | P0 + viagem com 529.982.247-25 | 2ª viagem com 52998224725, mesma data | 409 |  | `tests/test_disponibilidade.py::test_cpf_e_comparado_normalizado` |
| CT-166 | RN10 | Tabela de decisão | P0 + viagem CPF_1 hoje+5 | CPF_1, hoje+6 | 201 |  | `tests/test_disponibilidade.py::test_mesmo_motorista_em_outra_data_e_aceito` |
| CT-167 | RN10 | Tabela de decisão | P0 + viagem CPF_1 hoje+5 | CPF_2, hoje+5 | 201 |  | `tests/test_disponibilidade.py::test_outro_motorista_na_mesma_data_e_aceito` |
| CT-168 | RN10 | Tabela de decisão | P0 + viagem CPF_1 hoje+5 levada por EM_TRANSITO | 2ª viagem CPF_1, hoje+5 | 409 | DEF-13 | `tests/test_disponibilidade.py::test_status_da_primeira_viagem_define_se_ha_conflito[primeira-em-transito-bloqueia]` |
| CT-169 | RN10 | Tabela de decisão | P0 + viagem CPF_1 hoje+5 levada por CANCELADA | 2ª viagem CPF_1, hoje+5 | 201 |  | `tests/test_disponibilidade.py::test_status_da_primeira_viagem_define_se_ha_conflito[primeira-cancelada-libera]` |
| CT-170 | RN10 | Tabela de decisão | P0 + viagem CPF_1 hoje+5 levada por EM_TRANSITO → ENTREGUE | 2ª viagem CPF_1, hoje+5 | 201 |  | `tests/test_disponibilidade.py::test_status_da_primeira_viagem_define_se_ha_conflito[primeira-entregue-libera]` |
| CT-171 | RN10 | Tabela de decisão | P0 + viagem CPF_1 hoje+5 | 2ª viagem em conflito e peso 0 | 422, só peso_carga_kg |  | `tests/test_disponibilidade.py::test_validacao_tem_precedencia_sobre_conflito` |

## Status

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-172 | RN09, RF05 | Transição de estados | P0 + viagem em AGENDADA | PATCH CANCELADA | 200; status CANCELADA (também no GET) |  | `tests/test_status.py::test_transicao_permitida_retorna_200[AGENDADA-CANCELADA]` |
| CT-173 | RN09, RF05 | Transição de estados | P0 + viagem em AGENDADA | PATCH EM_TRANSITO | 200; status EM_TRANSITO (também no GET) |  | `tests/test_status.py::test_transicao_permitida_retorna_200[AGENDADA-EM_TRANSITO]` |
| CT-174 | RN09, RF05 | Transição de estados | P0 + viagem em EM_TRANSITO | PATCH ENTREGUE | 200; status ENTREGUE (também no GET) |  | `tests/test_status.py::test_transicao_permitida_retorna_200[EM_TRANSITO-ENTREGUE]` |
| CT-175 | RN09, RF05 | Transição de estados | P0 + viagem em AGENDADA | PATCH AGENDADA | 409, campo status; status continua AGENDADA |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[AGENDADA->AGENDADA]` |
| CT-176 | RN09, RF05 | Transição de estados | P0 + viagem em AGENDADA | PATCH ENTREGUE | 409, campo status; status continua AGENDADA |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[AGENDADA->ENTREGUE]` |
| CT-177 | RN09, RF05 | Transição de estados | P0 + viagem em EM_TRANSITO | PATCH AGENDADA | 409, campo status; status continua EM_TRANSITO |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[EM_TRANSITO->AGENDADA]` |
| CT-178 | RN09, RF05 | Transição de estados | P0 + viagem em EM_TRANSITO | PATCH EM_TRANSITO | 409, campo status; status continua EM_TRANSITO |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[EM_TRANSITO->EM_TRANSITO]` |
| CT-179 | RN09, RF05 | Transição de estados | P0 + viagem em EM_TRANSITO | PATCH CANCELADA | 409, campo status; status continua EM_TRANSITO | DEF-12 | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[EM_TRANSITO->CANCELADA]` |
| CT-180 | RN09, RF05 | Transição de estados | P0 + viagem em ENTREGUE | PATCH AGENDADA | 409, campo status; status continua ENTREGUE |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[ENTREGUE->AGENDADA]` |
| CT-181 | RN09, RF05 | Transição de estados | P0 + viagem em ENTREGUE | PATCH EM_TRANSITO | 409, campo status; status continua ENTREGUE |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[ENTREGUE->EM_TRANSITO]` |
| CT-182 | RN09, RF05 | Transição de estados | P0 + viagem em ENTREGUE | PATCH ENTREGUE | 409, campo status; status continua ENTREGUE |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[ENTREGUE->ENTREGUE]` |
| CT-183 | RN09, RF05 | Transição de estados | P0 + viagem em ENTREGUE | PATCH CANCELADA | 409, campo status; status continua ENTREGUE |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[ENTREGUE->CANCELADA]` |
| CT-184 | RN09, RF05 | Transição de estados | P0 + viagem em CANCELADA | PATCH AGENDADA | 409, campo status; status continua CANCELADA |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[CANCELADA->AGENDADA]` |
| CT-185 | RN09, RF05 | Transição de estados | P0 + viagem em CANCELADA | PATCH EM_TRANSITO | 409, campo status; status continua CANCELADA |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[CANCELADA->EM_TRANSITO]` |
| CT-186 | RN09, RF05 | Transição de estados | P0 + viagem em CANCELADA | PATCH ENTREGUE | 409, campo status; status continua CANCELADA |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[CANCELADA->ENTREGUE]` |
| CT-187 | RN09, RF05 | Transição de estados | P0 + viagem em CANCELADA | PATCH CANCELADA | 409, campo status; status continua CANCELADA |  | `tests/test_status.py::test_transicao_nao_permitida_retorna_409_e_mantem_status[CANCELADA->CANCELADA]` |
| CT-188 | RF05 | Partição de equivalência | P0 | PATCH /viagens/999/status | 404 |  | `tests/test_status.py::test_alterar_status_de_viagem_inexistente_retorna_404` |
| CT-189 | RF05 | Partição de equivalência | P0 + 1 viagem padrão criada | PATCH status 'XPTO' | 422, campo status | DEF-16 | `tests/test_status.py::test_status_inexistente_retorna_422[XPTO]` |
| CT-190 | RF05 | Partição de equivalência | P0 + 1 viagem padrão criada | PATCH status 'em_transito' | 422, campo status | DEF-16 | `tests/test_status.py::test_status_inexistente_retorna_422[em_transito]` |
| CT-191 | RF05 | Partição de equivalência | P0 + 1 viagem padrão criada | PATCH status '' | 422, campo status | DEF-16 | `tests/test_status.py::test_status_inexistente_retorna_422[]` |
| CT-192 | RF05, §5 | Partição de equivalência | P0 + 1 viagem padrão criada | PATCH com corpo JSON vazio | 422, campo status |  | `tests/test_status.py::test_corpo_sem_status_retorna_422` |

## Listagem

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-193 | RF04 | Contrato | P0 | GET /viagens | itens [], pagina 1, tamanho 10, totais 0 |  | `tests/test_listagem.py::test_lista_vazia` |
| CT-194 | RF04 | Partição de equivalência | P0 + 4 viagens (datas +3, +1, +2, +1) | GET /viagens | ordem por data, empate por id |  | `tests/test_listagem.py::test_ordenacao_por_data_de_partida_e_depois_por_id` |
| CT-195 | RF04 | Partição de equivalência | P0 + 3 viagens (CANCELADA, EM_TRANSITO, AGENDADA) | ?status=CANCELADA | só a cancelada |  | `tests/test_listagem.py::test_filtro_por_status` |
| CT-196 | RF04 | Partição de equivalência | P0 | ?status=PERDIDA | 422, campo status |  | `tests/test_listagem.py::test_filtro_por_status_inexistente_retorna_422` |
| CT-197 | RF04, RN01 | Partição de equivalência | P0 + viagens ABC1234 e XYZ9876 | ?placa='ABC1234' | só a viagem ABC1234 |  | `tests/test_listagem.py::test_filtro_por_placa[normalizada]` |
| CT-198 | RF04, RN01 | Partição de equivalência | P0 + viagens ABC1234 e XYZ9876 | ?placa='ABC-1234' | só a viagem ABC1234 | DEF-14 | `tests/test_listagem.py::test_filtro_por_placa[com-hifen]` |
| CT-199 | RF04, RN01 | Partição de equivalência | P0 + viagens ABC1234 e XYZ9876 | ?placa='  ABC1234 ' | só a viagem ABC1234 | DEF-14 | `tests/test_listagem.py::test_filtro_por_placa[com-espacos]` |
| CT-200 | RF04 | Partição de equivalência | P0 + 2 ABC1234 (1 cancelada) + 1 XYZ9876 | ?placa=ABC1234&status=AGENDADA | só a ABC1234 agendada |  | `tests/test_listagem.py::test_filtros_combinados_status_e_placa` |
| CT-201 | RF04 | Valor-limite | P0 + 10 viagens | ?tamanho=10 | total_paginas 1 |  | `tests/test_listagem.py::test_total_de_paginas[10-em-10]` |
| CT-202 | RF04 | Valor-limite | P0 + 20 viagens | ?tamanho=10 | total_paginas 2 |  | `tests/test_listagem.py::test_total_de_paginas[20-em-10]` |
| CT-203 | RF04 | Valor-limite | P0 + 3 viagens | ?tamanho=1 | total_paginas 3 |  | `tests/test_listagem.py::test_total_de_paginas[3-em-1]` |
| CT-204 | RF04 | Valor-limite | P0 + 1 viagens | ?tamanho=10 | total_paginas 1 | DEF-15 | `tests/test_listagem.py::test_total_de_paginas[1-em-10]` |
| CT-205 | RF04 | Valor-limite | P0 + 11 viagens | ?tamanho=10 | total_paginas 2 | DEF-15 | `tests/test_listagem.py::test_total_de_paginas[11-em-10]` |
| CT-206 | RF04 | Valor-limite | P0 + 23 viagens | ?tamanho=10 | total_paginas 3 | DEF-15 | `tests/test_listagem.py::test_total_de_paginas[23-em-10]` |
| CT-207 | RF04 | Valor-limite | P0 + 23 viagens | ?pagina=3&tamanho=10 | itens 21 a 23 |  | `tests/test_listagem.py::test_paginacao_devolve_a_fatia_correta` |
| CT-208 | RF04 | Valor-limite | P0 + 2 viagens | ?pagina=5 | 200, itens [], total_itens 2 (AMB-21) |  | `tests/test_listagem.py::test_pagina_alem_da_ultima_retorna_lista_vazia` |
| CT-209 | RF04 | Valor-limite | P0 | ?tamanho=1 | 200 |  | `tests/test_listagem.py::test_tamanho_nos_limites_e_aceito[1]` |
| CT-210 | RF04 | Valor-limite | P0 | ?tamanho=50 | 200 |  | `tests/test_listagem.py::test_tamanho_nos_limites_e_aceito[50]` |
| CT-211 | RF04 | Valor-limite | P0 | {'tamanho': 0} | 422, campo tamanho |  | `tests/test_listagem.py::test_parametros_de_paginacao_invalidos_retornam_422[params0-tamanho]` |
| CT-212 | RF04 | Valor-limite | P0 | {'tamanho': 51} | 422, campo tamanho |  | `tests/test_listagem.py::test_parametros_de_paginacao_invalidos_retornam_422[params1-tamanho]` |
| CT-213 | RF04 | Valor-limite | P0 | {'pagina': 0} | 422, campo pagina |  | `tests/test_listagem.py::test_parametros_de_paginacao_invalidos_retornam_422[params2-pagina]` |
| CT-214 | RF04 | Valor-limite | P0 | {'pagina': 'a'} | 422, campo pagina |  | `tests/test_listagem.py::test_parametros_de_paginacao_invalidos_retornam_422[params3-pagina]` |

## Formato de erro

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-215 | §2 | Contrato | P0 | cotação peso 0 | corpo {"erros":[{campo, mensagem}]} |  | `tests/test_formato_erros.py::test_422_de_regra_de_negocio_segue_formato_padrao` |
| CT-216 | §2, §5 | Contrato | P0 | cotação distância "x" | corpo no formato padrão |  | `tests/test_formato_erros.py::test_422_de_tipo_incompativel_segue_formato_padrao` |
| CT-217 | §2, RF05 | Contrato | P0 + 1 viagem padrão criada | PATCH AGENDADA→ENTREGUE | 409 no formato padrão |  | `tests/test_formato_erros.py::test_409_de_transicao_segue_formato_padrao` |
| CT-218 | §2, RN10 | Contrato | P0 + 1 viagem padrão criada | 2ª viagem mesmo CPF e data | 409 no formato padrão |  | `tests/test_formato_erros.py::test_409_de_conflito_de_motorista_segue_formato_padrao` |
| CT-219 | §2, RF03 | Contrato | P0 | GET /viagens/999 | 404 no formato padrão | DEF-17 | `tests/test_formato_erros.py::test_404_na_consulta_segue_formato_padrao` |
| CT-220 | §2, RF05 | Contrato | P0 | PATCH /viagens/999/status | 404 no formato padrão | DEF-17 | `tests/test_formato_erros.py::test_404_na_alteracao_de_status_segue_formato_padrao` |

## Apoio

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-221 | RF06 | Contrato | API no ar | GET /health | 200, status = ok, versao preenchida |  | `tests/test_exemplo.py::test_health` |
| CT-222 | RF06 | Contrato | API no ar | GET /health | 200, status ok, versao string não vazia |  | `tests/test_formato_erros.py::test_health` |
| CT-223 | RF06 | Contrato | P0 + 1 viagem padrão criada | POST /_teste/reset; GET /viagens | 204; total_itens 0 |  | `tests/test_formato_erros.py::test_reset_retorna_204_e_apaga_viagens` |

## Revisão T6

| ID | Regra | Técnica | Pré-condições | Entrada | Resultado esperado | Defeito | Teste automatizado |
|---|---|---|---|---|---|---|---|
| CT-224 | RN06.2 | Partição de equivalência | P0 | CARRETA, 100 km, perigosa | frete 848.00 | DEF-01 | `tests/test_revisao_ia_corrigido.py::test_frete_carreta_carga_perigosa_corrigido` |
| CT-225 | RF02 | Partição de equivalência | P0 | viagem CARRETA 500 km | 201, AGENDADA, frete 2710.00 |  | `tests/test_revisao_ia_corrigido.py::test_criar_viagem_corrigido` |
| CT-226 | RF04 | Partição de equivalência | P0 + 1 viagem padrão criada | GET /viagens | total 1 com o id criado |  | `tests/test_revisao_ia_corrigido.py::test_listar_viagens_retorna_a_viagem_criada_corrigido` |
| CT-227 | RN09 | Transição de estados | P0 + viagem EM_TRANSITO | PATCH CANCELADA | 409, status mantido | DEF-12 | `tests/test_revisao_ia_corrigido.py::test_cancelar_viagem_em_transito_corrigido` |
| CT-228 | RN01 | Partição de equivalência | P0 | viagem com placa 'ABC1234' | 201 |  | `tests/test_revisao_ia_corrigido.py::test_placas_validas_corrigido[ABC1234]` |
| CT-229 | RN01 | Partição de equivalência | P0 | viagem com placa 'ABC1D23' | 201 |  | `tests/test_revisao_ia_corrigido.py::test_placas_validas_corrigido[ABC1D23]` |
| CT-230 | RN01 | Partição de equivalência | P0 | viagem com placa 'abc1d23' | 201 | DEF-06 | `tests/test_revisao_ia_corrigido.py::test_placas_validas_corrigido[abc1d23]` |
| CT-231 | RN01 | Partição de equivalência | P0 | placa AB12345 | 422, campo placa |  | `tests/test_revisao_ia_corrigido.py::test_placa_invalida_corrigido` |
| CT-232 | RN02 | Partição de equivalência | P0 | CPF 529.982.247-25 | 201, armazenado 52998224725 |  | `tests/test_revisao_ia_corrigido.py::test_cpf_valido_e_aceito_corrigido` |
| CT-233 | RN02 | Partição de equivalência | P0 | CPF 123.456.789-00 | 422, campo motorista_cpf |  | `tests/test_revisao_ia_corrigido.py::test_cpf_com_digito_errado_e_rejeitado_corrigido` |
| CT-234 | RN04 | Valor-limite | P0 | CARRETA peso 33001 | 422, só peso_carga_kg |  | `tests/test_revisao_ia_corrigido.py::test_peso_acima_do_maximo_carreta_corrigido` |
| CT-235 | RN04 | Partição de equivalência | P0 | tipo CAMINHONETE | 422, campo tipo_veiculo |  | `tests/test_revisao_ia_corrigido.py::test_tipo_veiculo_invalido_corrigido` |

## Matriz de rastreabilidade

Cada regra da especificação e os casos que a cobrem. Todas as 17 regras (RF01–RF06, RN01–RN11) têm casos; as seções 2 (convenções e formato de erro) e 5 (validação) também.

| Regra | Nº de casos | Casos | Defeitos encontrados |
|---|---|---|---|
| RF01 | 12 | CT-024, CT-026, CT-067–075, CT-077 | — |
| RF02 | 16 | CT-079–092, CT-146, CT-225 | DEF-11 |
| RF03 | 4 | CT-093–095, CT-219 | DEF-17 |
| RF04 | 23 | CT-193–214, CT-226 | DEF-14, DEF-15 |
| RF05 | 23 | CT-172–192, CT-217, CT-220 | DEF-12, DEF-16, DEF-17 |
| RF06 | 3 | CT-221–223 | — |
| RN01 | 24 | CT-079, CT-096–111, CT-197–199, CT-228–231 | DEF-06, DEF-14 |
| RN02 | 18 | CT-079, CT-112–125, CT-165, CT-232–233 | DEF-07, DEF-08 |
| RN03 | 14 | CT-126–139 | — |
| RN04 | 30 | CT-027–053, CT-078, CT-234–235 | DEF-05 |
| RN05 | 13 | CT-054–066 | — |
| RN06 | 17 | CT-001–014, CT-023, CT-082, CT-224 | DEF-01, DEF-02, DEF-03 |
| RN07 | 10 | CT-015–023, CT-082 | DEF-04 |
| RN08 | 16 | CT-147–162 | DEF-09, DEF-10 |
| RN09 | 17 | CT-172–187, CT-227 | DEF-12 |
| RN10 | 10 | CT-163–171, CT-218 | DEF-13 |
| RN11 | 7 | CT-077, CT-141–146 | DEF-11 |
| §2 | 14 | CT-025, CT-156–162, CT-215–220 | DEF-10, DEF-17 |
| §5 | 18 | CT-053, CT-066, CT-073–076, CT-083–091, CT-140, CT-192, CT-216 | — |
