# Fábrica 404: cenário

Artes do cenário da tela de jogo. Foram geradas com auxílio de inteligência
artificial e ajustadas para o jogo (veja [../../README.md](../../README.md)).

## Arquivos

- `fundo_fabrica.png`: fundo limpo da fábrica, sem esteiras, produtos nem
  inspetor, desenhado atrás de todo o resto. O código o ajusta à tela cobrindo
  toda a área (800×600 no tamanho base).
- `zona_inspecao_b_central.png`: marcação da zona de inspeção, na faixa central.
- `porta_b_aberta_central.png` e `porta_b_fechada_central.png`: porta da zona de
  inspeção, nos estados aberta e fechada.
- `inspetor_a.png`: inspetor exibido na tela de jogo.
- `prompt-fundo.json`: prompt usado para extrair o fundo limpo de uma cena
  aprovada do jogo.

## Como o jogo usa

`src/desenho.py` carrega estas imagens e as posiciona sobre as três faixas da
esteira, cujos centros em x são `FAIXAS_X` (242, 400 e 558) em `src/config.py`.
As imagens de esteira e de produtos ficam em `../fabrica404_v2/`.

## Ajustes

Se trocar uma imagem, mantenha o nome do arquivo e as proporções: o código as
carrega pelo nome e as encaixa nas posições da tela.