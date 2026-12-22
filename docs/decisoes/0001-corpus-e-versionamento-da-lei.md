# ADR 0001: Corpus e versionamento da lei

## Contexto

A legislação sobre CBS e IBS muda. Uma resposta correta sobre um texto antigo pode
estar errada hoje, e quem lê precisa saber sobre qual versão o assistente responde.
Há também alterações já publicadas que ainda não estão vigentes.

A base v1 é formada por:

- LC 214/2025 em versão compilada, que já incorpora as alterações feitas pela
  LC 227/2026 e pela LC 235/2026;
- os dispositivos próprios da LC 227/2026;
- as alterações da LC 242/2026, vigentes a partir de 01/01/2027.

Decretos, atos conjuntos, notas técnicas e ITCMD ficam fora.

## Decisão

- Usar fontes oficiais e guardar, para cada documento, a URL, a data de acesso e o
  hash do arquivo obtido.
- Tratar a base como uma versão fechada: mudou o texto, muda a versão.
- Mostrar a data da base ao usuário.
- Indicar a data de início de vigência quando o dispositivo citado ainda não
  estiver em vigor.

## Consequências

- Cada resultado de avaliação fica ligado a uma versão da base e pode ser
  reproduzido ou contestado.
- Atualizar a lei exige nova coleta, nova indexação e nova avaliação.
- A base pode ficar defasada entre atualizações. A data exibida torna isso visível,
  mas não elimina o risco.
- Perguntas que dependem de normas fora da base devem ser recusadas.
