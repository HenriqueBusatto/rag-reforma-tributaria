# ADR 0003: Integridade da avaliação

## Contexto

É fácil obter números bons ajustando o sistema até acertar as perguntas usadas para
medi-lo. Também é fácil aceitar a nota de um modelo juiz sem saber se ela concorda
com o julgamento de uma pessoa.

## Decisão

- Planejar 100 perguntas: 30 de desenvolvimento e 70 de teste.
- Ajustar o sistema apenas com as de desenvolvimento.
- Congelar o conjunto de teste antes da medição e rodá-lo uma única vez.
- Usar como juiz um modelo de família diferente da do modelo que responde.
- Calibrar o juiz comparando parte dos julgamentos com avaliação humana.
- Medir a validade das citações na resposta bruta do modelo, antes de qualquer
  filtro ou correção do sistema.
- Publicar o resultado obtido, mesmo que seja ruim, com a data e a versão da base.

## Consequências

- O número do teste é uma estimativa mais honesta, mas não admite segunda
  tentativa: melhorias posteriores só podem ser validadas com perguntas novas.
- Com 70 perguntas, a incerteza estatística é grande e precisa ser dita junto com o
  resultado.
- O juiz de outra família reduz o viés de avaliar o próprio estilo, sem eliminá-lo.
- A calibração humana custa tempo.
