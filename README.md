# Assistente RAG da Reforma Tributária (CBS e IBS)

![CI](https://github.com/HenriqueBusatto/rag-reforma-tributaria/actions/workflows/ci.yml/badge.svg)

A reforma tributária criou dois tributos, a CBS e o IBS, com uma lei extensa que
continua mudando. Um assistente de IA genérico pode responder com segurança sobre uma
regra que não existe. Construí um assistente que busca a resposta no texto da lei,
cita o artigo, confere a citação por código e se recusa a responder quando não tem
base. No conjunto de desenvolvimento, medido no núcleo privado, o artigo certo ficou
entre os 5 primeiros em 24 de 28 perguntas respondíveis. O projeto mostra que sei
levar um sistema de RAG da coleta da lei até a resposta, medir onde ele acerta e onde
falha, e dizer o que ainda não foi provado.

Projeto de portfólio de **José Henrique Pizzol Busatto**.

> **Status em 22/12/2026:** o núcleo funciona, em repositório privado, e responde por
> uma API local. Os resultados publicados aqui são do conjunto de **desenvolvimento**
> e não podem ser reproduzidos só com este repositório. Ainda não existem resultado no
> conjunto de teste, juiz calibrado nem demonstração online.

**O que há neste repositório:** a documentação, os registros de decisão e um harness de
avaliação genérico em Python, com testes e exemplos fictícios. O código do assistente
não está aqui ([por quê](#sobre-o-código)).

**English summary:** Portfolio project: a retrieval-augmented assistant that answers
questions in Portuguese about Brazil's new consumption taxes (CBS and IBS), cites the
relevant article of law, checks each citation in code, and declines when its corpus
does not support an answer. The core works and runs behind a local API, in a private
repository. On the **development set**, the right article was in the top 5 for 24 of 28
answerable questions (85.7%), and 36 of 43 citations (83.7%) were valid in the model's
first output. These figures were measured on the private core and cannot be reproduced
from this repository alone. There are no test-set results, no calibrated LLM judge and
no online demo yet. This public repository holds the design documentation and a
generic, standard-library-only Python evaluation harness with fictional examples.

## O problema

A reforma tributária criou a CBS e o IBS, com um texto extenso e que continua
mudando. Um assistente genérico pode responder com segurança sobre regra que não
existe, que foi alterada ou que ainda não está vigente, sem permitir conferência.

## O que o sistema faz

- Responde perguntas em português sobre CBS e IBS, por uma API local.
- Busca por palavra e por significado, combina as duas listas e reordena o resultado.
- Cita o artigo que sustenta a resposta e confere a citação por código, fora do modelo.
- Recusa quando não consegue sustentar a resposta na base.
- Controla a vigência por data, porque há alterações publicadas que só passam a valer
  depois.

**Base atual:** LC 214/2025 compilada, LC 227/2026 e LC 242/2026. São 759 registros de
artigos, 23 anexos e 1.728 trechos indexados.

**Fora do escopo:** decretos, atos conjuntos, notas técnicas, ITCMD, cálculo de
imposto, aconselhamento, login e fine-tuning.

## Resultados no conjunto de desenvolvimento

> **Leia antes dos números.** Foram medidos no núcleo privado, com as 30 perguntas de
> desenvolvimento (28 respondíveis), as mesmas usadas para ajustar o sistema. Por isso
> tendem a ser otimistas e não valem como resultado final. Não são reproduzíveis só com
> este repositório. Estado em 22/12/2026.

| O que foi medido (desenvolvimento) | Resultado |
| --- | --- |
| Artigo certo entre os 5 primeiros, cadeia completa | 24 de 28 (85,7%) |
| Artigo certo entre os 5 primeiros, só busca por vetor | 22 de 28 |
| Artigo certo entre os 5 primeiros, só busca por palavra | 17 de 28 |
| Citações válidas já na primeira saída do modelo | 36 de 43 (83,7%) |
| Perguntas respondíveis recusadas indevidamente | 2 de 28 |
| Latência mediana, num PC sem GPU | 13,7 s |

Num conjunto próprio, separado do de desenvolvimento, o sistema recusou as 10 perguntas
fora do escopo.

**Fidelidade e acerto não são publicados** porque o juiz automático ainda não foi
calibrado com avaliação humana.

## O que deu errado e como foi medido

Os números abaixo também são do conjunto de desenvolvimento, medidos no núcleo privado.

| Problema | Como apareceu | Situação |
| --- | --- | --- |
| Um tipo de busca só não bastava | Rodei as mesmas 28 perguntas só por palavra (17 acertos), só por vetor (22) e com a cadeia completa (24) | A cadeia completa foi a melhor das três, mas ainda deixa artigo certo fora dos 5 primeiros |
| O modelo nem sempre cita direito | Conferi por código a primeira saída do modelo, antes de qualquer correção: 36 de 43 citações eram válidas | A conferência por código faz parte do sistema: sem citação conferida, ele recusa |
| Recusa a mais | Contei as recusas entre as perguntas que tinham resposta na base: 2 de 28 | Em aberto |
| Resposta lenta | Medi a latência num PC sem GPU: mediana de 13,7 s, quase toda do reranking | Em aberto |

## Arquitetura

O fluxo abaixo existe no núcleo privado, não neste repositório.

```mermaid
flowchart TB
    subgraph Ingestão
        L[Textos oficiais da lei] --> P[Estruturação por dispositivo, com vigência]
        P --> I[Indexação]
    end
    I --> DB[(Postgres + pgvector)]
    subgraph Consulta
        U[Pergunta] --> A[API local]
        A --> B1[Busca por palavra: BM25]
        A --> B2[Busca por vetor: BGE-M3]
        B1 --> F[Fusão RRF]
        B2 --> F
        F --> R[Reranking]
        R --> M[Modelo de linguagem]
        M --> V{Conferência de citações por código}
        V --> S[Resposta com artigos citados]
        V --> N[Recusa]
    end
    DB --> B1
    DB --> B2
```

Detalhes em [docs/arquitetura.md](docs/arquitetura.md).

**Stack do núcleo privado:** Postgres com pgvector, BM25, BGE-M3, fusão RRF, reranking
e API local.

**Stack deste repositório:** Python (só biblioteca padrão), pytest, ruff e GitHub
Actions.

## Como a qualidade é medida

As perguntas se dividem em dois conjuntos. O de desenvolvimento, com 30, serve para
ajustar o sistema e gerou os números acima. O de teste, com 70, ainda não tem
resultado: será congelado antes da medição e rodado uma única vez. A tabela mostra o
que o harness deste repositório calcula.

| Métrica | O que responde | Neste harness |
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
| Coleta e estruturação da base legal, com vigência por data | pronto, no núcleo privado |
| Busca por palavra e por vetor, fusão e reranking | pronto, no núcleo privado |
| Geração com citação conferida ou recusa, por API local | pronto, no núcleo privado |
| Medição no conjunto de desenvolvimento (30 perguntas) | pronto, [resultados acima](#resultados-no-conjunto-de-desenvolvimento) |
| Calibração do juiz, para medir fidelidade e acerto | pendente |
| Medição no conjunto de teste (70 perguntas) e publicação do resultado | pendente |
| Demonstração online com limite de uso | pendente |

## Como rodar o harness

Requer Python 3.12 ou superior. O harness usa só a biblioteca padrão.

```bash
git clone https://github.com/HenriqueBusatto/rag-reforma-tributaria.git
cd rag-reforma-tributaria
python -m avaliacao --perguntas exemplos/perguntas.jsonl --resultados exemplos/resultados.jsonl
```

Opções: `--conjunto desenvolvimento|teste`, `--k` e `--saida relatorio.md`. Métricas
sem base de cálculo aparecem como `n/d`. Os [exemplos](exemplos/) são fictícios, e o
formato dos arquivos está descrito lá. O relatório que o comando gera serve só para
mostrar a ferramenta: seus números não são os do assistente.

Para os testes e a verificação de estilo:

```bash
python -m pip install pytest ruff
ruff check .
ruff format --check .
pytest
```

## Limites conhecidos

- Os resultados atuais vêm de poucas perguntas e do conjunto usado para ajustar o
  sistema. Só o conjunto de teste dirá quanto eles se sustentam.
- A resposta é lenta num PC sem GPU, e o sistema só roda localmente.
- A base atual não cobre regulamentos nem normas infralegais; muitas dúvidas práticas
  dependem deles.
- A base é uma fotografia datada e pode ficar desatualizada.
- O assistente não calcula imposto nem analisa casos concretos.
- Mesmo com citação, a interpretação pode estar errada. Confira sempre o texto
  oficial.
- Com 70 perguntas de teste, os resultados terão margem de incerteza relevante.

## Sobre o código

O núcleo (processamento da lei, busca, prompts e perguntas de avaliação) fica em um
repositório privado. Posso apresentá-lo ao vivo ou liberar acesso em processo seletivo.
O motivo está no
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
