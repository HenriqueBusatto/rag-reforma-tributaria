# Exemplos fictícios

Os dois arquivos desta pasta são **inventados**. A "Lei Exemplo" não existe, Vila
Fictícia não existe e nenhum texto aqui tem valor jurídico. Os resultados também não
vêm de nenhum sistema: foram montados à mão para exercitar o harness, incluindo uma
citação inválida e uma recusa indevida. Os números do relatório gerado a partir deles
não dizem nada sobre a qualidade do assistente.

```bash
python -m avaliacao --perguntas exemplos/perguntas.jsonl --resultados exemplos/resultados.jsonl
```

## Formato

Um objeto JSON por linha, em UTF-8.

**Perguntas:** `id`, `pergunta`, `tipo`, `artigos_gabarito` (lista de ids),
`resposta_referencia`, `deve_recusar`, `dificuldade`, `conjunto` (`desenvolvimento`
ou `teste`) e `revisada_em` (data `AAAA-MM-DD` ou `null`).

**Resultados:** `id` (o mesmo da pergunta), `recuperados` (lista ordenada de
`{id, texto}`), `citacoes` (lista de `{id, trecho}`, como o modelo as devolveu),
`recusou` e `latencia_ms`.
