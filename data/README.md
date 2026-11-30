# Dados

Esta pasta guarda os arquivos de persistência simples do jogo.

# Dados

Esta pasta guarda os arquivos de persistência simples do jogo.

## Arquivos

- `recorde.txt`: melhor pontuação registrada, em texto. Arquivo ausente, vazio
  ou inválido conta como recorde zero.
- `inspetores.json`: carteira separada (`saldo` inteiro não negativo), IDs
  `comprados` e ID `equipado`. Criado pelo jogo e ignorado pelo Git. O padrão
  gratuito está sempre disponível. Arquivo ausente/inválido usa saldo zero;
  IDs desconhecidos são descartados e equipamento inválido volta ao padrão.
  Gravação atômica por arquivo temporário; falhas não encerram a partida.

## Quando os dados são gravados

- **Recorde:** é lido ao abrir o jogo e gravado ao terminar a partida (derrota)
  ou ao concluir uma fase, somente se a pontuação superar o valor anterior.
  Sair no meio da partida não grava um novo recorde.
- **Carteira:** cada acerto credita 10 pontos de saldo e tenta salvar na hora.
  Compras e trocas de inspetor só são confirmadas depois de gravadas. O perfil
  também é salvo ao sair normalmente do jogo.
- **Histórico de erros:** existe apenas em memória, durante a sessão; não é
  gravado em arquivo.
