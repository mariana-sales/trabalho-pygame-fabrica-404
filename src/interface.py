"""Geometria compartilhada entre desenho e clique, na tela lógica 800 × 600."""

# Ordem visual do modelo D; os atalhos numéricos antigos são preservados.
MENU_OPCOES = (
    ("infinito", "INFINITO", "2", (46, 278, 210, 128)),
    ("fases", "FASES", "1", (295, 278, 210, 128)),
    ("loja", "LOJA", "3", (544, 278, 210, 128)),
)

LOJA_CARTOES = tuple((44 + coluna * 240, 162, 232, 288) for coluna in range(3))
LOJA_ANTERIOR = (44, 458, 146, 34)
LOJA_PROXIMA = (610, 458, 146, 34)

HISTORICO_ANTERIOR = (112, 480, 146, 34)
HISTORICO_PROXIMO = (540, 480, 146, 34)
