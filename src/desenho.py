"""Camada visual: apresenta o estado recebido, sem alterar regras ou transições."""
from functools import lru_cache
from math import ceil
from pathlib import Path

import pygame
from src.funcoes import texto_feedback, texto_erro

from src.config import (FAIXAS_X, Y_INSPETOR, DEFEITOS, LIMITE_ERROS,
                        FASE_FIM, FASE_FEEDBACK, FASE_JOGANDO, FASE_MENU,
                        FASE_CONCLUIDA, MODO_INFINITO, PORTAS_X,
                        Y_BASE_PORTAS, Y_FIM_ESTEIRA, Y_INICIO_ESTEIRA,
                        ALTURA_INSPETOR, Y_PASSAGEM_PORTA)
from src.funcoes import total_da_fase
from src.config import FASE_LOJA, SPRITES_PRODUTOS, TEMPO_CHEGADA, TEMPO_DECISAO
from src.loja import INSPETORES, INSPETORES_POR_PAGINA
from src.transporte import rect_produto_ativo
from src.interface import (MENU_OPCOES, LOJA_CARTOES, LOJA_ANTERIOR, LOJA_PROXIMA,
                           HISTORICO_ANTERIOR, HISTORICO_PROXIMO)

ARTES = Path(__file__).resolve().parents[1] / "assets" / "imagens"
FUNDO = (13, 25, 36)
PAINEL = (15, 29, 41)
TEXTO = (231, 242, 248)
SUAVE = (163, 185, 200)
CIANO = (62, 216, 226)
AMARELO = (255, 199, 75)
VERDE = (102, 226, 153)
VERMELHO = (255, 132, 129)


def criar_fontes():
    return {"titulo": pygame.font.SysFont("segoeui", 24, bold=True),
            "normal": pygame.font.SysFont("segoeui", 17),
            "pequena": pygame.font.SysFont("segoeui", 14),
            "rotulo": pygame.font.SysFont("segoeui", 12),
            "numero": pygame.font.SysFont("segoeui", 22, bold=True),
            "menu_titulo": pygame.font.SysFont("consolas,dejavusansmono,monospace", 46, bold=True),
            "menu_opcao": pygame.font.SysFont("consolas,dejavusansmono,monospace", 28, bold=True),
            "menu_detalhe": pygame.font.SysFont("consolas,dejavusansmono,monospace", 14)}


@lru_cache(maxsize=48)
def _arte(nome, tamanho=None):
    pasta = "fabrica404_v2" if nome.startswith(("produto_", "esteira_")) and not nome.startswith("esteira_a_") else "fabrica404"
    caminho = ARTES / pasta / nome
    if not caminho.is_file():
        return None
    try:
        original = pygame.image.load(str(caminho))
    except (OSError, pygame.error):
        return None
    if pygame.display.get_surface() is not None:
        original = original.convert_alpha()
    if tamanho is None:
        return original
    escala = min(1, tamanho[0] / original.get_width(), tamanho[1] / original.get_height())
    return pygame.transform.scale(original, (max(1, round(original.get_width()*escala)),
                                              max(1, round(original.get_height()*escala))))


def _cobrir(imagem, tamanho, ancorar_base=False):
    """Escala uniforme e recorte central; nunca deixa margens vazias."""
    escala = max(tamanho[0]/imagem.get_width(), tamanho[1]/imagem.get_height())
    ampliada = pygame.transform.scale(imagem, (ceil(imagem.get_width()*escala),
                                               ceil(imagem.get_height()*escala)))
    recorte = pygame.Rect(0, 0, *tamanho)
    recorte.center = ampliada.get_rect().center
    if ancorar_base:
        recorte.bottom = ampliada.get_height()
    return ampliada.subsurface(recorte).copy()


@lru_cache(maxsize=4)
def _fundo_pronto(raiz):
    original = _arte("fundo_fabrica.png")
    if original is None:
        return None
    fundo = _cobrir(original, (800, 600))
    # Escurecer apenas a camada distante mantém personagens e máquinas nítidos.
    sombra = pygame.Surface((800, 600), pygame.SRCALPHA)
    sombra.fill((5, 15, 25, 48))
    pygame.draw.rect(sombra, (5, 15, 25, 78), (0, 0, 800, 280))
    fundo.blit(sombra, (0, 0))
    # Revestimento industrial independente: reduz os vãos sem deformar o fundo.
    for x in FAIXAS_X:
        pygame.draw.rect(fundo, (31, 43, 54), (x-68, 155, 136, 139))
        pygame.draw.rect(fundo, (61, 76, 88), (x-67, 156, 134, 137), 2)
        pygame.draw.line(fundo, (13, 26, 36), (x-64, 183), (x+64, 183), 2)
        for dx in (-54, 42):
            for y in range(193, 206, 4):
                pygame.draw.line(fundo, (15, 27, 36), (x+dx, y), (x+dx+12, y), 2)
        for lado in (-1, 1):
            for y in (166, 282):
                pygame.draw.rect(fundo, (98, 113, 123), (x+lado*58-2, y, 4, 4))
        pygame.draw.rect(fundo, (65, 81, 91), (x-38, 215, 76, 79))
        pygame.draw.rect(fundo, (6, 12, 19), (x-30, 224, 60, 70))
        pygame.draw.rect(fundo, (24, 40, 48), (x-17, 201, 34, 7))
        pygame.draw.line(fundo, CIANO, (x-12, 203), (x+12, 203), 2)
    return fundo


def _texto(tela, fonte, texto, pos, cor=TEXTO):
    tela.blit(fonte.render(str(texto), True, cor), pos)


def _linhas(tela, fonte, texto, x, y, largura, cor=TEXTO):
    linha = ""
    for palavra in str(texto).split():
        candidata = (linha + " " + palavra).strip()
        if fonte.size(candidata)[0] > largura and linha:
            _texto(tela, fonte, linha, (x, y), cor)
            y += fonte.get_linesize()
            linha = palavra
        else:
            linha = candidata
    if linha:
        _texto(tela, fonte, linha, (x, y), cor)
        y += fonte.get_linesize()
    return y


def _cartao(tela, rect, alfa=220):
    rect = pygame.Rect(rect)
    camada = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(camada, (*PAINEL, alfa), camada.get_rect(), border_radius=1)
    pygame.draw.rect(camada, (73, 106, 121, 150), camada.get_rect(), 1, border_radius=1)
    tela.blit(camada, rect)


@lru_cache(maxsize=12)
def _zona_em_perspectiva(tamanho, faixa):
    base = _arte("zona_inspecao_b_central.png", tamanho)
    if base is None:
        return None
    largura, altura = base.get_size()
    projetada = pygame.Surface((largura, altura), pygame.SRCALPHA)
    for y in range(altura):
        margem = round(10 * (1-y/max(1, altura-1)))
        linha = pygame.transform.scale(base.subsurface((0, y, largura, 1)), (largura-margem, 1))
        projetada.blit(linha, (margem//2, y))
    return projetada


def desenhar_fundo(tela):
    fundo = _fundo_pronto(str(ARTES))
    if fundo is not None:
        tela.blit(fundo, (0, 0))
    else:
        # Provisório: usado apenas quando o PNG não estiver instalado.
        tela.fill(FUNDO)
        pygame.draw.rect(tela, (23, 38, 50), (0, 0, 800, 280))
        for x in FAIXAS_X:
            pygame.draw.rect(tela, FUNDO, (x-40, 190, 80, 90))


def desenhar_esteiras(tela, faixa_ativa=None, tempo_ms=0, em_movimento=True):
    arte = _arte("esteira_central.png", (150, Y_FIM_ESTEIRA-Y_INICIO_ESTEIRA))
    fase = (tempo_ms / 110) % 16 if em_movimento else 0
    for faixa, x in enumerate(FAIXAS_X):
        # Pequeno trecho de ligação entra na saída da parede, atrás do sprite.
        topo_ligacao = Y_INICIO_ESTEIRA
        pygame.draw.polygon(tela, (39, 47, 58), [(x-24, topo_ligacao), (x+24, topo_ligacao),
                                               (x+30, 300), (x-30, 300)])
        for sinal in (-1, 1):
            pygame.draw.line(tela, (72, 86, 101), (x+sinal*24, topo_ligacao),
                             (x+sinal*30, 300), 2)
        if arte is not None:
            tela.blit(arte, arte.get_rect(midbottom=(x, Y_FIM_ESTEIRA)))
        else:
            pygame.draw.rect(tela, (43, 48, 60), (x-65, Y_INICIO_ESTEIRA, 130, Y_FIM_ESTEIRA-Y_INICIO_ESTEIRA))
        # Segmentos discretos avançam só no tampo; os sprites não são deformados.
        topo, fim = Y_INICIO_ESTEIRA+12, Y_PASSAGEM_PORTA
        for y in range(topo, fim, 16):
            pos_y = int(y+fase)
            if pos_y >= fim:
                continue
            largura = round(24 + 32*(pos_y-topo)/(Y_FIM_ESTEIRA-44-topo))
            pygame.draw.line(tela, (65, 75, 88), (x-largura, pos_y), (x+largura, pos_y))
        # A plataforma dianteira e os roletes de inspeção permanecem imóveis.
        if faixa == faixa_ativa:
            camada = pygame.Surface((800, 600), pygame.SRCALPHA)
            for sinal in (-1, 1):
                pygame.draw.line(camada, (*CIANO, 145),
                                 (x+sinal*28, topo), (x+sinal*61, Y_FIM_ESTEIRA-44), 2)
            tela.blit(camada, (0, 0))


def desenhar_portas(tela, portas=None):
    portas = portas if portas is not None else ("aberta",)*3
    for faixa, x in enumerate(PORTAS_X):
        porta = _arte(f"porta_b_{portas[faixa]}_central.png", (150, 150))
        if porta is not None:
            tela.blit(porta, porta.get_rect(midbottom=(x, Y_BASE_PORTAS)))
        else:
            pygame.draw.rect(tela, CIANO, (x-43, Y_BASE_PORTAS-80, 86, 55), 2)
        # Ciano = livre; âmbar = ocupada, usando o mesmo estado do sprite.
        cor = CIANO if portas[faixa] == "aberta" else AMARELO
        pygame.draw.rect(tela, (9, 19, 27), (x-11, Y_BASE_PORTAS-116, 22, 9), border_radius=2)
        pygame.draw.rect(tela, cor, (x-8, Y_BASE_PORTAS-113, 16, 3))


def zona_da_faixa(zona, faixa):
    return pygame.Rect(FAIXAS_X[faixa]-40, zona.y, 80, zona.height).clip(zona)


def estados_portas_inspecao(produto, rect_produto, zona):
    portas = ["aberta"] * len(FAIXAS_X)
    if isinstance(produto, list):
        for item in produto:
            item_produto, item_rect = item
            faixa = item_produto["faixa"]
            if item_rect.colliderect(zona_da_faixa(zona, faixa)):
                portas[faixa] = "fechada"
        return tuple(portas)
    if produto is not None and rect_produto is not None:
        faixa = produto["faixa"]
        if (rect_produto.top >= Y_PASSAGEM_PORTA
                and rect_produto.colliderect(zona_da_faixa(zona, faixa))):
            portas[faixa] = "fechada"
    return tuple(portas)


def desenhar_zonas(tela, zona):
    for faixa in range(len(FAIXAS_X)):
        trecho = zona_da_faixa(zona, faixa)
        if trecho.width and trecho.height:
            marca = _zona_em_perspectiva(trecho.size, faixa)
            if marca is not None:
                tela.blit(marca, marca.get_rect(center=trecho.center))
            else:
                pygame.draw.rect(tela, CIANO, trecho, 2)


def desenhar_cenario(tela, zona, portas=None, faixa_ativa=None, tempo_ms=0, em_movimento=True):
    desenhar_fundo(tela)
    desenhar_esteiras(tela, faixa_ativa, tempo_ms, em_movimento)
    desenhar_portas(tela, portas)
    desenhar_zonas(tela, zona)


@lru_cache(maxsize=2 * len(INSPETORES))
def _arte_inspetor(nome, tamanho):
    """PNG com alfa, escala proporcional e pixels sem suavização."""
    caminho = ARTES / "inspetores" / nome
    try:
        original = pygame.image.load(str(caminho))
    except (OSError, pygame.error):
        return None
    if pygame.display.get_surface() is not None:
        original = original.convert_alpha()
    limites = original.get_bounding_rect(min_alpha=1)
    if not limites.width or not limites.height:
        return None
    original = original.subsurface(limites)
    escala = min(tamanho[0] / limites.width, tamanho[1] / limites.height)
    return pygame.transform.scale(original, (max(1, round(limites.width * escala)),
                                             max(1, round(limites.height * escala))))


@lru_cache(maxsize=len(INSPETORES))
def _inspetor_pronto(aparencia="padrao"):
    item = next((item for item in INSPETORES if item["id"] == aparencia), INSPETORES[0])
    if item.get("costas"):
        # Uma arte ausente não deve trocar GOAT silenciosamente pela inspetora.
        return _arte_inspetor(item["costas"], (76, ALTURA_INSPETOR))
    original = _arte("inspetor_a.png", (76, ALTURA_INSPETOR))
    if original is None:
        return None
    cor = item["cor"]
    if cor is None:
        return original
    arte = original.copy()
    # Apenas os tons azul-marinho do tecido. Cabelo, pele, capacete,
    # faixas refletivas e contornos mantêm os pixels e as cores originais.
    for y in range(arte.get_height()):
        for x in range(arte.get_width()):
            r, g, b, alfa = arte.get_at((x, y))
            if alfa and b > r * 1.15 and b > g * 1.08 and 18 < b < 145:
                luz = b / 70
                arte.set_at((x, y), (*[min(220, round(c * luz)) for c in cor], alfa))
    return arte


def desenhar_inspetor(tela, faixa_inspetor, aparencia="padrao"):
    x = FAIXAS_X[faixa_inspetor]
    arte = _inspetor_pronto(aparencia)
    if arte is not None:
        tela.blit(arte, arte.get_rect(midbottom=(x, Y_INSPETOR)))
    else:
        pygame.draw.rect(tela, CIANO, (x-12, Y_INSPETOR-38, 24, 36), border_radius=4)
        pygame.draw.circle(tela, AMARELO, (x, Y_INSPETOR-48), 12)


def desenhar_produto(tela, rect_produto, produto=None):
    nome = produto["nome"] if produto is not None else "Caixa"
    arquivo = SPRITES_PRODUTOS.get(nome)
    arte = _arte(arquivo, rect_produto.size) if arquivo else None
    if arte is not None:
        tela.blit(arte, arte.get_rect(midbottom=rect_produto.midbottom))
    else:
        # Ícone de recurso indisponível, neutro; nunca indica um defeito sorteado.
        pygame.draw.rect(tela, (72, 96, 115), rect_produto)
        pygame.draw.rect(tela, (172, 203, 216), rect_produto, 2)
        x, y = rect_produto.center
        pygame.draw.rect(tela, TEXTO, (x-1, y-6, 3, 3))
        pygame.draw.rect(tela, TEXTO, (x-1, y-1, 3, 7))


def desenhar_painel(tela, fontes, produto):
    _cartao(tela, (12, 62, 776, 91), 211)
    for x in (188, 540):
        pygame.draw.line(tela, (49, 77, 94), (x, 82), (x, 144))
    _texto(tela, fontes["rotulo"], "EM INSPEÇÃO", (24, 80), SUAVE)
    _linhas(tela, fontes["normal"], produto["nome"], 24, 104, 150)
    _texto(tela, fontes["rotulo"], "CARACTERÍSTICAS DO PRODUTO", (202, 80), SUAVE)
    y = 98
    for defeito in produto["defeitos"]:
        y = _linhas(tela, fontes["pequena"], DEFEITOS.get(defeito, defeito), 202, y, 320, AMARELO)
    if not produto["defeitos"]:
        _texto(tela, fontes["normal"], "Sem defeitos", (202, y), VERDE)
    _texto(tela, fontes["rotulo"], "RECOMENDAÇÃO DA IA", (554, 80), SUAVE)
    _texto(tela, fontes["normal"], produto["recomendacao_ia"].upper(), (554, 99), CIANO)
    restante = produto.get("_tempo_restante")
    aviso = f"Prazo: {restante:.1f}s" if restante is not None else "Compare com as características."
    _texto(tela, fontes["pequena"], aviso, (554, 131), AMARELO if restante is not None else SUAVE)


def desenhar_painel_vazio(tela, fontes):
    _cartao(tela, (12, 62, 776, 91), 211)
    for x in (188, 540):
        pygame.draw.line(tela, (49, 77, 94), (x, 82), (x, 144))
    _texto(tela, fontes["rotulo"], "FAIXA DO INSPETOR", (24, 80), SUAVE)
    _texto(tela, fontes["pequena"], "Sem produto na zona", (24, 106), TEXTO)
    _texto(tela, fontes["rotulo"], "ATENÇÃO ÀS OUTRAS ESTEIRAS", (202, 80), SUAVE)
    _texto(tela, fontes["pequena"], "Produtos ativos têm prazos independentes.", (202, 105), AMARELO)
    _texto(tela, fontes["rotulo"], "CONTROLES", (554, 80), SUAVE)
    _texto(tela, fontes["pequena"], "← → trocar de faixa", (554, 105), CIANO)


def desenhar_hud(tela, fontes, estado):
    _cartao(tela, (12, 6, 776, 48), 237)
    pygame.draw.line(tela, CIANO, (16, 51), (784, 51))
    total = estado.get("total_fase") or len(estado["produtos"])
    concluidos = estado.get("produtos_concluidos", 0)
    produto_atual = (f'{concluidos} / ∞' if estado.get("modo") == MODO_INFINITO
                     else f'{min(concluidos, total)} / {total}')
    dados = [("PONTOS", estado["pontos"]), ("ERROS", f'{estado["erros"]} / {LIMITE_ERROS}'),
             ("AVANÇO", produto_atual), ("RECORDE", estado["recorde"])]
    for i, (rotulo, valor) in enumerate(dados):
        x = 30+i*194
        pygame.draw.line(tela, (49, 77, 94), (x-14, 12), (x-14, 49))
        _texto(tela, fontes["rotulo"], rotulo, (x, 9), SUAVE)
        _texto(tela, fontes["numero"], valor, (x+83, 17))


def linhas_feedback(produto, resultado):
    """Apresenta as mensagens das regras com o destaque visual da supervisão."""
    linhas = texto_feedback(produto, resultado)
    if resultado["decisao"] is not None:
        if resultado["ia_corrigida"]:
            linhas[0] += " · Você corrigiu a IA"
        elif resultado["decisao"] != produto["recomendacao_ia"]:
            linhas[0] += " · Divergência da IA"
    return linhas


def desenhar_feedback(tela, fontes, linhas):
    # Mensagem imediata abaixo da ficha, sem cobrir portas, objeto ou inspetor.
    _cartao(tela, (12, 172, 776, 68), 237)
    cor = VERDE if linhas and "acertou" in linhas[0].lower() else AMARELO
    for i, linha in enumerate(linhas[:3]):
        _texto(tela, fontes["normal"] if i == 0 else fontes["pequena"], linha,
               (24, 177+i*20), cor if i == 0 else TEXTO)


def desenhar_tela_fim(tela, fontes, estado):
    _cartao(tela, (90, 78, 620, 484), 245)
    venceu = estado["desfecho"] == "vitoria"
    _texto(tela, fontes["titulo"], "VITÓRIA · TURNO CONCLUÍDO" if venceu else "DERROTA · LIMITE DE ERROS",
           (112, 94), VERDE if venceu else VERMELHO)
    for x, nome, valor in [(204, "PONTUAÇÃO", estado["pontos"]),
                           (400, "ERROS", estado["erros"]), (596, "RECORDE", estado["recorde"])]:
        _texto_central(tela, fontes["rotulo"], nome, (x, 151), SUAVE)
        _texto_central(tela, fontes["numero"], valor, (x, 178), CIANO, 160)
    _texto(tela, fontes["pequena"], f"Recomendações erradas da IA: {estado['ia_errou']}", (112, 213))
    _texto(tela, fontes["pequena"], f"Correções feitas pelo jogador: {estado['ia_corrigida']}", (112, 235))
    pygame.draw.line(tela, SUAVE, (112, 264), (686, 264))
    historico = estado.get("historico_erros", [])
    pagina = max(0, min(len(historico) - 1, estado.get("historico_pagina", 0)))
    _texto(tela, fontes["normal"], "HISTÓRICO DE TODOS OS ERROS", (112, 278), AMARELO)
    if historico:
        y = 310
        for linha in texto_erro(historico[pagina]):
            y = _linhas(tela, fontes["pequena"], linha, 112, y, 574) + 4
    else:
        _texto(tela, fontes["normal"], "Nenhum erro registrado nesta partida.", (112, 324), VERDE)
    _botao_pagina(tela, fontes, HISTORICO_ANTERIOR, "ANTERIOR", -1, pagina > 0)
    _botao_pagina(tela, fontes, HISTORICO_PROXIMO, "PRÓXIMO", 1, pagina < len(historico) - 1)
    contador = f"Erro {pagina+1} de {len(historico)}" if historico else "Sem erros"
    _texto_central(tela, fontes["pequena"], contador, (400, 497), TEXTO)
    _texto(tela, fontes["rotulo"], "Setas/PgUp/PgDn ou roda do mouse: erros | Enter: reiniciar | M: menu | Esc: sair",
           (112, 536), SUAVE)


def _texto_central(tela, fonte, texto, centro, cor=TEXTO, largura=None):
    imagem = fonte.render(str(texto), True, cor)
    if largura and imagem.get_width() > largura:
        escala = largura / imagem.get_width()
        imagem = pygame.transform.scale(imagem, (largura, max(1, round(imagem.get_height() * escala))))
    tela.blit(imagem, imagem.get_rect(center=centro))


@lru_cache(maxsize=64)
def _imagem_holograma(fonte, texto, largura, destaque=False, espacamento=2):
    """Letras de terminal com halo e varredura discretos, calculadas uma vez."""
    glifos = [fonte.render(letra, True, (220, 255, 255) if destaque else (105, 225, 245))
              for letra in texto]
    w = sum(glifo.get_width() for glifo in glifos) + espacamento * max(0, len(glifos)-1)
    letras = pygame.Surface((max(1, w), fonte.get_height()), pygame.SRCALPHA)
    x = 0
    for glifo in glifos:
        letras.blit(glifo, (x, 0))
        x += glifo.get_width() + espacamento
    if letras.get_width() > largura:
        escala = largura / letras.get_width()
        letras = pygame.transform.smoothscale(letras, (largura, max(1, round(letras.get_height()*escala))))
    # A máscara conserva as linhas somente dentro das letras.
    mascara = pygame.Surface(letras.get_size(), pygame.SRCALPHA)
    mascara.fill((255, 255, 255, 255))
    for y in range(3, letras.get_height(), 4):
        pygame.draw.line(mascara, (145, 215, 235, 220), (0, y), (letras.get_width(), y))
    letras.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    imagem = pygame.Surface((letras.get_width()+12, letras.get_height()+12), pygame.SRCALPHA)
    halo = letras.copy()
    halo.fill((30, 175, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
    for distancia, alfa in ((4, 18), (2, 34), (1, 48)):
        halo.set_alpha(alfa if destaque else alfa//2)
        for dx, dy in ((-distancia, 0), (distancia, 0), (0, -distancia), (0, distancia)):
            imagem.blit(halo, (6+dx, 6+dy))
    imagem.blit(letras, (6, 6))
    return imagem


def _texto_holograma(tela, fonte, texto, centro, largura, destaque=False, espacamento=2):
    imagem = _imagem_holograma(fonte, texto, largura, destaque, espacamento)
    tela.blit(imagem, imagem.get_rect(center=centro))


def _painel_industrial(tela, rect, selecionado=False):
    """Moldura chanfrada, parafusos e faixas de segurança do modelo D."""
    rect = pygame.Rect(rect)
    x, y, w, h = rect
    cantos = [(x+12,y), (x+w-12,y), (x+w,y+12), (x+w,y+h-12),
              (x+w-12,y+h), (x+12,y+h), (x,y+h-12), (x,y+12)]
    pygame.draw.polygon(tela, (10, 19, 27), cantos)
    pygame.draw.polygon(tela, CIANO if selecionado else (98, 120, 130), cantos, 3)
    pygame.draw.rect(tela, (17, 46, 58), rect.inflate(-18, -22), border_radius=8)
    pygame.draw.rect(tela, (31, 103, 117), rect.inflate(-22, -26), 2, border_radius=7)
    for px in (x+12, x+w-15):
        for py in (y+12, y+h-15):
            pygame.draw.rect(tela, (155, 171, 177), (px, py, 3, 3))
    for dx in range(0, 48, 12):
        pygame.draw.polygon(tela, AMARELO, [(x+w//2-24+dx,y+h-9),
            (x+w//2-18+dx,y+h-9), (x+w//2-12+dx,y+h-15), (x+w//2-18+dx,y+h-15)])
    pygame.draw.rect(tela, AMARELO if selecionado else CIANO, (x+w//2-25,y+5,50,4))


def desenhar_menu(tela, fontes, estado):
    """Modelo D: telão, três terminais e indicadores entre os terminais."""
    desenhar_fundo(tela)
    # O fundo e o inspetor continuam visíveis no espaço entre os painéis.
    _painel_industrial(tela, (120, 60, 560, 106), True)
    _texto_holograma(tela, fontes["menu_titulo"], "FÁBRICA 404", (400, 99), 490, True, 3)
    _texto_holograma(tela, fontes["menu_detalhe"], "CONTROLE DE QUALIDADE", (400, 137), 470)
    for indice, (modo, titulo, tecla, rect) in enumerate(MENU_OPCOES):
        x, y, w, h = rect
        selecionado = indice == estado.get("menu_selecao", 1)
        pygame.draw.rect(tela, (29, 43, 53), (x+w//2-10, y+h, 20, 25))
        pygame.draw.rect(tela, (70, 93, 104), (x+w//2-32, y+h+21, 64, 5))
        _painel_industrial(tela, rect, selecionado)
        _texto_holograma(tela, fontes["menu_opcao"], titulo, (x+w//2, y+46), w-40, selecionado)
        subtitulo = "SEM LIMITE" if modo == "infinito" else "PROGRESSÃO" if modo == "fases" else "INSPETORES"
        _texto_holograma(tela, fontes["menu_detalhe"], subtitulo, (x+w//2, y+77), w-40, espacamento=1)
        _texto_central(tela, fontes["menu_detalhe"], f"[ {tecla} ]", (x+w//2, y+99), CIANO)
    for rect, rotulo, valor in [((204, 420, 156, 74), "RECORDE", estado["recorde"]),
                                ((440, 420, 156, 74), "SALDO", estado.get("perfil", {}).get("saldo", 0))]:
        _painel_industrial(tela, rect)
        x, y, w, h = rect
        _texto_holograma(tela, fontes["menu_detalhe"], rotulo,
                         (x+w//2, y+20), w-32, espacamento=2)
        _texto_holograma(tela, fontes["menu_opcao"], f"{valor:,}".replace(",", "."),
                         (x+w//2, y+44), w-32, True, espacamento=1)
    desenhar_inspetor(tela, 1, estado.get("perfil", {}).get("equipado", "padrao"))
    _cartao(tela, (0, 574, 800, 26), 245)
    _texto_central(tela, fontes["pequena"],
                   "Clique ou setas + Enter · 1: Fases · 2: Infinito · 3: Loja · Esc: sair", (400, 587), SUAVE)


def _botao_pagina(tela, fontes, rect, texto, direcao, habilitado):
    rect = pygame.Rect(rect)
    cor = CIANO if habilitado else (76, 97, 110)
    _cartao(tela, rect)
    pygame.draw.rect(tela, cor, rect, 2)
    cx = rect.left + 16 if direcao < 0 else rect.right - 16
    cy = rect.centery
    pygame.draw.polygon(tela, cor, [(cx+direcao*5, cy), (cx-direcao*4, cy-6), (cx-direcao*4, cy+6)])
    _texto_central(tela, fontes["pequena"], texto, (rect.centerx-direcao*8, cy), cor)


def desenhar_loja(tela, fontes, estado):
    desenhar_fundo(tela)
    _cartao(tela, (24, 36, 752, 530), 247)
    _texto(tela, fontes["titulo"], "LOJA DE INSPETORES", (48, 56), CIANO)
    perfil = estado["perfil"]
    saldo = f"{perfil['saldo']:,}".replace(",", ".")
    _texto(tela, fontes["normal"], f"Saldo: {saldo} pontos", (48, 96), AMARELO)
    _texto(tela, fontes["pequena"], "Apenas cosméticos · Catálogo em ordem crescente de preço · 10 pontos por acerto", (48, 127), SUAVE)
    selecao = estado.get("loja_selecao", 0)
    pagina = selecao // INSPETORES_POR_PAGINA
    inicio = pagina * INSPETORES_POR_PAGINA
    for coluna, item in enumerate(INSPETORES[inicio:inicio + INSPETORES_POR_PAGINA]):
        rect = pygame.Rect(LOJA_CARTOES[coluna])
        x = rect.x
        _cartao(tela, rect)
        selecionado = inicio + coluna == selecao
        pygame.draw.rect(tela, CIANO if selecionado else SUAVE, rect, 3 if selecionado else 1)
        arte = _arte_inspetor(item["retrato"], (184, 184))
        if arte is not None:
            tela.blit(arte, arte.get_rect(midbottom=(x+116, 357)))
        else:
            _texto(tela, fontes["pequena"], "Retrato indisponível", (x+16, 260), AMARELO)
        _texto(tela, fontes["numero"], item["nome"], (x+16, 364))
        valor = f"{item['preco']:,}".replace(",", ".")
        preco = f"Preço: {valor} pontos" if item["preco"] else "Grátis"
        _texto(tela, fontes["pequena"], preco, (x+16, 397), SUAVE)
        status = ("EQUIPADO" if perfil["equipado"] == item["id"] else
                  "COMPRADO" if item["id"] in perfil["comprados"] else "DISPONÍVEL")
        _texto(tela, fontes["pequena"], status, (x+16, 424), VERDE if status != "DISPONÍVEL" else AMARELO)
    paginas = ceil(len(INSPETORES) / INSPETORES_POR_PAGINA)
    _botao_pagina(tela, fontes, LOJA_ANTERIOR, "ANTERIOR", -1, pagina > 0)
    _botao_pagina(tela, fontes, LOJA_PROXIMA, "PRÓXIMA", 1, pagina < paginas - 1)
    _texto_central(tela, fontes["pequena"],
                   f"Página {pagina + 1}/{paginas} · {len(INSPETORES)} inspetores", (400, 475), TEXTO)
    _linhas(tela, fontes["pequena"], estado.get("loja_mensagem", ""), 48, 499, 704, CIANO)
    _texto(tela, fontes["pequena"], estado.get("aviso_carteira", ""), (48, 520), AMARELO)
    _texto(tela, fontes["rotulo"], "Clique/setas: selecionar | PgUp/PgDn: página | Enter: comprar/equipar | Esc/M: menu",
           (48, 546), SUAVE)


def desenhar_fase_concluida(tela, fontes, estado):
    """Resumo entre fases e indicação do desafio seguinte."""
    desenhar_fundo(tela)
    desenhar_hud(tela, fontes, estado)
    _cartao(tela, (145, 190, 510, 225), 242)
    _texto(tela, fontes["titulo"], f"FASE {estado['fase_numero']} CONCLUÍDA", (192, 222), VERDE)
    proxima = estado["fase_numero"] + 1
    total = total_da_fase(proxima)
    nivel_atual = estado.get("nivel_dificuldade", 0)
    nivel_proximo = max(0, (proxima - 1) // 2)
    _texto(tela, fontes["normal"], f"Próxima fase: {proxima}  ·  {total} produtos",
           (192, 282), TEXTO)
    if nivel_proximo > nivel_atual:
        aviso = "A dificuldade vai aumentar. Fique atento ao tempo e à velocidade."
    else:
        aviso = "A quantidade aumenta; a dificuldade permanece neste nível."
    _linhas(tela, fontes["pequena"], aviso, 192, 319, 410, SUAVE)
    _texto(tela, fontes["pequena"], estado.get("controles", "Enter: próxima fase"),
           (192, 382), CIANO)


def desenhar_rodape(tela, fontes, estado, portas):
    _cartao(tela, (0, 574, 800, 26), 228)
    ocupadas = sum(porta == "fechada" for porta in portas)
    texto = f"{ocupadas} esteira(s) com produto na zona" if ocupadas else "Inspeção livre · portas abertas"
    _texto(tela, fontes["pequena"], texto, (12, 577), AMARELO if "fechada" in portas else CIANO)
    identificacao = (f"FASE {estado['fase_numero']}" if estado.get("modo") != MODO_INFINITO
                    else "MODO INFINITO")
    _texto(tela, fontes["rotulo"], identificacao, (290, 581), CIANO)
    controles = estado.get("controles", "Ciano: livre · Âmbar: ocupada")
    _texto(tela, fontes["pequena"], controles, (460, 577), SUAVE)


def _desenhar_quadro(tela, interface, fontes, estado, zona, rect_produto, tempo_ms):
    if estado["fase"] == FASE_LOJA:
        desenhar_loja(interface, fontes, estado)
        return
    if estado["fase"] == FASE_MENU:
        desenhar_menu(interface, fontes, estado)
        return
    if estado["fase"] == FASE_CONCLUIDA:
        desenhar_fase_concluida(interface, fontes, estado)
        return
    if estado["fase"] == FASE_FIM:
        desenhar_fundo(tela)
        desenhar_hud(interface, fontes, estado)
        desenhar_tela_fim(interface, fontes, estado)
        return
    ativos = estado.get("produtos_ativos", [])
    renderizaveis = [(ativo["produto"], rect_produto_ativo(ativo)) for ativo in ativos]
    produto_atual = next((p for p, rect in renderizaveis
                         if p["faixa"] == estado["faixa_inspetor"]
                         and rect.colliderect(zona_da_faixa(zona, p["faixa"]))), None)
    portas = estados_portas_inspecao(renderizaveis, None, zona)
    faixa = estado["faixa_inspetor"]
    desenhar_cenario(tela, zona, portas, faixa, tempo_ms, estado["fase"] == FASE_JOGANDO)
    for produto, rect in renderizaveis:
        ativo = next(item for item in ativos if item["produto"] is produto)
        prazo = ativo["tempo_decisao"] if ativo["chegou"] else ativo["tempo_chegada"]
        # Usa o prazo atribuído ao produto, mesmo se o nível já tiver subido.
        limite = (ativo.get("limite_decisao", TEMPO_DECISAO) if ativo["chegou"]
                  else ativo.get("limite_chegada", TEMPO_CHEGADA))
        largura_barra = max(18, rect.width)
        x_barra = rect.centerx-largura_barra//2
        y_barra = rect.top-8
        if rect.colliderect(zona_da_faixa(zona, produto["faixa"])):
            pygame.draw.rect(tela, (12, 20, 29), (x_barra, y_barra, largura_barra, 5))
            pygame.draw.rect(tela, AMARELO if not ativo["chegou"] else CIANO,
                             (x_barra, y_barra, round(largura_barra*max(0, min(1, prazo/max(.01, limite)))), 5))
        if portas[produto["faixa"]] == "fechada":
            pygame.draw.rect(tela, (49, 129, 140), rect.inflate(6, 6), 1, border_radius=3)
        desenhar_produto(tela, rect, produto)
        if rect.top < Y_PASSAGEM_PORTA:
            # O produto passa por trás da travessa, sem ser pintado sobre ela.
            desenhar_portas(tela, portas)
    desenhar_inspetor(tela, estado["faixa_inspetor"], estado.get("perfil", {}).get("equipado", "padrao"))
    # UI por último: mesma organização em todas as resoluções.
    desenhar_hud(interface, fontes, estado)
    if produto_atual is not None:
        ativo = next(item for item in ativos if item["produto"] is produto_atual)
        exibicao = dict(produto_atual)
        exibicao["_tempo_restante"] = (ativo["tempo_decisao"] if ativo["chegou"]
                                        else ativo["tempo_chegada"])
        desenhar_painel(interface, fontes, exibicao)
    else:
        desenhar_painel_vazio(interface, fontes)
    desenhar_rodape(interface, fontes, estado, portas)
    mensagem = estado.get("feedback_mensagem")
    if mensagem:
        cor = VERDE if mensagem == "Inspeção correta" else AMARELO if "Tempo esgotado" in mensagem else VERMELHO
        _cartao(interface, (248, 534, 304, 30), 232)
        texto = fontes["pequena"].render(mensagem, True, cor)
        interface.blit(texto, texto.get_rect(center=(400, 549)))
    if estado.get("aviso_carteira"):
        _cartao(interface, (12, 502, 776, 26))
        _texto(interface, fontes["pequena"], estado["aviso_carteira"], (24, 505), AMARELO)


def desenhar_jogo(tela, fontes, estado, zona, rect_produto, tempo_ms=None):
    """Estado/Rects usam 800×600. Tempo opcional controla somente animação visual."""
    tempo_ms = pygame.time.get_ticks() if tempo_ms is None else tempo_ms
    if tela.get_size() == (800, 600):
        _desenhar_quadro(tela, tela, fontes, estado, zona, rect_produto, tempo_ms)
        return
    if estado["fase"] in (FASE_MENU, FASE_CONCLUIDA, FASE_LOJA):
        cena = pygame.Surface((800, 600))
        _desenhar_quadro(cena, cena, fontes, estado, zona, rect_produto, tempo_ms)
        escala = min(tela.get_width()/800, tela.get_height()/600)
        cena = pygame.transform.scale(cena, (round(800*escala), round(600*escala)))
        tela.fill(FUNDO)
        tela.blit(cena, cena.get_rect(center=tela.get_rect().center))
        return
    cena = pygame.Surface((800, 600))
    interface = pygame.Surface((800, 600), pygame.SRCALPHA)
    _desenhar_quadro(cena, interface, fontes, estado, zona, rect_produto, tempo_ms)
    # Preservar o primeiro plano ao recortar uma janela larga: não cortar os pés.
    tela.blit(_cobrir(cena, tela.get_size(), ancorar_base=True), (0, 0))
    # A cena pode ser recortada; a interface inteira permanece visível.
    escala = min(tela.get_width()/800, tela.get_height()/600)
    def colocar_area(area, ancora, posicao):
        trecho = interface.subsurface(area)
        trecho = pygame.transform.scale(trecho, (round(trecho.get_width()*escala),
                                                 round(trecho.get_height()*escala)))
        tela.blit(trecho, trecho.get_rect(**{ancora: posicao}))

    if estado["fase"] == FASE_FIM:
        colocar_area((0, 0, 800, 62), "midtop", (tela.get_width()//2, 0))
        colocar_area((90, 78, 620, 484), "center", tela.get_rect().center)
    else:
        colocar_area((0, 0, 800, 240), "midtop", (tela.get_width()//2, 0))
        colocar_area((0, 574, 800, 26), "midbottom", (tela.get_width()//2, tela.get_height()))
