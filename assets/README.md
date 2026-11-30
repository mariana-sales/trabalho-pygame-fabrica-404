# Assets

Esta pasta centraliza os recursos visuais e sonoros do jogo.

## Organização

- `imagens/`: artes do jogo (cenário, esteiras, portas, zonas de inspeção,
  inspetores e produtos). Veja [imagens/README.md](imagens/README.md).
- `sons/`: música de fundo (`musica/`) e efeitos sonoros (`efeitos/`). Veja
  [sons/README.md](sons/README.md).

O jogo não usa arquivos de fonte: os textos usam fontes do sistema, obtidas
pelo Pygame.

## Origem das artes

Todas as imagens do jogo foram geradas com auxílio de inteligência artificial,
com a ferramenta de geração de imagens integrada, e depois recortadas e
ajustadas para o jogo. Os prompts usados ficam junto de cada grupo de artes:

- `imagens/fabrica404/`: fundo do cenário (`prompt-fundo.json`).
- `imagens/fabrica404_v2/`: produtos novos (`prompts-produtos.json`); os demais
  sprites desta pasta foram gerados na oficina `output/fabrica404-sprites-v2/`
  (`prompts.json` e `geracao.json`).
- `imagens/inspetores/`: retratos e sprites de costas dos inspetores da loja
  (`prompts.json` e `prompts-personagens-pdf.json`).

Os sons são de terceiros; a origem e as licenças ficam em
[sons/README.md](sons/README.md).

## Boas práticas

- Use nomes de arquivo descritivos e sem espaços.
- Prefira formatos leves (`.png`, `.ogg`, `.wav`).
- Registre a origem dos assets utilizados (quando externos).