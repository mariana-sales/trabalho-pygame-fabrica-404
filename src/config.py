# Configurações centrais do jogo (tela, cores e caminhos de arquivos).
LARGURA_TELA = 800
ALTURA_TELA = 600
FPS = 60

TITULO_JOGO = "Fábrica 404 — Controle de Qualidade"

BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
CINZA = (212,212,212)

CAMINHO_RECORDE = "data/recorde.txt"
CAMINHO_PERFIL = "data/inspetores.json"

# --- Áudio ---
CAMINHO_MUSICA_FUNDO = "assets/sons/musica/musica_fundo.ogg"
CAMINHO_SOM_CLIQUE = "assets/sons/efeitos/clique_menu.mp3"
CAMINHO_SOM_CORRETO = "assets/sons/efeitos/decisao_correta.mp3"
CAMINHO_SOM_INCORRETO = "assets/sons/efeitos/decisao_incorreta.mp3"
VOLUME_MUSICA = 0.4    # de 0.0 a 1.0
VOLUME_EFEITOS = 0.7   # de 0.0 a 1.0


# --- Regras ---  (Mariana)
NUM_FAIXAS = 3
TOTAL_PRODUTOS = 10
QTD_DEFEITUOSOS = 5
QTD_ERROS_IA = 4
LIMITE_ERROS = 3
PONTOS_POR_ACERTO = 10
TEMPO_CHEGADA = 3.5  # segundos para alcançar a faixa após o produto entrar na zona
TEMPO_DECISAO = 6.0  # segundos para decidir a partir da chegada do inspetor

FASE_JOGANDO = "jogando"
FASE_FEEDBACK = "feedback"
FASE_FIM = "fim"
FASE_MENU = "menu"
FASE_LOJA = "loja"
FASE_CONCLUIDA = "fase_concluida"

MODO_FASES = "fases"
MODO_INFINITO = "infinito"

# Progressão: 10, 15, 15, 20, 20... e dificuldade maior nas fases 3, 5, 7...
TEMPO_DECISAO_MINIMO = 2.4
REDUCAO_TEMPO_POR_DIFICULDADE = 0.30
ACRESCIMO_VELOCIDADE_POR_DIFICULDADE = 0.10
INTERVALO_DIFICULDADE_INFINITO_MIN = 8
INTERVALO_DIFICULDADE_INFINITO_MAX = 12
INTERVALO_CHEGADA_PRODUTOS = 3.0
INTERVALO_CHEGADA_MINIMO = 1.5
REDUCAO_INTERVALO_POR_DIFICULDADE = 0.12

# Fonte única para geração e desenho: cada tipo possui uma arte distinta.
SPRITES_PRODUTOS = {
    "Caixa": "produto_caixa.png",
    "Pacote": "produto_pacote.png",
    "Garrafa": "produto_garrafa.png",
    "Lata": "produto_lata.png",
    "Frasco": "produto_frasco.png",
    "Peça mecânica": "produto_peca_mecanica.png",
    "Bobina": "produto_bobina.png",
    "Bateria": "produto_bateria.png",
}
NOMES_PRODUTOS = list(SPRITES_PRODUTOS)

DEFEITOS = {
    "embalagem_danificada": "Embalagem amassada",
    "etiqueta_incompleta": "Etiqueta incompleta",
    "codigo_ilegivel": "Código ilegível",
}

# --- Layout e cores ---  (Kauan)
# Coordenadas lógicas do cenário aprovado em 800 × 600.
FAIXAS_X = (242, 400, 558)      # eixos retos alinhados ao fundo que preenche 800 × 600
PORTAS_X = FAIXAS_X
Y_FIM_ESTEIRA = 452
ZONA_Y = 390
ZONA_ALTURA = 30
Y_INICIO_ESTEIRA = 250         # produto surge dentro do vão escuro
LARGURA_PRODUTO = 46
ALTURA_PRODUTO = 42
Y_INSPETOR = 568
ALTURA_INSPETOR = 132
VELOCIDADE_ESTEIRA = 1.7        # pixels por quadro
DURACAO_FEEDBACK = 120          # quadros (2 s a 60 FPS)
DURACAO_MENSAGEM_RESULTADO = 1.2  # feedback visual sem pausar os outros produtos

# Novas cores (Kauan define; estes são valores de partida)
COR_ESTEIRA = (71, 85, 105)
COR_ZONA = (245, 166, 35)
COR_INSPETOR = (234, 88, 12)
COR_PRODUTO = (217, 174, 114)
COR_ACERTO = (22, 163, 74)
COR_ERRO = (220, 38, 38)

# Transporte: coordenadas lógicas e velocidade equivalente a 1,7 px/frame a 60 FPS.
# Até um produto no tamanho máximo já passou inteiro antes de tocar a zona.
Y_PASSAGEM_PORTA = ZONA_Y - ALTURA_PRODUTO
Y_BASE_PORTAS = Y_PASSAGEM_PORTA + 34  # margem transparente do canvas de 150 px
Y_PARADA_PRODUTO = ZONA_Y + ZONA_ALTURA - ALTURA_PRODUTO
VELOCIDADE_TRANSPORTE = VELOCIDADE_ESTEIRA * FPS