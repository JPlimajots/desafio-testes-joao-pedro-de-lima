# Declaração de uso de IA

Usei IA de forma intensiva neste desafio, conforme permitido pela seção 2 de REGRAS.md. Respondo por todo o conteúdo entregue. Abaixo estão o que foi feito com a ferramenta, o que eu conferi e o que foi corrigido ou descartado durante o trabalho.

| Ferramenta (e modelo) | Tarefas em que usei | Como usei |
|---|---|---|
| Claude (Anthropic), modelo Claude Opus 5.5, em sessão de pair programming com acesso a um ambiente para executar código | T1 a T8 | Descrevi o desafio, as regras e o modelo de negócio. A IA propôs o plano, sugeriu os testes e redigiu os documentos. Eu revisei, corrigi, executei tudo na minha máquina e fiz os commits. |

## Principais pedidos (prompts)

1. "Leia REGRAS.md, INSTRUCOES.md e a especificação, monte um plano técnico com requisitos, sugestões de arquitetura da suíte, decisões e edge cases antes de sugerir qualquer código."
2. "Compare a especificação com o código em `app/` e reproduza pela API cada divergência antes de considerá-la defeito."
3. "Escreva a suíte em pytest com TestClient, organizada por regra, com resultados esperados calculados pela especificação e um `xfail` por defeito."
4. "Valide a suíte contra uma versão corrigida do sistema e corrija cada defeito isoladamente para garantir que nenhum teste mistura dois defeitos."
5. "Escreva os relatórios de defeito com passos em curl e a saída real como evidência."

## O que conferi, corrigi ou descartei

**Verificações feitas sobre o que a IA produziu:**
- Rodei `pytest` na minha máquina a cada script novo, sempre realizando modificações (resultado final `196 passed, 39 xfailed`) antes de cada commit.
- Refiz à mão as contas de frete e pedágio dos casos principais (ex.: VUC 100 km com carga perigosa = 2,10 × 100 × 1,2 + 80 = 332,00; BITREM 1 praça = 7,40 × 7 = 51,80).
- Conferi os dígitos verificadores dos CPFs usados nos testes, inclusive os de resto 10.
- Subi a API com `uvicorn` e repeti requisições dos relatórios de defeito para confirmar as evidências.
- Confirmei que `app/` e `revisao_ia/` não foram alterados (`git diff` contra o primeiro commit).

**Erros e excessos da IA que foram corrigidos ou descartados no processo:**
- **Teste que misturava dois defeitos:** um teste de data (hoje + 91 às 22h em Recife) passava na versão atual e na corrigida, mas falhava quando só o DEF-09 era corrigido, porque dependia também do DEF-10. Foi detectado ao corrigir os defeitos um por um numa cópia local e **removido**.
- **Premissa não suportada pela spec:** um teste verificava que o reset reinicia os ids em 1. A spec não diz isso, então o teste foi **descartado** e a dúvida virou a premissa AMB-22.
- **Diagnóstico errado na revisão da T6:** a primeira versão dizia que o CPF `390.533.447-05` do teste gerado por IA era inválido. Recalculando, ele é **válido** e só é rejeitado por causa do DEF-08. A revisão foi corrigida, e esse achado reforçou o problema do teste (passa pelo motivo errado).
- **Conta incorreta num relatório:** a explicação do DEF-08 tinha uma soma ponderada errada. Refiz o cálculo (soma 155, resto 10, DV 0) e corrigi o texto.
- **Código auxiliar improvisado:** um teste de formato de erro usava um atalho obscuro para montar o payload; foi substituído pela fábrica `viagem()` de `tests/dados.py`.
- **O que não foi aceito como defeito:** a IA levantou pontos como `tipo_veiculo` em minúsculas e coerção de `"100"` para número. Como a especificação não define esses comportamentos, ficaram como premissas (T1), e não como defeitos, para evitar relatos que não se confirmam.

## Reflexão: onde a IA ajudou e onde atrapalhou

**Ajudou** na leitura rápida do código para direcionar os casos, na busca exaustiva do caso de arredondamento (testar todas as distâncias de 0,1 em 0,1 km até achar 1.007,5 km) e na validação da suíte contra versões corrigidas, que eu não teria tempo de montar sozinho em 10 horas.

**Atrapalhou** quando produziu algo plausível mas não verificado: a conta errada do DEF-08 e o diagnóstico errado do CPF da T6 pareciam certos à primeira vista. A lição é a mesma da T6: a IA tende a gerar oráculos confiantes, então todo valor esperado precisa ser recalculado pela especificação e todo defeito precisa ser reproduzido antes de entrar no relatório.
