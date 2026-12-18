# T6 — Revisão dos testes gerados por IA (`revisao_ia/test_gerado_por_ia.py`)

**Veredito do pull request: mudanças solicitadas (não aprovaria).** Os 8 testes passam, mas isso não é sinal de qualidade: 2 deles verificam o comportamento **defeituoso** como se fosse o correto (DEF-01 e DEF-12), 3 não conseguem falhar em nenhuma circunstância e 1 depende da ordem de execução. Na prática, a suíte daria falsa confiança justamente nas regras financeiras e de ciclo de vida.

O arquivo original não foi alterado. As versões corrigidas estão em [`tests/test_revisao_ia_corrigido.py`](../tests/test_revisao_ia_corrigido.py) e rodam na suíte principal.

## Resumo

| # | Teste | Decisão | Problema principal | Categoria |
|---|---|---|---|---|
| 1 | `test_frete_carreta_carga_perigosa` | **Mudar** | Valor esperado (900.00) copia o defeito; a spec dá 848.00 | Oráculo |
| 2 | `test_criar_viagem` | **Mudar** | Aceita 200, 201 **ou 422**: nunca falha | Asserção |
| 3 | `test_listar_viagens_retorna_a_viagem_criada` | **Mudar** | Só passa se o teste 2 rodar antes, no mesmo processo | Isolamento |
| 4 | `test_cancelar_viagem_em_transito` | **Mudar** | Espera 200, mas a RN09 exige 409 | Oráculo |
| 5 | `test_placas_validas` | **Remover e reescrever** | Chama a cotação (que não tem placa) e engole a falha com `try/except` | Asserção, oráculo |
| 6 | `test_cpf_valido_e_aceito` | **Remover e reescrever** | Faz mock da própria função sob teste; o CPF usado é inválido | Oráculo, asserção |
| 7 | `test_peso_maximo_carreta` | **Mudar** | Passa pelo motivo errado (CPF rejeitado pelo DEF-08) e tem data fixa | Determinismo, asserção |
| 8 | `test_tipo_veiculo_invalido` | **Aceitar com ajuste** | Depende da posição do erro na lista | Asserção |

## Problemas transversais (valem para o arquivo todo)

1. **Isolamento: cliente e estado globais.** `client = TestClient(app)` é criado no import do módulo e o repositório nunca é limpo. Viagens criadas por um teste ficam para os seguintes, o que cria dependência de ordem (teste 3) e conflitos de RN10 escondidos (o teste 4 troca o CPF só para fugir do conflito com o teste 2). **Correção:** usar a fixture `client` do `conftest.py`, que limpa o repositório antes e depois de cada teste.
2. **Determinismo: data do sistema.** `VIAGEM_BASE` usa `date.today()`, avaliado uma vez no import, no fuso da máquina e não em `America/Recife`. O teste 7 usa a data fixa `"2026-12-20"`, que deixa de ser válida depois desse dia. **Correção:** fixture `relogio_fixo` (monkeypatch de `app.relogio.agora_utc`) e datas relativas a um "hoje" conhecido (`dia(10)`).
3. **Oráculo: valores tirados do sistema.** Os valores esperados dos testes 1 e 4 coincidem com a resposta atual da API, não com a especificação. Teste de regressão gerado assim "congela" o defeito. **Correção:** calcular o esperado pela spec e deixar a conta no comentário.
4. **Asserções fracas.** Só o status é verificado (às vezes nem isso), sem conferir o campo do erro ou o corpo. Um 422 por outro motivo faz o teste passar. **Correção:** verificar status **e** `campo` do erro (ou os valores do corpo).
5. **Fora da suíte principal.** O arquivo está fora de `testpaths`, então não roda no `pytest` da raiz nem no CI.

## Revisão teste a teste

### 1. `test_frete_carreta_carga_perigosa` — Mudar
- **Oráculo errado.** RN06: componente de distância = 4,90 × 100 = 490,00; adicional de 20% **só sobre esse componente** = 588,00; + carga e descarga 260,00 = **848,00**. O valor 900,00 é (490 + 260) × 1,2, exatamente o cálculo defeituoso (DEF-01). O teste passa porque confirma o defeito.
- **Correção:** esperar `"848.00"` e marcar `xfail(reason="DEF-01: ...")`. Ver `test_frete_carreta_carga_perigosa_corrigido`.

### 2. `test_criar_viagem` — Mudar
- **Asserção que não falha:** `assert r.status_code in (200, 201, 422)` aceita sucesso e erro de validação. RF02 define 201.
- **Determinismo:** depende de `date.today()`; **isolamento:** deixa a viagem no repositório global.
- **Correção:** `assert r.status_code == 201`, conferir `status == "AGENDADA"` e o frete (4,90 × 500 + 260 = 2.710,00). Ver `test_criar_viagem_corrigido`.

### 3. `test_listar_viagens_retorna_a_viagem_criada` — Mudar
- **Isolamento:** não cria a viagem que diz listar. Só passa se o teste 2 rodou antes e se nenhum outro teste criou viagens. Rodado sozinho (`pytest revisao_ia -k listar`) ele falha com `total_itens == 0`.
- **Asserção fraca:** confere a contagem, mas não se o item é a viagem criada.
- **Correção:** criar a viagem no próprio teste e comparar os ids. Ver `test_listar_viagens_retorna_a_viagem_criada_corrigido`.

### 4. `test_cancelar_viagem_em_transito` — Mudar
- **Oráculo invertido:** RN09 diz "só viagens AGENDADA podem ser canceladas". O esperado é **409**, e o status deve continuar `EM_TRANSITO`. O teste afirma 200, documentando o DEF-12 como comportamento correto.
- **Asserções ausentes:** não verifica se a criação deu 201 (se der 422, `viagem['id']` lança `KeyError` e o erro fica confuso) nem se a ida para `EM_TRANSITO` deu 200.
- **Isolamento:** troca o CPF só para não colidir com a viagem do teste 2.
- **Correção:** ver `test_cancelar_viagem_em_transito_corrigido` (409 + `xfail` DEF-12). A tabela completa de transições está em `tests/test_status.py`.

### 5. `test_placas_validas` — Remover e reescrever
- **Não testa placa:** o POST vai para `/cotacoes`, que nem recebe `placa`. O laço envia quatro vezes a mesma cotação.
- **Não falha nunca:** `try/except AssertionError: pass` engole qualquer falha.
- **Oráculo errado:** `"AB12345"` está na lista de válidas, mas não é formato antigo (`AAA9999`) nem Mercosul (`AAA9A99`).
- **Estrutura:** laço em vez de `parametrize`, então uma falha esconderia os outros casos.
- **Correção:** `parametrize` no endpoint `/viagens` com placas válidas (incluindo minúscula, que expõe o DEF-06) e um teste separado para inválidas. Ver `test_placas_validas_corrigido` e `test_placa_invalida_corrigido`; a partição completa está em `tests/test_viagem_validacao.py`.

### 6. `test_cpf_valido_e_aceito` — Remover e reescrever
- **Mock da unidade sob teste:** `patch("app.regras.cpf_valido", return_value=True)` substitui exatamente a validação que o teste diz verificar. O teste só prova que o mock funciona.
- **Dado errado:** `123.456.789-00` é inválido pelo algoritmo da Receita (os DVs corretos são 0 e 9).
- **Asserção ambígua:** `status != 422 or "motorista_cpf" not in str(...)` passa com 201, 409 ou 500.
- **Correção:** sem mock, um CPF válido de verdade (`529.982.247-25`) esperando 201 e o CPF armazenado sem pontuação, mais o caso negativo esperando 422 em `motorista_cpf`. Ver `test_cpf_valido_e_aceito_corrigido` e `test_cpf_com_digito_errado_e_rejeitado_corrigido`.

### 7. `test_peso_maximo_carreta` — Mudar
- **Passa pelo motivo errado:** o CPF `390.533.447-05` é **válido** pela Receita (1º DV vem de resto 10, logo 0; 2º DV = 5), mas a API o rejeita por causa do DEF-08. O 422 vem do CPF, não do peso: se o peso deixasse de ser validado, o teste continuaria verde, e quando o DEF-08 for corrigido o teste passa a depender só do peso, sem ninguém perceber a troca de motivo.
- **Determinismo:** `"data_partida": "2026-12-20"` está fixa; daqui a 90 dias ou depois do dia 20 o 422 também viria da data.
- **Valor-limite incompleto:** testa só 33.001. O limite que importa é 33.000 (aceito pela RN04), que expõe o DEF-05.
- **Correção:** CPF válido, data relativa, `assert campos_com_erro(r) == {"peso_carga_kg"}`. Ver `test_peso_acima_do_maximo_carreta_corrigido`; os limites máx−1 / máx / máx+1 dos 5 tipos estão em `tests/test_cotacao_validacao.py`.

### 8. `test_tipo_veiculo_invalido` — Aceitar com ajuste
- Expectativa correta (422 com erro em `tipo_veiculo`).
- **Asserção frágil:** `erros[0]` depende da ordem dos erros, que a spec não define. Melhor comparar o conjunto de campos.
- **Correção:** ver `test_tipo_veiculo_invalido_corrigido`.

## Como confirmei os problemas
- Rodei `pytest revisao_ia -v` (8 passed) e depois cada teste isoladamente: `test_listar_viagens_retorna_a_viagem_criada` falha sozinho.
- Calculei à mão os valores de frete e os dígitos verificadores dos CPFs usados. Enviei o payload do teste 7 com peso válido (20.000 kg): continua 422, só com erro em `motorista_cpf`.
- As versões corrigidas rodam na suíte principal: na versão 1.3 os testes 1, 4 e a placa minúscula ficam `xfailed`; numa cópia local com os defeitos corrigidos eles passam.
