# Testes e integração — Fábrica 404

## Executar

```powershell
.venv\Scripts\python.exe main.py
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m src.previa
```

Jogo: setas esquerda/direita mudam de faixa; A aprova, R rejeita, Esc fecha o
jogo (na loja, volta ao menu). Enter reinicia na tela final ou abre a próxima
fase; M volta ao menu. Decisões e movimento ficam bloqueados na tela final.
Na prévia independente, Espaço alterna exemplos; ela não grava recorde.

## Resultado dos testes

Na última execução, `python -m pytest` passou com 137 testes, sem falhas e sem
xfail. Os testes cobrem o fluxo de produtos em paralelo (`produtos_ativos`).

- test_logica.py: movimento, sorteio 10/5/4, decisões, pontuação, contadores,
  desfechos, texto de feedback e início dos modos Fases e Infinito.
- test_dados.py: arquivo ausente/inválido e leitura/gravação em pasta temporária.
- test_desenho.py: imutabilidade de estado/Rects, sprites visíveis, portas/luzes,
  destaque que acompanha a faixa do inspetor, mensagem de resultado, animação e
  diferentes resoluções.
- test_transporte.py: velocidade a 30/60/144 FPS, escala gradual, parada, portas,
  decisão só na zona e na faixa certa, partida completa (fase concluída com 10
  acertos e derrota com 3 erros) sem repetir decisões.
- test_audio.py: arquivos de áudio presentes, música em loop, arquivo ou mixer
  ausente sem erro, clique que não espera os efeitos de decisão, fila que toca
  acerto e erro um de cada vez, e os pontos de acionamento em `jogo.py` (menu
  por teclado e mouse, sem som ao navegar ou dentro da loja, acerto, erro e
  prazo expirado). Usa um mixer simulado, sem depender de placa de som.
- test_integracao.py: decisão na primeira colisão com porta já fechada,
  duração da mensagem de resultado a 30/60/144 FPS, derrota no décimo produto,
  persistência do recorde após nova sessão e pontuação menor, textos dentro do
  painel e ciclo completo pelo loop real: menu, fase concluída, próxima fase e
  derrota, com teclas simuladas.

O teste do loop usa o desenho real, tempo acelerado, recorde e perfil
temporários. SDL dummy permite executar sem janela.

## Limites da cobertura

O prazo automático de inspeção existe: `atualizar` finaliza o produto com
decisão `None` quando o prazo de chegada ou o de decisão expira. O tratamento
da decisão `None` (pontuação e texto de feedback) é testado na lógica, mas a
expiração disparada pelo loop não tem teste automatizado.

Não têm testes automatizados:

- loja, compra e equipamento de inspetores, e persistência do perfil e do saldo;
- navegação das páginas do histórico de erros;
- o modo Infinito além do início de partida (aumento de dificuldade e produtos
  infinitos);
- os valores de ritmo: prazos de chegada e de decisão, intervalo entre produtos,
  dificuldade por nível e quantidade de produtos por fase;
- o som real nas caixas: volume, equilíbrio entre música e efeitos e carregamento
  dos `.mp3` e `.ogg` no dispositivo de áudio (os testes usam um mixer simulado);

## Validação manual

As partes sem teste automatizado, e a sensação de jogo, foram validadas jogando
pelos autores, seguindo este roteiro:

- Menu: abrir cada opção por clique, setas + Enter e atalhos 1, 2, 3.
- Modo Fases: decisão correta, incorreta e tempo esgotado; mensagem de
  resultado (verde, vermelho e amarelo); decisão ignorada fora da zona ou em
  outra faixa; fase concluída e início da fase seguinte.
- Derrota no 3º erro; tela final com navegação pelo histórico de erros;
  Enter reinicia e o histórico anterior não aparece na nova partida.
- Modo Infinito: produtos contínuos, aumento gradual de dificuldade e fim no 3º erro.
- Recorde: atualizado ao terminar ou concluir fase, mantido ao reabrir o jogo
  e não reduzido por uma pontuação menor.
- Loja: navegar pelas páginas, recusa sem saldo suficiente, compra, equipamento,
  inspetor equipado na partida e saldo mantido ao reabrir o jogo.
- Saída: Esc no menu, na partida e nas telas finais fecha o jogo; na loja volta
  ao menu; fechar a janela salva o saldo sem erro.
- Áudio: música em loop desde o menu; clique ao selecionar cada opção do menu,
  sem som ao navegar com as setas nem dentro da loja; som de acerto, de erro e
  de prazo expirado; várias decisões quase juntas tocam uma de cada vez; o jogo
  funciona normalmente sem dispositivo de áudio.
- Aparência: nenhum texto cortado nas telas e prévias (`python -m src.previa`)
  coerentes com o jogo.

## Contratos consolidados

- criar_estado usa FASE_JOGANDO, NUM_FAIXAS // 2 e o gerador da Mariana.
- iniciar_fluxo_produtos libera o primeiro produto; produtos_ativos guarda
  posição e prazos de cada um, e no máximo um produto ocupa cada faixa.
- aplicar_resultado usa calcular_pontos e os contadores acordados.
- finalizar_produto é o único ponto de registro de acerto ou erro, tanto por
  decisão quanto por prazo. Ele remove o produto ativo e mostra a mensagem de
  resultado por DURACAO_MENSAGEM_RESULTADO (1,2 s), sem pausar a partida.
- A fase de jogo muda para "fim" no 3º erro. No modo Fases, a fase passa a
  "fase_concluida" quando a fila acaba e não há produtos ativos.
- processar_eventos, tentar_decidir, finalizar_produto e atualizar permanecem
  como a arquitetura do loop. atualizar aceita delta_s opcional (1/FPS por padrão).
- Enter na tela final reinicia o modo atual; Enter na fase concluída abre a próxima.
- O recorde é salvo ao fim da partida ou ao concluir a fase, se a pontuação
  superar o valor carregado. O caminho parte da raiz do projeto; a pasta é
  criada se necessário.
- pygame.quit é garantido por try/finally, e o áudio é encerrado antes dele.
- tocar_decisao é chamado em finalizar_produto, então acerto, erro e prazo
  expirado têm um único ponto de som; tocar_clique é chamado em
  ativar_opcao_menu. Os efeitos de decisão esperam o anterior terminar; clique
  e música não esperam. Sem mixer ou arquivo, as funções de áudio não fazem nada.

## Transporte, portas e zona

A decisão é baseada em colisão com a zona de inspeção. Para não aceitar decisão
enquanto o produto atravessa a porta, o plano da porta foi posicionado em
y=348, antes do primeiro contato possível de um produto de altura máxima com a
zona. A zona visual/lógica vai de y=390 a y=420, cobre toda a largura da tela e
preserva as três marcações de 80 px.

O produto surge em y=250 e para em y=378 (borda inferior em 420). Sua escala
cresce de 65% a 100%. transporte.avancar_transporte delega a mover_produto,
convertendo delta time em deslocamento a 102 px/s (multiplicado pela velocidade
do nível). transporte.rect_produto_ativo calcula o Rect de cada produto, que é
compartilhado entre desenho e colisão. Não há duas atualizações de movimento
por quadro.

A porta fica aberta durante a travessia e fecha enquanto a zona está ocupada.
A área dianteira e seus roletes permanecem imóveis; apenas o trecho anterior
à porta anima. A mensagem de resultado não interrompe o transporte.