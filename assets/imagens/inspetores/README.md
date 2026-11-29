# Inspetores da loja

Quatorze PNGs RGBA com fundo transparente: nove retratos e cinco sprites de
costas. Três retratos foram extraídos diretamente do PDF; as demais artes
foram geradas com `image_gen`. Os prompts completos estão em `prompts.json`
e `prompts-personagens-pdf.json`.

Os retratos da loja mostram os personagens apenas da cintura para cima,
com enquadramento inspirado na página 2 do PDF e poses diferentes:

- Helena: braços cruzados.
- Caio: anotando na prancheta.
- Lívia: uma mão na cintura, outra segurando a prancheta.
- Bruno: sinal de positivo com a prancheta junto ao corpo.
- Aurora: ajustando o capacete dourado.
- GOAT: ajustando os óculos, com o outro braço apoiado junto ao peito.
- Davi: braços cruzados, capacete ciano, uniforme cinza e faixas laranja.
- Yasmin: mão na cintura e prancheta, cabelo roxo, capacete laranja e uniforme petróleo.
- Rafael: sinal de positivo e prancheta, capacete branco e uniforme vinho.

| ID persistido | Nome | Preço | Retrato da loja | Sprite da partida |
|---|---|---:|---|---|
| padrao | Helena | grátis | helena_frente.png | inspetor_a.png existente |
| petroleo | Caio | 180 | caio_frente.png | existente com uniforme petróleo |
| violeta | Lívia | 450 | livia_frente.png | existente com uniforme violeta |
| aco | Bruno | 850 | bruno_frente.png | existente com uniforme aço |
| davi | Davi | 1.350 | davi_frente.png | davi_costas.png |
| yasmin | Yasmin | 2.200 | yasmin_frente.png | yasmin_costas.png |
| rafael | Rafael | 3.200 | rafael_frente.png | rafael_costas.png |
| dourada | Aurora | 5.000 | aurora_frente.png | aurora_costas.png |
| goat | GOAT | 10.000 | goat_frente.png | goat_costas.png |

Os IDs anteriores foram preservados. Os novos preços só afetam compras futuras;
quem já comprou mantém a skin sem cobrança adicional. O catálogo se ordena
automaticamente por preço. Nenhum cosmético muda regras,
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
- Davi, Yasmin e Rafael usam os retratos originais da página 2 do PDF, extraídos
  com as máscaras alfa (respectivamente imagens 11/12, 13/14 e 15/16).
  Seus sprites de costas foram gerados para corresponder a esses retratos.

## Integração

`src/loja.py` mantém nomes, preços e caminhos. `src/desenho.py` usa retratos
somente na loja e sprites de costas durante a partida. As imagens preservam
proporção, transparência e alinhamento pela base, com `pygame.transform.scale`
sem suavização. As margens transparentes são desconsideradas ao dimensionar.
Os arquivos gerados permanecem na resolução nativa. A loja encaixa os bustos
em 184 × 184 px, mostrando rosto e uniforme maiores; os sprites de costas
continuam de corpo inteiro, encaixados em 76 × 132 px durante a partida.

A loja mostra três personagens por página, em três páginas. Botões ANTERIOR
e PRÓXIMA têm setas visíveis e são clicáveis; PgUp/PgDn também troca a página.
Clique no cartão ou setas do teclado seleciona. Enter compra/equipa, Esc ou M
volta. Os botões das extremidades ficam desabilitados. Os estados são DISPONÍVEL,
COMPRADO e EQUIPADO. Se faltar um retrato, a loja informa sua ausência em vez
de mostrar outro personagem.

## Verificação

- Sintaxe dos módulos alterados conferida com `ast.parse`.
- Os PNGs foram carregados e possuem pixels transparentes.
- Prévias visuais em 800 × 600 inspecionadas em `output/loja-inspetores/`.
  Usam saldo e compras fictícios e não escrevem na carteira real.
- Nenhum teste automatizado de regras, compra ou persistência foi criado ou
  executado. Jogabilidade, compra, troca e reabertura ficam para teste manual.
