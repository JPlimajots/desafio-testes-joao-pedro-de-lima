# Relatório de testes — RotaCerta v1.3

**Para:** gerente de produto · **Data:** 18/12/2026 · **Autor:** João Pedro de Lima

## Resumo

**Recomendação: não liberar a versão 1.3 para produção** até corrigir 10 defeitos (1 crítico e 9 altos). Os testes encontraram 17 defeitos reais, todos reproduzidos. Os mais graves deixam motorista sem curso MOPP levar carga perigosa, calculam frete e pedágio com valores errados e permitem cancelar uma carga que já está na estrada. As correções são pequenas (a maioria muda uma linha) e a suíte automatizada já está pronta para confirmar cada uma.

## O que foi testado e como

- **Todas as 17 regras** da especificação (RF01 a RF06 e RN01 a RN11), mais o formato de erros e a validação de entrada.
- **235 testes automatizados** que rodam em segundos a cada alteração (GitHub Actions), sem depender da data em que são executados.
- **Prioridade por risco:** a maior parte do esforço foi para cálculo financeiro, carga perigosa, datas, disponibilidade do motorista e ciclo de vida da viagem.
- **Técnicas:** valores-limite (por exemplo, exatamente 1.000 km, peso igual à capacidade, dia 90), tabelas de decisão (carga perigosa × MOPP) e todas as transições de status.
- Todo valor esperado foi calculado pela especificação, não pela resposta do sistema.

## Defeitos encontrados por severidade

| Severidade | Qtd. | Defeitos | Impacto para o negócio |
|---|---|---|---|
| Crítica | 1 | DEF-11 | Carga perigosa é aceita com motorista sem MOPP quando o campo não é enviado. Risco de segurança e legal. |
| Alta | 9 | DEF-01, 04, 05, 07, 08, 10, 12, 13, 16 | **Dinheiro:** carga perigosa cobrada a mais (DEF-01); pedágio do BITREM cobrado a menos (DEF-04). **Operação bloqueada:** veículo com carga máxima recusado (DEF-05); cerca de 17% dos CPFs válidos recusados (DEF-08); das 21h às 24h não se agenda para o mesmo dia (DEF-10). **Integridade:** CPF 111.111.111-11 aceito (DEF-07); carga em trânsito pode ser cancelada (DEF-12); motorista em viagem pode ser escalado de novo no mesmo dia (DEF-13); um status inválido derruba a requisição com erro 500 (DEF-16). |
| Média | 5 | DEF-02, 06, 09, 14, 15 | Desconto não aplicado em exatamente 1.000 km; placa em minúsculas recusada; dia 90 recusado; busca por placa com hífen não encontra nada; paginação esconde a última página. |
| Baixa | 2 | DEF-03, 17 | Diferença de R$ 0,01 em alguns arredondamentos; corpo do erro 404 fora do padrão. |

Detalhes, passos de reprodução e evidências em [`04_defeitos.md`](04_defeitos.md).

## Cobertura alcançada e o que ficou sem teste

- **Cobertura de requisitos:** 17 de 17 regras com testes (matriz em [`03_casos_de_teste.md`](03_casos_de_teste.md)).
- **Cobertura de código:** 99% das linhas do sistema. A única linha fora é a leitura do relógio real, que os testes substituem de propósito.
- **Fora do escopo:** desempenho e carga, concorrência (dois agendamentos simultâneos do mesmo motorista), segurança e autenticação (não especificadas) e persistência (os dados são em memória por definição).
- **Premissas:** 25 pontos ambíguos da especificação foram resolvidos com premissas documentadas em [`01_analise_especificacao.md`](01_analise_especificacao.md). Os mais sensíveis são o dia 90 inclusivo, o padrão `false` do MOPP e a ordem do desconto no cálculo do frete. Vale o time de produto confirmar esses três.

## Riscos remanescentes

1. **Concorrência no RN10:** a verificação de disponibilidade não é atômica. Dois pedidos simultâneos para o mesmo motorista podem passar. Não foi testado.
2. **Dinheiro em `float`:** além do DEF-03, o uso de ponto flutuante pode gerar outras diferenças de centavos não mapeadas.
3. **Coerção de tipos:** entradas como `"100"` (texto) em campos numéricos são aceitas sem regra explícita na especificação.
4. **Premissas não confirmadas:** se o time interpretar diferente algum dos 25 pontos, alguns resultados esperados mudam.

## Recomendação sobre a liberação

**Não liberar a 1.3 agora.** O critério combinado no plano de testes é não liberar com defeito crítico aberto, nem com defeito alto em cálculo financeiro, segurança ou ciclo de vida. Hoje há um crítico e nove altos.

**Caminho sugerido:**
1. Corrigir antes da liberação: DEF-11 e os 9 altos. Recomendo incluir também o DEF-02 (desconto em 1.000 km), que é uma correção de uma linha. Estimo menos de um dia de desenvolvimento, porque as causas já estão localizadas no código.
2. Rodar a suíte: cada `xfail` de um defeito corrigido vira aviso, e a suíte só volta ao verde quando o marcador for removido. Isso confirma a correção sem esforço manual.
3. Os médios e baixos restantes (DEF-03, 06, 09, 14, 15 e 17) podem entrar na versão seguinte, se o prazo exigir, com aviso ao suporte.
