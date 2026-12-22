# Assistente RAG da Reforma Tributária (CBS e IBS)

![CI](https://github.com/HenriqueBusatto/rag-reforma-tributaria/actions/workflows/ci.yml/badge.svg)

Projeto de portfólio de **José Henrique Pizzol Busatto**: um assistente que responde
em português perguntas sobre CBS e IBS, cita o artigo da lei e se recusa a responder
quando a base não cobre o assunto.

> **Status em 22/12/2026:** início do projeto. O assistente ainda não foi
> implementado, não há demonstração online e nada foi medido. Este repositório
> contém a documentação e o harness de avaliação.

**English summary:** Portfolio project for a retrieval-augmented assistant that
answers questions in Portuguese about Brazil's new consumption taxes (CBS and IBS),
cites the relevant article of law, and declines when its corpus does not cover the
question. The project is at an early stage: the assistant is not built yet and no
metrics have been measured. This public repository holds the design documentation
and a generic, standard-library-only Python evaluation harness with fictional
examples; the core code will be kept in a private repository.

## O problema

A reforma tributária criou a CBS e o IBS, com um texto extenso e que continua
mudando. Um assistente genérico pode responder com segurança sobre regra que não
existe, que foi alterada ou que ainda não está vigente, sem permitir conferência.

## O que o sistema fará

- Responder perguntas em português sobre CBS e IBS.
- Citar o artigo e o trecho que sustentam a resposta.
- Recusar quando a base não cobrir a pergunta.
- Mostrar a data da base usada.
- Oferecer uma demonstração online com limite de uso.

**Base v1:** LC 214/2025 compilada (já com as alterações da LC 227/2026 e da
LC 235/2026), dispositivos próprios da LC 227/2026 e alterações da LC 242/2026
(vigentes a partir de 01/01/2027).

**Fora do escopo:** decretos, atos conjuntos, notas técnicas, ITCMD, cálculo de
imposto, aconselhamento, login e fine-tuning.

## Arquitetura planejada

```mermaid
flowchart TB
    subgraph Ingestão
        L[Textos oficiais da lei] --> P[Estruturação por dispositivo]
        P --> I[Indexação]
    end
    I --> DB[(Postgres + pgvector)]
    subgraph Consulta
        U[Pergunta] --> A[API]
        A --> B[Busca híbrida]
        B --> R[Reranking]
        R --> M[Modelo de linguagem]
        M --> V{Validação de citações}
        V --> S[Resposta com artigos, ou recusa]
    end
    DB --> B
```

Detalhes em [docs/arquitetura.md](docs/arquitetura.md).

**Stack candidata:** Python, FastAPI, Postgres com pgvector, busca híbrida,
reranking, Docker e GitHub Actions.

## Como a qualidade será medida

O conjunto planejado tem 100 perguntas: 30 de desenvolvimento e 70 de teste, este
congelado antes da medição e rodado uma única vez.

| Métrica | O que responde | No harness |
| --- | --- | --- |
| Hit@5 | O artigo certo apareceu entre os cinco primeiros? | sim |
| MRR | Em que posição apareceu o primeiro artigo certo? | sim |
| Citação válida | O id citado foi recuperado e o trecho existe nele? Medida na resposta bruta do modelo | sim |
| Recusa correta | Recusou o que devia recusar? | sim |
| Recusa indevida | Recusou o que podia responder? | sim |
| Latência (p50 e p95) | Quanto demora? | sim |
| Fidelidade | A resposta se sustenta nos trechos recuperados? | ainda não |
| Acerto | A resposta está correta frente à referência? | ainda não |
| Custo | Quanto custa cada resposta? | ainda não |

Citação válida não significa resposta correta: confirma que o trecho existe, não que
ele sustenta a conclusão. Veja o
[ADR 0003](docs/decisoes/0003-integridade-da-avaliacao.md).

## Roadmap

| Etapa | Status |
| --- | --- |
| Documentação inicial e decisões de projeto | pronto |
| Harness de avaliação genérico, com testes e exemplos fictícios | pronto |
| Coleta e estruturação da base legal | não iniciado |
| Elaboração e revisão das perguntas | não iniciado |
| Busca, reranking e geração com citação | não iniciado |
| Julgamento de fidelidade e acerto, com calibração humana | não iniciado |
| Medição no conjunto de teste e publicação dos resultados | não iniciado |
| Demonstração online com limite de uso | não iniciado |

## Como rodar o harness

Requer Python 3.12 ou superior. O harness usa só a biblioteca padrão.

```bash
git clone https://github.com/HenriqueBusatto/rag-reforma-tributaria.git
cd rag-reforma-tributaria
python -m avaliacao --perguntas exemplos/perguntas.jsonl --resultados exemplos/resultados.jsonl
```

Opções: `--conjunto desenvolvimento|teste`, `--k` e `--saida relatorio.md`. Métricas
sem base de cálculo aparecem como `n/d`. Os [exemplos](exemplos/) são fictícios e o
formato dos arquivos está descrito lá.

Para os testes e a verificação de estilo:

```bash
python -m pip install pytest ruff
ruff check .
ruff format --check .
pytest
```

## Limites conhecidos

- A base v1 não cobre regulamentos nem normas infralegais; muitas dúvidas práticas
  dependem deles.
- A base é uma fotografia datada e pode ficar desatualizada.
- O assistente não calcula imposto nem analisa casos concretos.
- Mesmo com citação, a interpretação pode estar errada. Confira sempre o texto
  oficial.
- Com 70 perguntas de teste, os resultados terão margem de incerteza relevante.

## Sobre o código

O código principal (processamento da lei, busca, prompts e perguntas de avaliação)
será mantido em um repositório privado. Posso apresentá-lo ao vivo ou liberar acesso
em processo seletivo. O motivo está no
[ADR 0002](docs/decisoes/0002-vitrine-publica-e-nucleo-privado.md).

## Aviso legal

Demonstração técnica. Não é consultoria jurídica, contábil ou tributária. Não envie
dados pessoais nem informações sigilosas.

## Contato

- LinkedIn: https://www.linkedin.com/in/henrique-busatto/
- GitHub: https://github.com/HenriqueBusatto

## Licença

© 2026 José Henrique Pizzol Busatto. Todos os direitos reservados. Veja
[LICENSE](LICENSE).
