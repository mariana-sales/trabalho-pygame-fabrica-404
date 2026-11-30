# Documentação

Esta pasta concentra os documentos de planejamento e apoio ao projeto.

## Arquivos

- `proposta.MD`: proposta do jogo (tema, regras, controles, estrutura do código,
  testes e recursos), atualizada com o que foi implementado.
- `balanceamento.md`: parâmetros de ritmo e prazos (intervalo entre produtos,
  prazos de chegada e de decisão, velocidade) e comparação antes/depois.

## Sugestões de uso

- Ao mudar uma regra, um valor de ritmo ou os controles, atualize o documento
  correspondente: regras e controles em `proposta.MD` e no `README.md` da raiz,
  tempos em `balanceamento.md`.
- Registre decisões importantes e mudanças de escopo no documento do tema afetado.
- Os valores de ritmo ficam em `src/config.py`; confira a tabela de
  `balanceamento.md` sempre que alterá-los.