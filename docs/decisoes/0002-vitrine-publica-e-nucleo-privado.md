# ADR 0002: Vitrine pública e núcleo privado

## Contexto

O projeto precisa demonstrar capacidade técnica em um portfólio sem entregar pronta
a solução. Além disso, perguntas de teste publicadas podem acabar influenciando o
sistema ou os modelos avaliados.

## Decisão

Separar o projeto em dois repositórios.

| Público (este) | Privado |
| --- | --- |
| Problema, arquitetura em alto nível e decisões | Processamento do texto legal |
| Harness de avaliação genérico, com testes | Busca e geração, incluindo prompts |
| Exemplos fictícios | As 100 perguntas e os critérios de julgamento |
| Integração contínua do que é público | Configuração do ambiente |

## Consequências

- Quem visita vê o que o sistema faz, por que foi desenhado assim e como será
  medido, além de código executável.
- Os números publicados não podem ser reproduzidos apenas com este repositório. O
  código principal pode ser apresentado ao vivo ou liberado em processo seletivo.
- É preciso cuidado em cada publicação para não levar material privado junto, tanto
  nos arquivos quanto no histórico.
- O formato de entrada do harness é o contrato entre os dois lados.
