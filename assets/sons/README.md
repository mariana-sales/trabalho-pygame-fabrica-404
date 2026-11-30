# Sons

Pasta para efeitos sonoros e trilhas do jogo.

## Organização

```
sons/
├── musica/
│   └── musica_fundo.ogg
└── efeitos/
    ├── clique_menu.mp3
    ├── decisao_correta.mp3
    └── decisao_incorreta.mp3
```

Os caminhos usados pelo jogo ficam em `src/config.py` (`CAMINHO_MUSICA_FUNDO`,
`CAMINHO_SOM_CLIQUE`, `CAMINHO_SOM_CORRETO` e `CAMINHO_SOM_INCORRETO`), e os
volumes em `VOLUME_MUSICA` e `VOLUME_EFEITOS`. Para trocar um som, substitua o
arquivo mantendo o nome ou altere o caminho em `config.py`.

## Uso no jogo

| Arquivo | Quando toca |
|---|---|
| `musica/musica_fundo.ogg` | Em loop, do início ao fim do jogo. |
| `efeitos/clique_menu.mp3` | Ao selecionar de fato uma opção do menu inicial (clique, `Enter`, `1`, `2`, `3` ou `L`), inclusive ao abrir a loja. Não toca ao navegar com as setas nem dentro da loja. |
| `efeitos/decisao_correta.mp3` | Ao avaliar corretamente um produto. |
| `efeitos/decisao_incorreta.mp3` | Ao avaliar incorretamente um produto ou deixar o prazo expirar. |

Os efeitos de acerto e erro esperam o anterior terminar, sem tocar por cima. A
música e o clique de menu não esperam. A reprodução está em `src/audio.py`.

## Origem e licenças

Os arquivos foram renomeados para o projeto, sem edição, corte ou conversão.

| Arquivo no projeto | Arquivo original | Origem | Licença |
|---|---|---|---|
| `musica/musica_fundo.ogg` | `arcade_puzzler.ogg` | "Arcade Puzzler" (loop), de Eric Matyas, em [OpenGameArt](https://opengameart.org/content/arcade-puzzler-looping) | Exige crédito: **"Arcade Puzzler" by Eric Matyas, [www.soundimage.org](https://www.soundimage.org)** |
| `efeitos/clique_menu.mp3` | `Chime_Save.mp3` | Pacote de sons em [OpenGameArt](https://opengameart.org/node/165875) | Sem direitos reservados; crédito não necessário |
| `efeitos/decisao_correta.mp3` | `Chime_Confirm.mp3` | O mesmo pacote | Sem direitos reservados; crédito não necessário |
| `efeitos/decisao_incorreta.mp3` | `Chime_Cancel.mp3` | O mesmo pacote | Sem direitos reservados; crédito não necessário |

## Recomendações

- Use formatos leves, como `.ogg` para música e `.wav` ou `.mp3` para efeitos curtos.
- Normalize o volume para evitar diferenças bruscas entre arquivos.
- Documente a origem dos áudios quando forem externos.