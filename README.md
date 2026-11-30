# Fábrica 404 — Controle de Qualidade

Projeto final da disciplina de Introdução a Algoritmos/Programação, desenvolvido com Python e Pygame.

Um jogo arcade em que o jogador é um inspetor humano que revisa as recomendações de uma inteligência artificial de controle de qualidade, que às vezes erra. Tema: Inteligência Artificial no Cotidiano — Aplicações e Uso Responsável (confiabilidade e supervisão humana).

> Status: em desenvolvimento. A proposta completa está em `docs/proposta.MD`.

## Integrantes do grupo

- Kauan Victor Silva Pereira
- Mariana Sales Oliveira

## Estrutura do projeto

- `main.py`: ponto de entrada da aplicação.
- `src/`: código-fonte principal do jogo (loop, regras, desenho, áudio, loja e dados). Veja [src/README.md](src/README.md).
- `assets/`: artes do jogo em `imagens/` e músicas e efeitos sonoros em `sons/`. Veja [assets/sons/README.md](assets/sons/README.md).
- `data/`: arquivos persistentes (recorde e carteira de inspetores).
- `tests/`: testes unitários com `pytest`. Veja [tests/README.md](tests/README.md).
- `docs/`: documentação do projeto, incluindo a proposta e o balanceamento.

## Descrição do jogo

Em Fábrica 404, uma fábrica usa inteligência artificial para classificar produtos, mas o sistema comete erros. O jogador controla um inspetor que se move entre as três faixas de uma esteira. Produtos chegam em sequência e podem estar ativos ao mesmo tempo em faixas diferentes. Cada um avança pela esteira com características que indicam se está adequado ou defeituoso. A IA recomenda aprovar ou rejeitar, e essa recomendação pode estar errada.

O jogador precisa acompanhar as três faixas, mover o inspetor até a faixa de cada produto e decidir quando ele tocar a zona de inspeção. Cada produto tem seu próprio prazo: deixar um produto passar sem inspeção conta como erro. O resultado aparece em uma mensagem curta sem pausar as outras esteiras.

## Modos de jogo

- **Fases:** começa com 10 produtos. A quantidade passa para 15 nas fases 2 e 3, 20 nas fases 4 e 5, e aumenta em mais 5 a cada duas fases. A dificuldade aumenta nas fases 3, 5, 7 e assim por diante, reduzindo o tempo de decisão e acelerando a esteira.
- **Infinito:** não tem quantidade final. A velocidade e a pressão do tempo aumentam em intervalos variáveis, sem indicar ao jogador exatamente quando ocorrerá o próximo aumento.

## Loja de inspetores

No menu, use `3`, `L` ou clique em **Loja de inspetores**. Navegue com as
setas ou clique no cartão e pressione `Enter` para comprar e equipar, ou
equipar um item já comprado. Os botões **ANTERIOR/PRÓXIMA**, com setas visíveis,
e `PgUp/PgDn` trocam de página. `Esc` ou `M` volta ao menu.

São nove modelos em três páginas, ordenados por preço: **Helena grátis,
Caio 180, Lívia 450, Bruno 850, Davi 1.350, Yasmin 2.200, Rafael 3.200,
Aurora (dourada) 5.000 e GOAT 10.000 pontos**. A loja mostra nome, preço,
saldo e situação: disponível, comprado ou equipado. Os retratos são bustos
com poses diferentes; durante a partida são usados sprites de costas.
As skins são cosméticas. Artes e referências:
[catálogo de inspetores](assets/imagens/inspetores/README.md).

Cada acerto credita 10 pontos ao **saldo de compras**, salvo imediatamente e
acumulado entre partidas. Comprar não reduz a pontuação da partida nem o recorde.
O arquivo `data/inspetores.json` guarda saldo, compras e aparência equipada;
reiniciar a partida ou o aplicativo mantém a seleção. Arquivo ausente ou inválido
inicia com saldo zero e Helena disponível. Se a gravação falhar, o jogo avisa:
ganhos ficam em memória e compras não são confirmadas até poder salvar.

## Objetivo do jogador

Conferir as características de cada produto em vez de seguir cegamente a recomendação da IA. No modo Fases, concluir cada fase libera a próxima; nos dois modos, a partida termina ao cometer o 3º erro.

## Regras do jogo

- Produtos chegam inicialmente a cada 3 segundos e podem ocupar as três faixas simultaneamente; cada faixa tem no máximo um produto ativo. O intervalo diminui gradualmente até 1,5 segundo.
- O inspetor inspeciona o produto da faixa em que está. O painel mostra as características, a recomendação da IA e o prazo do produto na zona; barras sobre os produtos indicam o tempo restante.
- A IA recomenda aprovar ou rejeitar cada produto e pode errar. Na primeira fase, são 10 produtos, 5 defeituosos e 4 recomendações incorretas.
- O jogador move o inspetor até a faixa do produto e pode decidir assim que ele colide com a zona de inspeção. Nesse ponto ele já atravessou completamente a porta. Os prazos continuam correndo nas outras faixas enquanto o jogador decide.
- Se o produto tiver qualquer defeito, a resposta correta é rejeitar; sem defeitos, é aprovar. Cada acerto vale +10 pontos; cada erro aumenta em 1 o contador de erros.
- Quando uma inspeção termina, o produto sai do jogo e uma mensagem breve informa o resultado; o transporte e os prazos dos outros produtos não são interrompidos.
- No início, cada produto na zona dá até 3,5 segundos para chegar à faixa e 6 segundos para decidir após a chegada do inspetor. O prazo de decisão diminui gradualmente até 2,4 segundos. Depois que o inspetor chega à faixa, o prazo de decisão continua correndo mesmo que ele saia dela. [Parâmetros e valores anteriores](docs/balanceamento.md).
- Na tela final, o jogo explica todos os erros da partida (detalhes abaixo).

## Histórico de erros

A tela final conserva pontos, recorde, erros e estatísticas da IA. Apresenta
**todos os erros em ordem, um por página**, com fase, produto, faixa, tipo do
erro, decisão tomada, decisão correta, defeitos (ou ausência deles) e
recomendação da IA. Expirações distinguem chegar à faixa e decidir após chegar.

Cada registro copia os dados do produto finalizado uma única vez. O histórico
é preservado entre fases da mesma sessão e zerado ao começar uma nova partida.
Se vários prazos expirarem no mesmo quadro, são processados na ordem dos
produtos ativos, até atingir o limite de erros.

Use os botões **ANTERIOR/PRÓXIMO**, setas, `PgUp/PgDn` ou roda do mouse.
`Enter` reinicia e `M` volta ao menu.

## Catálogo de produtos

O sorteio dos dois modos usa oito tipos: **Caixa, Pacote, Garrafa, Lata, Frasco,
Peça mecânica, Bobina e Bateria**.

Todos têm arte neutra: defeitos são sorteados independentemente e descritos no
painel. O catálogo e o mapeamento de arquivos ficam juntos em `src/config.py`,
evitando nomes sem arte correspondente. Os PNGs ficam em
`assets/imagens/fabrica404_v2/`; escala proporcional por vizinho mais próximo
mantém o encaixe na esteira. Se uma arte estiver ausente ou ilegível, um ícone
informativo mantém o produto visível e a partida continua; ele não indica defeito.

## Controles

- Tela inicial: setas escolhem e `Enter` abre. Atalhos: `1` Fases, `2` Infinito, `3`/`L` loja. Os três painéis também aceitam clique. Infinito fica à esquerda, Fases no centro e Loja à direita; recorde e saldo aparecem nos painéis menores entre eles.
- Loja: clique/setas selecionam; `PgUp/PgDn` ou botões trocam de página; `Enter` compra/equipa; `Esc`/`M` volta ao menu.
- Setas esquerda e direita: mudar de faixa.
- A: aprovar o produto.
- R: rejeitar o produto.
- Esc: sair do jogo (na loja, volta ao menu).
- Enter na tela final: jogar novamente no mesmo modo.
- Setas, `PgUp/PgDn`, roda do mouse ou botões na tela final: navegar pelos erros.
- Enter entre fases: iniciar a próxima fase.
- M: voltar ao menu (tela final, fase concluída e loja).

O feedback de cada inspeção é breve e não bloqueia as decisões ou o movimento dos produtos. Nos menus e resultados, as setas navegam pela interface.
O recorde é salvo ao terminar a partida ou ao concluir uma fase, apenas se superar o valor anterior.

## Áudio

O jogo tem música de fundo e três efeitos sonoros:

- **Música de fundo:** toca em loop do início ao fim do jogo, inclusive no menu, na loja e na tela final.
- **Clique de menu:** toca quando uma opção do menu inicial é de fato selecionada (clique, `Enter` ou atalhos `1`, `2`, `3`/`L`), inclusive ao abrir a loja. Mover o destaque com as setas, passar o mouse e navegar dentro da loja não tocam o som.
- **Acerto e erro:** tocam quando o produto é finalizado. O prazo expirado conta como erro e toca o som de erro.
- Os efeitos de acerto e erro nunca se sobrepõem: se vários produtos forem finalizados quase juntos (por exemplo, prazos expirando no mesmo quadro), cada som espera o anterior terminar. A música e o clique de menu não esperam.

Se o dispositivo de áudio ou algum arquivo não estiver disponível, o jogo continua normalmente, sem som. Os caminhos e os volumes ficam em `src/config.py`, e a lógica em `src/audio.py`.

## Como executar o projeto

```bash
git clone https://github.com/mariana-sales/trabalho-pygame-fabrica-404.git
cd trabalho-pygame-fabrica-404
pip install -r requirements.txt
python main.py
```

## Como executar os testes

```bash
python -m pytest
```

## Como o jogo é organizado

A fábrica preenche a janela de 800 × 600. O cenário reúne fundo, esteiras,
portas com luzes por ocupação, zona de inspeção, inspetor, HUD compacto, painel
da IA translúcido e destaque ciano na faixa do inspetor.

O transporte usa tempo real (delta time): o produto surge no vão da parede,
passa pela porta e para na zona; a porta fecha após a passagem completa. Os
produtos avançam em paralelo com prazos independentes: o painel mostra o item
na faixa do inspetor e barras indicam os prazos ativos. O texto de feedback
vem das regras, e o desenho acrescenta o destaque de correção ou divergência
da IA. Os módulos estão descritos em [src/README.md](src/README.md).

Uma prévia visual independente, com dados fictícios, mostra as telas sem
iniciar uma partida e não salva recorde:

```powershell
.venv\Scripts\python.exe -m src.previa
.venv\Scripts\python.exe -m src.previa --tamanho 1280x720
```

Nela, Espaço alterna os exemplos e Esc sai; a janela pode ser redimensionada.

## Validação

Na última execução, `python -m pytest` passou com **137 testes**. Eles cobrem
transporte a 30/60/144 FPS, portas e zona, decisão só na zona e na faixa certa,
mensagem de resultado, fase concluída, derrota no 3º erro, início dos modos
Fases e Infinito, persistência do recorde e um ciclo completo pelo loop real
(menu, fase concluída, próxima fase e derrota) com teclas simuladas e SDL sem
janela. Os testes de desenho cobrem outras resoluções. Os testes de áudio usam
um mixer simulado e cobrem os arquivos, a fila dos efeitos de decisão e os
pontos em que cada som é acionado.

Não têm testes automatizados: loja e perfil, histórico de erros, a progressão
do modo Infinito, os valores de ritmo e o som que sai de fato nas caixas (volume
e qualidade). Essas partes foram validadas jogando
pelos autores, com o roteiro de [tests/README.md](tests/README.md#validação-manual).

## Recursos externos utilizados

- **Python e Pygame:** execução e desenho do jogo (`requirements.txt`). `pytest` é usado nos testes.
- **Fontes:** obtidas pelo Pygame a partir das fontes do sistema (Segoe UI, quando disponível); nenhum arquivo de fonte é distribuído.
- **Artes:** todas as imagens do jogo foram geradas com auxílio de inteligência artificial. Ficam em `assets/imagens/`: `fabrica404/` (fundo, portas, zonas e inspetor), `fabrica404_v2/` (esteiras e produtos) e `inspetores/` (retratos e sprites de costas da loja).
- **Música de fundo:** "Arcade Puzzler" (loop), de Eric Matyas ([soundimage.org](https://www.soundimage.org)), obtida em [OpenGameArt](https://opengameart.org/content/arcade-puzzler-looping). Uso com crédito ao autor.
- **Efeitos sonoros:** clique de menu, acerto e erro vêm de um pacote do [OpenGameArt](https://opengameart.org/node/165875), sem direitos reservados e sem necessidade de crédito. Os arquivos foram apenas renomeados, sem edição. Detalhes em [assets/sons/README.md](assets/sons/README.md).