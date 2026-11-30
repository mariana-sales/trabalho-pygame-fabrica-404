from pathlib import Path
import random
import pygame

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    FPS,
    TITULO_JOGO,
    CINZA,
    CAMINHO_RECORDE,
    CAMINHO_PERFIL,
    PONTOS_POR_ACERTO,
    FASE_LOJA,
    MODO_FASES,
    MODO_INFINITO,
    NUM_FAIXAS,
    LIMITE_ERROS,
    FASE_JOGANDO,
    FASE_FIM,
    FASE_MENU,
    FASE_CONCLUIDA,
    DURACAO_MENSAGEM_RESULTADO,
    INTERVALO_DIFICULDADE_INFINITO_MIN,
    INTERVALO_DIFICULDADE_INFINITO_MAX,
    ZONA_Y,
    ZONA_ALTURA,
)
from src.funcoes import (
    criar_estado_menu,
    iniciar_modo,
    configurar_fase,
    gerar_produto_infinito,
    liberar_proximo_produto,
    parametros_dificuldade,
    mover_faixa,
    verificar_colisao,
    pode_decidir,
    avaliar_decisao,
    aplicar_resultado,
    registrar_erro,
    mudar_pagina_historico,
)

from src.desenho import criar_fontes, desenhar_jogo
from src.audio import (iniciar_audio, encerrar_audio, atualizar_audio,
                       tocar_clique, tocar_decisao)
from src.dados import carregar_recorde, salvar_recorde
from src.loja import (INSPETORES, carregar_perfil, abrir_loja, comprar_ou_equipar,
                      creditar_acerto, persistir_carteira, mudar_pagina_loja,
                      INSPETORES_POR_PAGINA)
from src.transporte import avancar_transporte, rect_produto, rect_produto_ativo
from src.interface import (MENU_OPCOES, LOJA_CARTOES, LOJA_ANTERIOR, LOJA_PROXIMA,
                           HISTORICO_ANTERIOR, HISTORICO_PROXIMO)


def criar_zona():
    """Zona lógica larga o suficiente para as três marcações de inspeção."""
    return pygame.Rect(0, ZONA_Y, LARGURA_TELA, ZONA_ALTURA)


def rect_do_produto(estado):
    """Monta o retângulo do produto atual a partir da posição no estado."""
    return rect_produto(estado)


def tentar_decidir(estado, decisao, zona):
    """Decide sobre o produto na faixa do inspetor, se ele estiver na zona."""
    if estado["fase"] != FASE_JOGANDO:
        return
    for ativo in estado.get("produtos_ativos", []):
        produto = ativo["produto"]
        produto_na_zona = verificar_colisao(rect_produto_ativo(ativo), zona)
        if pode_decidir(estado["faixa_inspetor"], produto["faixa"], produto_na_zona):
            finalizar_produto(estado, ativo, avaliar_decisao(produto, decisao))
            return


def finalizar_produto(estado, ativo, resultado):
    """Registra o resultado individual sem interromper os demais produtos."""
    if estado["fase"] != FASE_JOGANDO or ativo not in estado["produtos_ativos"]:
        return
    produto = ativo["produto"]
    aplicar_resultado(estado, resultado)
    if resultado["jogador_acertou"]:
        creditar_acerto(estado, PONTOS_POR_ACERTO)
    else:
        # Este é o único ponto de registro: tanto a escolha quanto a expiração
        # passam pela guarda acima e removem o produto ativo ao finalizar.
        registrar_erro(estado, ativo, resultado)
    # Acerto, erro e prazo expirado passam por aqui, então o som sai num só lugar.
    tocar_decisao(resultado["jogador_acertou"])
    estado["resultado"] = resultado
    estado["produto_feedback"] = produto
    estado["feedback_mensagem"] = (
        "Tempo esgotado: produto não inspecionado" if resultado["decisao"] is None
        else "Inspeção correta" if resultado["jogador_acertou"]
        else "Inspeção incorreta"
    )
    estado["feedback_temporizador"] = DURACAO_MENSAGEM_RESULTADO
    estado["produtos_ativos"].remove(ativo)
    estado["produtos_concluidos"] = estado.get("produtos_concluidos", 0) + 1
    estado["indice"] = estado["produtos_concluidos"]
    estado["produtos_concluidos_delta"] = estado.get("produtos_concluidos_delta", 0) + 1
    if estado["erros"] >= LIMITE_ERROS:
        # Congelar a falha terminal aqui impede outro evento ou prazo no mesmo
        # quadro de substituir o produto que realmente atingiu o limite.
        estado["derrota_detalhe"] = estado["historico_erros"][-1]
        estado["historico_pagina"] = 0
        estado["desfecho"] = "derrota"
        estado["fase"] = FASE_FIM


def ativar_opcao_menu(estado, indice):
    tocar_clique()
    estado["menu_selecao"] = indice
    modo = MENU_OPCOES[indice][0]
    if modo == FASE_LOJA:
        abrir_loja(estado)
    else:
        iniciar_modo(estado, modo)


def processar_eventos(estado, zona):
    """Trata os eventos da janela e do teclado. Devolve False para fechar o jogo."""
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            return False
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if estado["fase"] == FASE_MENU:
                for indice, (_, _, _, rect) in enumerate(MENU_OPCOES):
                    if pygame.Rect(rect).collidepoint(evento.pos):
                        ativar_opcao_menu(estado, indice)
                        break
            elif estado["fase"] == FASE_LOJA:
                if pygame.Rect(LOJA_ANTERIOR).collidepoint(evento.pos):
                    mudar_pagina_loja(estado, -1)
                elif pygame.Rect(LOJA_PROXIMA).collidepoint(evento.pos):
                    mudar_pagina_loja(estado, 1)
                else:
                    inicio = estado.get("loja_selecao", 0) // INSPETORES_POR_PAGINA * INSPETORES_POR_PAGINA
                    for coluna, rect in enumerate(LOJA_CARTOES):
                        if inicio + coluna < len(INSPETORES) and pygame.Rect(rect).collidepoint(evento.pos):
                            estado["loja_selecao"] = inicio + coluna
                            break
            elif estado["fase"] == FASE_FIM:
                if pygame.Rect(HISTORICO_ANTERIOR).collidepoint(evento.pos):
                    mudar_pagina_historico(estado, -1)
                elif pygame.Rect(HISTORICO_PROXIMO).collidepoint(evento.pos):
                    mudar_pagina_historico(estado, 1)
        if evento.type == pygame.MOUSEWHEEL and estado["fase"] == FASE_FIM:
            mudar_pagina_historico(estado, -evento.y)
        if evento.type == pygame.KEYDOWN:
            if estado["fase"] == FASE_LOJA:
                if evento.key in (pygame.K_ESCAPE, pygame.K_m):
                    estado["fase"] = FASE_MENU
                elif evento.key in (pygame.K_LEFT, pygame.K_UP):
                    estado["loja_selecao"] = (estado["loja_selecao"] - 1) % len(INSPETORES)
                elif evento.key in (pygame.K_RIGHT, pygame.K_DOWN):
                    estado["loja_selecao"] = (estado["loja_selecao"] + 1) % len(INSPETORES)
                elif evento.key == pygame.K_RETURN:
                    comprar_ou_equipar(estado)
                elif evento.key == pygame.K_PAGEUP:
                    mudar_pagina_loja(estado, -1)
                elif evento.key == pygame.K_PAGEDOWN:
                    mudar_pagina_loja(estado, 1)
                continue
            if evento.key == pygame.K_ESCAPE:
                return False
            if estado["fase"] == FASE_MENU:
                if evento.key in (pygame.K_1, pygame.K_KP1):
                    ativar_opcao_menu(estado, 1)
                elif evento.key in (pygame.K_2, pygame.K_KP2):
                    ativar_opcao_menu(estado, 0)
                elif evento.key in (pygame.K_3, pygame.K_KP3, pygame.K_l):
                    ativar_opcao_menu(estado, 2)
                elif evento.key in (pygame.K_LEFT, pygame.K_UP):
                    estado["menu_selecao"] = (estado.get("menu_selecao", 1) - 1) % len(MENU_OPCOES)
                elif evento.key in (pygame.K_RIGHT, pygame.K_DOWN):
                    estado["menu_selecao"] = (estado.get("menu_selecao", 1) + 1) % len(MENU_OPCOES)
                elif evento.key == pygame.K_RETURN:
                    ativar_opcao_menu(estado, estado.get("menu_selecao", 1))
                continue
            if estado["fase"] == FASE_CONCLUIDA:
                if evento.key == pygame.K_RETURN:
                    configurar_fase(estado, estado["fase_numero"] + 1)
                elif evento.key == pygame.K_m:
                    estado["fase"] = FASE_MENU
                continue
            if estado["fase"] == FASE_FIM:
                if evento.key == pygame.K_RETURN:
                    iniciar_modo(estado, estado.get("modo", MODO_FASES))
                elif evento.key == pygame.K_m:
                    estado["fase"] = FASE_MENU
                elif evento.key in (pygame.K_LEFT, pygame.K_UP, pygame.K_PAGEUP):
                    mudar_pagina_historico(estado, -1)
                elif evento.key in (pygame.K_RIGHT, pygame.K_DOWN, pygame.K_PAGEDOWN):
                    mudar_pagina_historico(estado, 1)
                continue
            if estado["fase"] == FASE_JOGANDO:
                if evento.key == pygame.K_LEFT:
                    estado["faixa_inspetor"] = mover_faixa(estado["faixa_inspetor"], -1, NUM_FAIXAS)
                if evento.key == pygame.K_RIGHT:
                    estado["faixa_inspetor"] = mover_faixa(estado["faixa_inspetor"], 1, NUM_FAIXAS)
            if evento.key == pygame.K_a:
                tentar_decidir(estado, "aprovar", zona)
            if evento.key == pygame.K_r:
                tentar_decidir(estado, "rejeitar", zona)
            if estado["fase"] == FASE_FIM:
                # Exibir e salvar o fim antes de aceitar reinício/menu em outro evento.
                return True
    return True


def registrar_recorde(estado, recorde_caminho):
    if estado["pontos"] > estado["recorde"]:
        Path(recorde_caminho).parent.mkdir(parents=True, exist_ok=True)
        salvar_recorde(recorde_caminho, estado["pontos"])
        estado["recorde"] = estado["pontos"]


def atualizar(estado, recorde_caminho, zona, delta_s=1 / FPS):
    """Atualiza cada esteira e o prazo individual de cada produto ativo."""
    delta_s = max(0, delta_s)
    estado["feedback_temporizador"] = max(
        0, estado.get("feedback_temporizador", 0) - delta_s)
    if estado["feedback_temporizador"] <= 0:
        estado["feedback_mensagem"] = None

    if estado["fase"] == FASE_FIM:
        # Uma decisão no processamento de eventos pode já ter encerrado o jogo.
        registrar_recorde(estado, recorde_caminho)
        return
    if estado["fase"] != FASE_JOGANDO:
        return

    velocidade = estado.get("multiplicador_velocidade", 1.0)
    for ativo in list(estado.get("produtos_ativos", [])):
        ativo["pos_y"] = avancar_transporte(ativo["pos_y"], delta_s, velocidade)
        if not verificar_colisao(rect_produto_ativo(ativo), zona):
            continue

        na_faixa = estado["faixa_inspetor"] == ativo["produto"]["faixa"]
        if not ativo["chegou"] and na_faixa:
            ativo["chegou"] = True
        if ativo["chegou"]:
            ativo["tempo_decisao"] -= delta_s
            esgotou = ativo["tempo_decisao"] <= 1e-8
        else:
            ativo["tempo_chegada"] -= delta_s
            esgotou = ativo["tempo_chegada"] <= 1e-8

        if esgotou:
            finalizar_produto(estado, ativo,
                              avaliar_decisao(ativo["produto"], None))
        if estado["fase"] == FASE_FIM:
            break

    if estado["fase"] == FASE_FIM:
        registrar_recorde(estado, recorde_caminho)
        return

    if estado.get("modo") == MODO_INFINITO:
        concluidos = estado.pop("produtos_concluidos_delta", 0)
        estado["proximo_aumento"] -= concluidos
        if estado["proximo_aumento"] <= 0:
            estado["nivel_dificuldade"] += 1
            tempo, velocidade = parametros_dificuldade(estado["nivel_dificuldade"])
            estado["tempo_decisao_base"] = tempo
            estado["multiplicador_velocidade"] = velocidade
            estado["proximo_aumento"] += random.randint(INTERVALO_DIFICULDADE_INFINITO_MIN,
                                                        INTERVALO_DIFICULDADE_INFINITO_MAX)
        if (estado["proximo_produto"] >= len(estado["produtos"])
                and not estado.get("produto_infinito_enfileirado")):
            estado["produtos"].append(gerar_produto_infinito())
            estado["produto_infinito_enfileirado"] = True

    estado["tempo_ate_proximo_produto"] = max(
        0, estado.get("tempo_ate_proximo_produto", 0) - delta_s)
    if estado["tempo_ate_proximo_produto"] <= 0:
        if not liberar_proximo_produto(estado):
            estado["tempo_ate_proximo_produto"] = 0.2

    terminou_fila = estado.get("proximo_produto", 0) >= len(estado["produtos"])
    if (estado.get("modo") == MODO_FASES and terminou_fila
            and not estado.get("produtos_ativos")):
        estado["fase"] = FASE_CONCLUIDA
        registrar_recorde(estado, recorde_caminho)


def executar_jogo():
    """Executa o loop principal do jogo."""
    pygame.init()
    try:
        tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        pygame.display.set_caption(TITULO_JOGO)
        iniciar_audio()
        relogio = pygame.time.Clock()
        fontes = criar_fontes()
        zona = criar_zona()
        caminho = Path(__file__).resolve().parents[1] / CAMINHO_RECORDE
        estado = criar_estado_menu(carregar_recorde(caminho))
        estado["caminho_perfil"] = Path(__file__).resolve().parents[1] / CAMINHO_PERFIL
        estado["perfil"] = carregar_perfil(estado["caminho_perfil"])
        while True:
            delta_s = relogio.tick(FPS) / 1000
            if not processar_eventos(estado, zona):
                persistir_carteira(estado)
                break
            atualizar(estado, caminho, zona, delta_s)
            atualizar_audio()
            if estado["fase"] == FASE_MENU:
                estado["controles"] = "Setas: escolher | Enter: abrir | 1: Fases | 2: Infinito | 3: Loja"
            elif estado["fase"] == FASE_LOJA:
                estado["controles"] = "Setas: escolher | Enter: comprar/equipar | Esc ou M: voltar"
            elif estado["fase"] == FASE_CONCLUIDA:
                estado["controles"] = "Enter: próxima fase | M: menu | Esc: sair"
            elif estado["fase"] == FASE_FIM:
                estado["controles"] = "Setas/PgUp/PgDn: erros | Enter: reiniciar | M: menu | Esc: sair"
            else:
                estado["controles"] = "← → faixa | A: aprovar | R: rejeitar | Esc: sair"
            tela.fill(CINZA)
            desenhar_jogo(tela, fontes, estado, zona, rect_do_produto(estado))
            pygame.display.flip()
    finally:
        encerrar_audio()
        pygame.quit()


if __name__ == "__main__":
    executar_jogo()