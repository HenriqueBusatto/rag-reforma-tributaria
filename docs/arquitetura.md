# Arquitetura

Visão em alto nível do assistente. A base, a busca, a geração com citação conferida e a
API local funcionam no núcleo privado (estado em 22/12/2026). Nada desse código está
neste repositório, que contém só o harness de avaliação. O motivo está no
[ADR 0002](decisoes/0002-vitrine-publica-e-nucleo-privado.md).

## Ingestão

```mermaid
flowchart LR
    F[Fontes oficiais] --> P[Estruturação por dispositivo]
    P --> V[Vigência por data]
    V --> I[Indexação por palavra e por vetor]
    I --> DB[(Postgres + pgvector)]
```

A base tem a LC 214/2025 compilada, a LC 227/2026 e a LC 242/2026: 759 registros de
artigos, 23 anexos e 1.728 trechos indexados.

A unidade de referência é o dispositivo legal: cada trecho indexado precisa apontar
de volta para o artigo de onde veio. Sem isso não há citação verificável. O controle de
vigência existe porque uma alteração pode estar publicada e ainda não valer. As regras
de coleta e de versão da base estão no
[ADR 0001](decisoes/0001-corpus-e-versionamento-da-lei.md).

## Consulta

```mermaid
sequenceDiagram
    participant U as Usuário
    participant A as API local
    participant B as Base
    participant M as Modelo
    U->>A: pergunta
    A->>B: busca por palavra (BM25) e por vetor (BGE-M3)
    B-->>A: duas listas de candidatos
    A->>A: fusão das listas (RRF)
    A->>A: reranking
    A->>M: pergunta e trechos selecionados
    M-->>A: resposta com citações, ou recusa
    A->>A: conferência das citações por código
    A-->>U: resposta com artigos citados, ou recusa
```

Limite de uso e demonstração online ainda não existem.

## Por que assim

| Escolha | Motivo |
| --- | --- |
| Busca por palavra e por vetor | Perguntas misturam termos exatos, como siglas e números de artigo, com linguagem leiga |
| Fusão RRF | Junta as duas listas pela posição de cada trecho, sem comparar pontuações de escalas diferentes |
| Reranking | A primeira busca privilegia abrangência; a reordenação, precisão |
| Conferência de citação fora do modelo | O modelo pode citar o que não recebeu ou alterar o texto |
| Recusa explícita | Responder sem base é pior do que não responder |
| Postgres + pgvector | Um único banco para texto, vetores e metadados |

## O que as medições mostraram

Resultados do conjunto de **desenvolvimento**, medidos no núcleo privado e não
reproduzíveis só com este repositório:

- **Busca:** o artigo certo ficou entre os 5 primeiros em 17 de 28 perguntas só por
  palavra, em 22 de 28 só por vetor e em 24 de 28 com a cadeia completa.
- **Citação:** 36 de 43 citações eram válidas na primeira saída do modelo. O dado
  reforça a escolha de conferir fora dele.
- **Latência:** mediana de 13,7 s num PC sem GPU, quase toda do reranking. É o custo mais
  visível da arquitetura atual.

A tabela completa e as ressalvas estão no
[README](../README.md#resultados-no-conjunto-de-desenvolvimento). As escolhas ainda podem
mudar conforme novas medições, e mudanças relevantes viram registro em
[decisoes/](decisoes/).
