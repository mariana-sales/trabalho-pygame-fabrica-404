# Código-fonte (`src`)

Esta pasta contém os módulos principais do jogo.

## Arquivos

- `jogo.py`: loop principal (`executar_jogo`), eventos de teclado e mouse,
  decisão sobre os produtos, finalização e atualização da partida.
- `config.py`: constantes globais: tela, cores, caminhos dos dados, regras e
  dificuldade, catálogo de produtos e defeitos, geometria da esteira e tempos.
- `funcoes.py`: regras e estado do jogo: sorteio dos produtos, criação do
  estado, fluxo dos produtos ativos, modos Fases e Infinito, dificuldade,
  avaliação das decisões, pontuação, histórico de erros e textos de feedback.
- `transporte.py`: movimento dos produtos com tempo real (delta time) e
  retângulos dos produtos na esteira e na zona de inspeção.
- `loja.py`: catálogo de inspetores ordenado por preço, compras, equipamento e
  carteira persistente.
- `dados.py`: leitura e gravação do recorde em arquivo de texto.
- `desenho.py`: tudo que é desenhado: cenário, esteiras, portas, inspetor,
  produtos, painel da IA, HUD, menu, loja, fase concluída e tela final com
  histórico de erros paginado.
- `interface.py`: retângulos do menu, da loja e do histórico, compartilhados
  entre o desenho e os cliques do mouse.
- `previa.py`: prévia visual independente, com dados fictícios. Não grava
  recorde nem perfil. `python -m src.previa` abre a janela (Espaço alterna os
  exemplos, Esc sai); `python -m src.previa --salvar pasta` grava as imagens.
- `__init__.py`: arquivo vazio que marca a pasta como pacote.

## Divisão de responsabilidades

- `jogo.py` conduz a partida: lê os eventos, chama as regras em `funcoes.py`,
  o movimento em `transporte.py` e a carteira em `loja.py`.
- `desenho.py` só desenha o estado que recebe; as regras e os textos de
  feedback vêm de `funcoes.py`.
- A geometria compartilhada fica em `config.py` e `interface.py`, para o
  desenho e a colisão usarem as mesmas medidas.

Quando o projeto crescer, mantenha módulos pequenos e separados por responsabilidade.
