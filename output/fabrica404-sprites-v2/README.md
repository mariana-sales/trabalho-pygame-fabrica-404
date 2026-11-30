# Oficina de sprites v2

Pasta de origem das artes da versão 2 do jogo: guarda as imagens geradas com
auxílio de inteligência artificial, os prompts e o script que as prepara. O jogo
não lê esta pasta; as artes que ele usa foram copiadas para
`assets/imagens/fabrica404_v2/`.

## Conteúdo

- `originais/`: as 17 gerações selecionadas, na resolução de origem.
- `sprites/`: os 17 sprites PNG RGBA recortados e ajustados a partir de
  `originais/`: três esteiras, seis portas, três zonas de inspeção, o inspetor e
  quatro produtos (`caixa`, `garrafa`, `lata` e `peca_mecanica`).
- `prompts.json`: prompts usados para gerar cada arte.
- `geracao.json`: registro de cada geração (nome e prompt).
- `layout.json`: posições e ordem das camadas da cena de teste.
- `preview/`: `cena_800x600.png` (cena de teste montada com os sprites) e
  `todos_os_sprites.png` (prancha com todos eles).
- `montar_pacote.py`: recorta e ajusta os sprites a partir de `originais/` e
  refaz `sprites/`, `preview/` e `layout.json`.
- `montar_previa.py`: refaz só `preview/cena_800x600.png` a partir de
  `layout.json` e `sprites/`.

## Uso no jogo

Só a esteira central e os quatro produtos de `sprites/` são usados pelo jogo, e
estão copiados em `assets/imagens/fabrica404_v2/`. As esteiras laterais, as
portas, as zonas e o inspetor desta pasta não são usados: o cenário, a porta, a
zona e o inspetor do jogo ficam em `assets/imagens/fabrica404/`.

## Como refazer

Com o Pygame instalado, na raiz desta pasta:

```
python montar_pacote.py
python montar_previa.py
```