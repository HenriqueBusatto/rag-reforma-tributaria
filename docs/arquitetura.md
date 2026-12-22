# Arquitetura

Desenho planejado, em alto nível. Nada deste fluxo está implementado neste
repositório.

## Ingestão

```mermaid
flowchart LR
    F[Fontes oficiais] --> R[Registro de URL, data e hash]
    R --> P[Leitura da estrutura da lei]
    P --> Q{Conferência}
    Q -- inconsistente --> P
    Q -- ok --> I[Indexação textual e vetorial]
    I --> DB[(Postgres + pgvector)]
```

A unidade de referência é o dispositivo legal: cada trecho indexado precisa apontar
de volta para o artigo de onde veio. Sem isso não há citação verificável.

## Consulta

```mermaid
sequenceDiagram
    participant U as Usuário
    participant A as API
    participant B as Base
    participant M as Modelo
    U->>A: pergunta
    A->>A: limite de uso
    A->>B: busca híbrida
    B-->>A: candidatos
    A->>A: reranking
    A->>M: pergunta e trechos selecionados
    M-->>A: resposta com citações, ou recusa
    A->>A: validação das citações
    A-->>U: resposta, artigos citados e data da base
```

## Por que assim

| Escolha candidata | Motivo |
| --- | --- |
| Busca híbrida (textual e vetorial) | Perguntas misturam termos exatos, como siglas e números de artigo, com linguagem leiga |
| Reranking | A primeira busca privilegia abrangência; a reordenação, precisão |
| Validação de citação fora do modelo | O modelo pode citar o que não recebeu ou alterar o texto |
| Recusa explícita | Responder sem base é pior do que não responder |
| Postgres + pgvector | Um único banco para texto, vetores e metadados |

As escolhas são candidatas e podem mudar conforme as medições no conjunto de
desenvolvimento. Mudanças relevantes viram registro em [decisoes/](decisoes/).
