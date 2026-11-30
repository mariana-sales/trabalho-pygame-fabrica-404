# Proposta do Jogo (versão final)

## 1. Nome do Jogo

Fábrica 404 — Controle de Qualidade

## 2. Integrantes do grupo

- Kauan Victor Silva Pereira
- Mariana Sales Oliveira

## 3. Tema escolhido

**Tema:**

Confiabilidade de sistemas inteligentes e supervisão humana em processos automatizados.

**Como esse tema se relaciona com o jogo?**

A IA da fábrica recomenda aprovar ou rejeitar cada produto, mas erra em parte deles; quem a segue sem conferir acumula erros e perde. O jogador atua como inspetor humano: analisa as características de cada produto e revisa a recomendação. Depois de cada inspeção, uma mensagem curta informa o resultado, e a tela final explica todos os erros da partida, permitindo comparar a decisão humana com a recomendação da IA. Assim o jogo trabalha confiabilidade, transparência e supervisão humana.

A IA do jogo é uma simulação local por regras e sorteio. Não utiliza modelo treinado, serviço externo ou API de inteligência artificial durante a partida.

## 4. Tipo de jogo

**Tipo escolhido:**

Arcade de classificação com tomada de decisão: o jogador movimenta um personagem entre as faixas de uma esteira e decide sobre cada produto dentro de prazos individuais.

## 5. Descrição geral do jogo

**Descrição:**

A tela, de 800 × 600, mostra uma fábrica ilustrada com três esteiras paralelas, portas, uma zona de inspeção, um painel com as características do produto e da recomendação da IA, e as informações da partida (pontos, erros, avanço e recorde). O jogador controla um inspetor que se move horizontalmente entre as três faixas.

Até três produtos podem estar ativos ao mesmo tempo, com no máximo um por faixa. Eles surgem ao fundo, atravessam as portas e param na zona de inspeção. O painel mostra as características e a recomendação da IA para o produto da faixa em que o inspetor está. Cada produto tem características que indicam se está adequado ou defeituoso (embalagem amassada, etiqueta incompleta ou código ilegível). Os defeitos são informados por texto; as imagens dos produtos são neutras e não determinam se há defeito.

A decisão só é aceita quando o inspetor está na faixa do produto e o produto colide com a zona de inspeção, já depois de atravessar a porta. Cada produto tem um prazo para o inspetor chegar à faixa e outro para decidir; se um prazo esgota, o produto conta como não inspecionado.

Exemplo: o produto 4 chega na faixa 2 com embalagem amassada, etiqueta incompleta e código ilegível, mas a IA recomenda aprovar. A decisão correta é rejeitar.

## 6. Objetivo do jogador

**Objetivo:**

Somar acertos analisando as características de cada produto, em vez de seguir cegamente a recomendação da IA, e evitar o 3º erro. O jogo tem dois modos:

- **Fases:** a quantidade de produtos é 10, 15, 15, 20, 20, 25, 25... (10 + 5 × (fase // 2)). O nível de dificuldade aumenta nas fases 3, 5, 7... Concluir uma fase abre a tela de transição para a próxima.
- **Infinito:** não há quantidade final. A dificuldade aumenta depois de intervalos sorteados de 8 a 12 produtos concluídos, sem avisar o jogador.

Pontos, erros, estatísticas da IA e histórico são acumulados entre as fases da mesma sessão; avançar de fase não devolve as chances perdidas. Começar uma nova partida reinicia esses contadores, preservando o recorde e o perfil da loja.

## 7. Regras principais

- Regra 1: Qualquer defeito exige rejeição; sem defeitos, a resposta correta é aprovação.
- Regra 2: Cada acerto soma 10 pontos ao placar e 10 ao saldo de compras. Uma decisão errada ou um prazo esgotado soma um erro. O 3º erro encerra a partida.
- Regra 3: O primeiro produto é liberado imediatamente; os seguintes respeitam o intervalo de chegada e a disponibilidade de uma faixa.
- Regra 4: Na zona, o produto tem um prazo para o inspetor chegar à faixa. Depois da chegada, começa o prazo de decisão. Sair da faixa não pausa esse segundo relógio.
- Regra 5: Ao esgotar qualquer prazo, o jogo finaliza automaticamente o produto como não inspecionado, contando como erro.
- Regra 6: Uma mensagem de resultado dura 1,2 segundo e não interrompe os movimentos, as decisões nem os prazos dos outros produtos.
- Regra 7: A IA erra em parte das recomendações. Em cada fase, metade dos produtos é defeituosa e 40% das recomendações são incorretas (`int(total * 0.4)`), com posições sorteadas; na primeira fase são 10 produtos, 5 defeituosos e 4 recomendações incorretas. O Infinito começa com essa mesma fila; depois, cada novo produto tem 50% de chance de ser defeituoso e 40% de receber recomendação incorreta, sem garantia de proporção exata em toda a sessão.

## 8. Condição de vitória (conclusão de fase)

**Condição de vitória:**

O jogo não tem vitória final. No modo Fases, concluir todos os produtos de uma fase sem atingir o 3º erro leva à tela de fase concluída: `Enter` inicia a próxima fase e `M` volta ao menu. Não há uma última fase, e o modo Infinito não tem fim; o desempenho é medido por pontos e recorde. O recorde também é atualizado ao concluir uma fase.

## 9. Condição de derrota ou encerramento

**Condição de derrota ou encerramento:**

O jogador perde ao cometer o 3º erro, seja por decisão errada ou por prazo esgotado. A tela final mostra pontos, recorde, total de erros, quantas vezes a IA errou e quantas o jogador corrigiu.

Todos os erros da partida aparecem em ordem, um por página, com produto, fase, faixa, decisão tomada, resposta correta, defeitos e recomendação da IA. Os erros por prazo distinguem o prazo para chegar à faixa do prazo para decidir. O histórico permanece entre as fases, é zerado em uma nova partida e não é salvo em disco.

## 10. Elementos do jogo

- **Personagem ou elemento principal:** inspetor de qualidade controlado pelo jogador, que se move entre as três faixas. Na loja há nove inspetores (aparência cosmética); 
- **Obstáculos ou desafios:** vários produtos simultâneos, prazos individuais, recomendações incorretas da IA e dificuldade crescente (esteira mais rápida, prazos e intervalos menores).
- **Itens ou objetos de interação:** oito tipos de produto (Caixa, Pacote, Garrafa, Lata, Frasco, Peça mecânica, Bobina e Bateria), três defeitos possíveis (embalagem amassada, etiqueta incompleta e código ilegível), a recomendação da IA, as portas e a zona de inspeção, e a mensagem de resultado.
- **Pontuação, vidas, tempo ou progresso:** pontuação por acertos, contador de erros (limite de 3), avanço da fase, barras de prazo sobre os produtos, recorde salvo em arquivo e saldo de compras da loja.
- **Menu e loja:** menu inicial com Infinito, Fases e Loja; a loja vende inspetores com os pontos acumulados. Detalhes e preços no [README](../README.md).

## 11. Controles

**Controles:**

- Menu: clique nos painéis ou setas e `Enter`; `1` abre Fases, `2` abre Infinito, `3` ou `L` abre a Loja.
- Partida: seta para esquerda / seta para direita mudam de faixa; tecla A aprova; tecla R rejeita.
- Loja: clique ou setas selecionam; `Enter` compra e equipa, ou equipa um item já adquirido; botões com setas ou `PgUp`/`PgDn` trocam de página; `Esc` ou `M` volta ao menu.
- Fase concluída: `Enter` inicia a próxima fase; `M` volta ao menu.
- Tela final: botões, setas, `PgUp`/`PgDn` ou roda do mouse percorrem os erros; `Enter` reinicia; `M` volta ao menu.
- Saída: tecla `Esc` encerra o jogo, exceto na loja, onde volta ao menu.

`M` não volta ao menu durante a partida. A janela principal tem tamanho fixo de 800 × 600.

## 12. Principais dificuldades esperadas

- Dificuldade 1: Sincronizar a movimentação do inspetor com a faixa e a posição de vários produtos ao mesmo tempo, com prazos independentes, para saber quando cada decisão é válida.
- Dificuldade 2: Simular a IA de modo que erre em uma proporção definida dos produtos, com posições sorteadas, e gerar o feedback e o histórico correspondentes.
- Dificuldade 3: Organizar o código em funções e módulos, escrever testes para as regras e trabalhar em dupla com Git e GitHub sem conflitos.
- Dificuldade 4: Ajustar o ritmo (intervalo entre produtos, prazos e velocidade) para que a dificuldade cresça de forma justa. Os valores e a comparação com versões anteriores estão em [balanceamento.md](balanceamento.md).

## 13. Escopo mínimo para a entrega final (escopo entregue)

**Escopo:**

O escopo mínimo previsto foi cumprido e ampliado. A versão entregue tem: tela com esteiras de três faixas e zona de inspeção; inspetor controlado pelo teclado; vários produtos com prazos individuais; recomendação simulada da IA que erra em parte dos produtos; decisão com as teclas A e R; mensagem de resultado e histórico de todos os erros; pontuação, contador de erros e avanço na tela; modos Fases e Infinito; recorde salvo em arquivo; menu inicial; loja de inspetores com carteira persistente; imagens geradas com auxílio de IA; e áudio, com música de fundo e efeitos sonoros de clique de menu, acerto e erro.

## 14. Possíveis melhorias, caso haja tempo

- Melhoria 1: IA com viés, que ignora um tipo de defeito, gerando erros com um padrão que o jogador pode aprender a reconhecer. Não implementada; continua como possibilidade futura.
- Melhoria 2: Mais tipos de produtos e dificuldade crescente. Implementada: oito tipos de produto e progressão de dificuldade nos dois modos. Não há novos tipos de defeito (continuam três) nem defeitos visuais específicos nos sprites.
- Melhoria 3: Menu inicial, efeitos sonoros e ranking das melhores pontuações. O menu inicial e os efeitos sonoros foram implementados; o ranking não foi.

## 14. Possíveis melhorias, caso haja tempo

**Melhorias previstas na primeira versão e situação atual:**

- Melhoria 1: IA com viés, que ignora um tipo de defeito, gerando erros com um padrão que o jogador pode aprender a reconhecer. **Não implementada.**
- Melhoria 2: Mais tipos de produtos e defeitos, com velocidade da esteira e dificuldade crescentes. **Implementada em parte:** são oito tipos de produto e a dificuldade cresce nos dois modos (esteira mais rápida, prazos e intervalos menores). Os defeitos continuam sendo três.
- Melhoria 3: Menu inicial com instruções, efeitos sonoros e ranking das melhores pontuações. **Implementada em parte:** o menu inicial existe (com Fases, Infinito e Loja, e os controles aparecem no rodapé durante o jogo). Os efeitos sonoros foram implementados com música de fundo e sons de clique de menu, de acerto e de erro; não há som de produto criado. O ranking não foi implementado.

**Melhorias futuras:**

- IA com viés identificável, para que o jogador aprenda a reconhecer o padrão de erro.
- Mais sons: um efeito para a criação de cada produto e outros eventos do jogo (música de fundo e sons de menu, acerto e erro já existem).
- Ranking das melhores pontuações.
- Mais tipos de defeito e defeitos visuais específicos nos sprites dos produtos.
- Mais testes automatizados, cobrindo a loja, o histórico de erros, a progressão do modo Infinito e os valores de ritmo.

## 15. Organização do código

O código segue o template da disciplina, com as responsabilidades divididas em módulos:

- `main.py`: ponto de entrada.
- `src/jogo.py`: loop principal, eventos, decisões, finalização e atualização dos produtos.
- `src/funcoes.py`: geração de produtos, regras, estado, progressão e histórico de erros.
- `src/config.py`: parâmetros, nomes de produtos, defeitos, caminhos e layout.
- `src/transporte.py`: deslocamento com tempo real (delta time), escala e retângulos dos produtos.
- `src/desenho.py`: cenário, menu, loja, inspeção e telas de resultado.
- `src/interface.py`: geometria compartilhada entre desenho e cliques.
- `src/loja.py`: catálogo de inspetores, compras e carteira persistente.
- `src/dados.py`: leitura e gravação do recorde.
- `src/audio.py`: música de fundo e efeitos sonoros, com fila para que acerto e erro não se sobreponham.
- `src/previa.py`: prévia visual independente, com dados fictícios.
- `tests/`: testes automatizados com pytest.

Os módulos estão descritos com mais detalhe em [src/README.md](../src/README.md).

## 16. Estruturas de dados

- **Dicionários:** cada produto é um dicionário com nome, faixa, lista de defeitos e recomendação da IA; a resposta correta é derivada dos defeitos, e não guardada separadamente, para evitar dados contraditórios. O estado da sessão reúne modo, fase, nível de dificuldade, placar, erros, estatísticas da IA, produtos ativos (com posição e prazos individuais) e histórico. O perfil da loja guarda saldo, IDs comprados e ID equipado.
- **Listas:** produtos da partida, produtos ativos, defeitos de cada produto e histórico de erros.
- **Tuplas:** posições das faixas, geometria do menu e da loja e catálogo de inspetores.

## 17. Uso de arquivos

- `data/recorde.txt`: melhor pontuação. É lido ao abrir o jogo e atualizado quando a pontuação supera o valor anterior, na derrota ou ao concluir uma fase. Sair no meio da partida não grava um novo recorde.
- `data/inspetores.json`: carteira, compras e inspetor equipado. Cada acerto tenta salvar o saldo na hora; compras e trocas só são confirmadas depois de gravadas. A escrita usa arquivo temporário e substituição, e falhas geram aviso sem encerrar a partida. Arquivo ausente ou inválido usa saldo zero e o inspetor padrão.
- O histórico de erros existe apenas em memória.

Detalhes em [data/README.md](../data/README.md).

## 18. Testes e validação

Os testes automatizados usam pytest, e na última execução passaram os 137 testes. Cobrem as regras (resposta correta, pontuação, erros, sorteio da IA), o transporte a 30, 60 e 144 FPS, as portas e a zona, a decisão só na zona e na faixa certa, a mensagem de resultado, a fase concluída, a derrota no 3º erro, o início dos dois modos, a persistência do recorde um ciclo completo pelo loop real com teclas simuladas e o áudio (arquivos, fila dos efeitos e pontos em que cada som toca, com um mixer simulado).

Não têm testes automatizados: loja e perfil, histórico de erros, a progressão do modo Infinito e os valores de ritmo e o som real nas caixas. Essas partes e a jogabilidade foram validadas jogando pelos autores. O resultado e o roteiro estão em [tests/README.md](../tests/README.md).

## 19. Recursos utilizados

Python e Pygame, a partir do template oficial da disciplina, e pytest nos testes. As fontes vêm das fontes do sistema, obtidas pelo Pygame. As artes do jogo (cenário, esteiras, portas, zona, inspetores e produtos) foram geradas com auxílio de inteligência artificial e ficam em `assets/imagens/`. A música de fundo e os efeitos sonoros vêm de terceiros e ficam em `assets/sons/`; a origem e as licenças estão em `assets/sons/README.md`. Os recursos externos são identificados no `README.md`.

## 20. Originalidade e autoria

A ideia, as regras, as interações e a implementação foram desenvolvidas pelo grupo a partir do template oficial da disciplina e dos conteúdos estudados. Não há reaproveitamento de jogos de semestres anteriores nem cópia de tutoriais ou repositórios. Os recursos externos estão identificados no `README.md`, e as artes foram geradas com auxílio de inteligência artificial.