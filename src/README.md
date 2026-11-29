# Código-fonte (`src`)

Esta pasta contém os módulos principais do jogo.

## Arquivos

- `jogo.py`: loop principal, eventos, atualização e renderização.
- `config.py`: constantes globais (tela, cores, caminhos, FPS).
- `funcoes.py`: funções auxiliares de regra e lógica.
- `sprites.py`: carregamento e recorte de spritesheet.
- `dados.py`: leitura e gravação de dados (recorde/ranking).
- `desenho.py`: cena, menu industrial, loja e histórico paginado.
- `interface.py`: retângulos compartilhados pelo desenho e pelos cliques.
- `loja.py`: catálogo ordenado por preço, compras e carteira persistente.
- `transporte.py`: movimento dos produtos e retângulos da inspeção.

## Dica de evolução

Quando o projeto crescer, mantenha módulos pequenos e separados por responsabilidade.
