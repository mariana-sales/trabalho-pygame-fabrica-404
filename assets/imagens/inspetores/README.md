# Inspetores da loja

Artes dos nove inspetores da loja: nove retratos e cinco sprites de costas, todos
em PNG RGBA com fundo transparente. Foram geradas com auxílio de inteligência
artificial (veja [../../README.md](../../README.md)).

## Arquivos

| ID persistido | Nome | Retrato (loja) | Sprite da partida |
|---|---|---|---|
| padrao | Helena | helena_frente.png | `inspetor_a.png` (`../fabrica404/`) |
| petroleo | Caio | caio_frente.png | `inspetor_a.png`, recolorido pelo código |
| violeta | Lívia | livia_frente.png | `inspetor_a.png`, recolorido pelo código |
| aco | Bruno | bruno_frente.png | `inspetor_a.png`, recolorido pelo código |
| davi | Davi | davi_frente.png | davi_costas.png |
| yasmin | Yasmin | yasmin_frente.png | yasmin_costas.png |
| rafael | Rafael | rafael_frente.png | rafael_costas.png |
| dourada | Aurora | aurora_frente.png | aurora_costas.png |
| goat | GOAT | goat_frente.png | goat_costas.png |

Também há dois arquivos de prompts:

- `prompts.json`: prompts usados para gerar os retratos e os sprites de costas.
- `prompts-personagens.json`: prompts dos personagens Davi, Yasmin, Rafael,
  Aurora e GOAT.

O GOAT é um sprite inspirado em um professor. Os IDs são gravados em
`data/inspetores.json` e foram mantidos ao longo das versões, para que quem já
comprou uma skin continue com ela.

## Como o jogo usa

`src/loja.py` define nomes, preços e arquivos de cada inspetor. `src/desenho.py`
usa os retratos apenas na loja e os sprites de costas durante a partida. Os
inspetores são cosméticos e não mudam regras, velocidade, prazo, pontuação nem
dificuldade.