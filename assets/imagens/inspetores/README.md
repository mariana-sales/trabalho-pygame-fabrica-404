# Inspetores da loja

Oito PNGs RGBA gerados com a ferramenta integrada `image_gen`, com fundo
transparente. Os prompts completos estão em `prompts.json`.

Os seis retratos da loja mostram os personagens apenas da cintura para cima,
com enquadramento inspirado na página 2 do PDF e poses diferentes:

- Helena: braços cruzados.
- Caio: anotando na prancheta.
- Lívia: uma mão na cintura, outra segurando a prancheta.
- Bruno: sinal de positivo com a prancheta junto ao corpo.
- Aurora: ajustando o capacete dourado.
- GOAT: ajustando os óculos, com o outro braço apoiado junto ao peito.

| ID persistido | Nome | Preço | Retrato da loja | Sprite da partida |
|---|---|---:|---|---|
| padrao | Helena | grátis | helena_frente.png | inspetor_a.png existente |
| petroleo | Caio | 100 | caio_frente.png | existente com uniforme petróleo |
| violeta | Lívia | 200 | livia_frente.png | existente com uniforme violeta |
| aco | Bruno | 300 | bruno_frente.png | existente com uniforme aço |
| dourada | Aurora | 400 | aurora_frente.png | aurora_costas.png |
| goat | GOAT | 500 | goat_frente.png | goat_costas.png |

Os quatro IDs e preços anteriores foram preservados. Os dois novos preços
seguem os incrementos de 100 pontos do catálogo. Nenhum cosmético muda regras,
velocidade, prazo, pontuação ou dificuldade.

## Referências e identidade

- Helena, Caio, Lívia e Bruno correspondem aos quatro modelos já existentes
  no código: capacete amarelo, cabelo vermelho preso, faixas
  amarelo-esverdeadas e as respectivas cores de uniforme.
- Aurora usa a inspetora dourada da página 2 de
  `Fabrica_404_Decisoes_e_Melhorias.pdf`: cabelo castanho, capacete e roupa
  dourados, sombras bronze e luvas.
- GOAT usa o professor da mesma página: óculos redondos pretos com lentes
  amareladas, bigode escuro, cabelo curto, sorriso, capacete amarelo com detalhe
  ciano e uniforme azul com faixas ciano e crachá. O retrato foi simplificado
  para combinar com os pixels e as proporções do jogo.
- As imagens incorporadas no PDF foram extraídas com suas máscaras alfa.
  Não foi encontrado um arquivo separado do professor nem sua arte de costas.
  O usuário autorizou usar a referência do PDF e criar o par frontal/costas.
  As versões de costas de GOAT e Aurora são novas, feitas a partir dos novos
  retratos e da pose do sprite original; não são apresentadas como artes antigas.

## Integração

`src/loja.py` mantém nomes, preços e caminhos. `src/desenho.py` usa retratos
somente na loja e sprites de costas durante a partida. As imagens preservam
proporção, transparência e alinhamento pela base, com `pygame.transform.scale`
sem suavização. As margens transparentes são desconsideradas ao dimensionar.
Os arquivos gerados permanecem na resolução nativa. A loja encaixa os bustos
em 184 × 184 px, mostrando rosto e uniforme maiores; os sprites de costas
continuam de corpo inteiro, encaixados em 76 × 132 px durante a partida.

A loja mostra três personagens por página; a página acompanha a seleção pelas
setas. Enter compra/equipa, Esc ou M volta. Os estados são DISPONÍVEL,
COMPRADO e EQUIPADO. Se faltar um retrato, a loja informa sua ausência em vez
de mostrar outro personagem.

## Verificação

- Sintaxe dos módulos alterados conferida com `ast.parse`.
- Todos os oito PNGs foram carregados e possuem pixels transparentes.
- Prévias visuais em 800 × 600 inspecionadas em `output/loja-inspetores/`.
  Usam saldo e compras fictícios e não escrevem na carteira real.
- Nenhum teste automatizado de regras, compra ou persistência foi criado ou
  executado. Jogabilidade, compra, troca e reabertura ficam para teste manual.
