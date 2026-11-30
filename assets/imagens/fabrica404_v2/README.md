# Fábrica 404 v2: esteira e produtos

Esteira e produtos usados na tela de jogo. Foram geradas com auxílio de
inteligência artificial e ajustadas para o jogo (veja
[../../README.md](../../README.md)).

## Arquivos

- `esteira_central.png`: esteira onde os produtos se movem.
- `produto_*.png`: um sprite por tipo de produto: `bateria`, `bobina`, `caixa`,
  `frasco`, `garrafa`, `lata`, `pacote` e `peca_mecanica`.
- `prompts-produtos.json`: prompts dos produtos `bateria`, `bobina`, `frasco` e
  `pacote`.

## Origem

Os produtos `bateria`, `bobina`, `frasco` e `pacote` foram gerados a partir de
`prompts-produtos.json`. A esteira e os produtos `caixa`, `garrafa`, `lata` e
`peca_mecanica` vieram da oficina `output/fabrica404-sprites-v2/`, que guarda os
prompts (`prompts.json`), o registro da geração (`geracao.json`), as imagens
originais e o script que recorta e monta os sprites.

## Como o jogo usa

`src/desenho.py` carrega a esteira e os produtos desta pasta. O fundo, a zona
de inspeção, a porta e o inspetor ficam em `../fabrica404/`.