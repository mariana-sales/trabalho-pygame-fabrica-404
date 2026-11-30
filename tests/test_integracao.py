"""Contratos entre o loop da Mariana, o layout, as portas e a persistência."""
import copy
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame
import pytest
from src import jogo, desenho, funcoes
from src.config import (FAIXAS_X, Y_PARADA_PRODUTO,
DURACAO_MENSAGEM_RESULTADO, Y_PASSAGEM_PORTA, FASE_CONCLUIDA)
from src.dados import carregar_recorde
from src.transporte import rect_produto_ativo


@pytest.fixture
def eventos(monkeypatch):
    pygame.init()
    fila = []
    monkeypatch.setattr(pygame.event, "get", lambda: list(fila))
    yield fila
    pygame.quit()


@pytest.mark.parametrize("faixa", range(3))
def test_primeira_colisao_permite_decisao_com_porta_ja_fechada(faixa, tmp_path):
    estado = funcoes.criar_estado(0)
    estado["produtos"][0]["faixa"] = estado["faixa_inspetor"] = faixa
    funcoes.iniciar_fluxo_produtos(estado)  
    ativo = estado["produtos_ativos"][0]
    zona = jogo.criar_zona()
    while not rect_produto_ativo(ativo).colliderect(zona):
        jogo.atualizar(estado, tmp_path / "recorde.txt", zona)
    assert ativo["pos_y"] < Y_PARADA_PRODUTO  
    rect = rect_produto_ativo(ativo)
    assert rect.top >= Y_PASSAGEM_PORTA
    portas = desenho.estados_portas_inspecao([(ativo["produto"], rect)], None, zona)
    assert portas[faixa] == "fechada"  
    jogo.tentar_decidir(estado, "aprovar", zona)
    assert estado["resultado"]["decisao"] == "aprovar"  
    assert ativo not in estado["produtos_ativos"]  
    assert estado["fase"] == "jogando"  
    assert estado["feedback_mensagem"]


def test_zona_preserva_largura_das_tres_marcacoes():
    zona = jogo.criar_zona()
    for faixa, x in enumerate(FAIXAS_X):
        rect = desenho.zona_da_faixa(zona, faixa)
        assert rect.width == 80
        assert rect.centerx == x


@pytest.mark.parametrize("fps", [30, 60, 144])
def test_mensagem_de_resultado_dura_o_tempo_configurado(fps, tmp_path):
    estado = funcoes.criar_estado(0)
    estado["faixa_inspetor"] = estado["produtos"][0]["faixa"]
    funcoes.iniciar_fluxo_produtos(estado)
    estado["produtos_ativos"][0]["pos_y"] = Y_PARADA_PRODUTO
    zona = jogo.criar_zona()
    jogo.tentar_decidir(estado, "aprovar", zona)
    assert estado["feedback_temporizador"] == DURACAO_MENSAGEM_RESULTADO
    assert estado["feedback_mensagem"]
    ainda_visivel = int(0.95 * DURACAO_MENSAGEM_RESULTADO * fps)
    total = int(1.05 * DURACAO_MENSAGEM_RESULTADO * fps) + 1
    for quadro in range(1, total + 1):
        jogo.atualizar(estado, tmp_path / "recorde.txt", zona, 1/fps)
        if quadro <= ainda_visivel:
            assert estado["feedback_mensagem"]
    assert estado["feedback_mensagem"] is None
    assert estado["feedback_temporizador"] == 0
    assert estado["fase"] == "jogando"  


@pytest.mark.parametrize("fase", ["feedback", "fim"])
def test_setas_e_decisoes_bloqueadas_fora_da_partida(fase, eventos):
    estado = funcoes.criar_estado(0)
    estado.update(fase=fase, pos_produto=Y_PARADA_PRODUTO)
    antes = copy.deepcopy(estado)
    for tecla in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_r):
        eventos[:] = [pygame.event.Event(pygame.KEYDOWN, key=tecla)]
        assert jogo.processar_eventos(estado, jogo.criar_zona())
        assert estado == antes


def test_enter_reinicia_preservando_recorde_e_identidade_do_estado(eventos):
    estado = funcoes.criar_estado(100)
    estado.update(fase="fim", indice=9, pontos=100, erros=2, desfecho="vitoria")
    identidade = id(estado)
    eventos[:] = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)]
    assert jogo.processar_eventos(estado, jogo.criar_zona())
    assert id(estado) == identidade
    assert estado["recorde"] == 100
    assert estado["pontos"] == estado["erros"] == estado["indice"] == 0
    assert estado["fase"] == "jogando"
    assert len(estado["produtos"]) == 10
    antes = copy.deepcopy(estado)
    jogo.processar_eventos(estado, jogo.criar_zona())
    assert estado == antes  # Enter fora do fim não reinicia.


@pytest.mark.parametrize("tipo,campos", [(pygame.QUIT, {}), (pygame.KEYDOWN, {"key": pygame.K_ESCAPE})])
def test_fecha_em_qualquer_fase(tipo, campos, eventos):
    for fase in ("jogando", "feedback", "fim"):
        estado = funcoes.criar_estado(0)
        estado["fase"] = fase
        eventos[:] = [pygame.event.Event(tipo, **campos)]
        assert not jogo.processar_eventos(estado, jogo.criar_zona())


def test_derrota_no_decimo_e_recorde_persistente(tmp_path, monkeypatch):
    caminho = tmp_path / "nova_pasta" / "recorde.txt"
    estado = funcoes.criar_estado(0)
    estado.update(pontos=70, erros=2, produtos_concluidos=9, proximo_produto=9)
    funcoes.liberar_proximo_produto(estado)
    ativo = estado["produtos_ativos"][0]
    ativo["pos_y"] = Y_PARADA_PRODUTO
    produto = ativo["produto"]
    estado["faixa_inspetor"] = produto["faixa"]
    errada = "aprovar" if produto["defeitos"] else "rejeitar"
    zona = jogo.criar_zona()
    jogo.tentar_decidir(estado, errada, zona)
    assert estado["fase"] == "fim"  
    assert not caminho.exists()  
    jogo.atualizar(estado, caminho, zona, 2)
    assert estado["desfecho"] == "derrota"
    assert estado["produtos_concluidos"] == 10
    assert estado["recorde"] == carregar_recorde(caminho) == 70
    estado = funcoes.criar_estado(carregar_recorde(caminho))
    estado.update(pontos=60, erros=2, produtos_concluidos=10,
                  proximo_produto=len(estado["produtos"]), produtos_ativos=[])
    monkeypatch.setattr(jogo, "salvar_recorde", lambda *args: pytest.fail("Não deve regravar recorde menor"))
    jogo.atualizar(estado, caminho, zona)
    assert estado["fase"] == FASE_CONCLUIDA  
    assert estado["desfecho"] is None
    assert estado["recorde"] == carregar_recorde(caminho) == 70

def test_feedback_das_regras_cabe_no_painel(eventos):
    fontes = desenho.criar_fontes()
    produto = dict(nome="Caixa", faixa=1, defeitos=list(funcoes.DEFEITOS), recomendacao_ia="aprovar")
    for decisao in (None, "aprovar", "rejeitar"):
        resultado = funcoes.avaliar_decisao(produto, decisao)
        linhas = desenho.linhas_feedback(produto, resultado)
        assert linhas[1:] == funcoes.texto_feedback(produto, resultado)[1:]
        for i, linha in enumerate(linhas):
            fonte = fontes["normal"] if i == 0 else fontes["pequena"]
            assert fonte.size(linha)[0] <= 744


def test_loop_real_fase_concluida_enter_derrota_e_recorde(tmp_path, monkeypatch):
    """Percorre executar_jogo (menu, fase concluída, nova partida, derrota) com teclas reais."""
    caminho = tmp_path / "sessao" / "recorde.txt"
    monkeypatch.setattr(jogo, "CAMINHO_RECORDE", str(caminho))
    monkeypatch.setattr(jogo, "CAMINHO_PERFIL", str(tmp_path / "sessao" / "inspetores.json"))
    quadros = []
    fases_vistas = []
    desenhar = jogo.desenhar_jogo

    class Relogio:
        def tick(self, fps):
            return 100  # Cada quadro simula 0,1 s.

    monkeypatch.setattr(jogo.pygame.time, "Clock", Relogio)

    def observar(tela, fontes, estado, zona, rect):
        quadros.append(copy.deepcopy(estado))
        if not fases_vistas or fases_vistas[-1] != estado["fase"]:
            fases_vistas.append(estado["fase"])
        desenhar(tela, fontes, estado, zona, rect)

    def teclado():
        assert len(quadros) < 5000, "O loop não alcançou o fim esperado"
        if not quadros:
            return []
        estado = quadros[-1]
        concluidas = fases_vistas.count(FASE_CONCLUIDA)
        if estado["fase"] == "menu":
            return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1)]  
        if estado["fase"] == FASE_CONCLUIDA:
            if "fim" in fases_vistas:
                return []
            return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)]  # Próxima fase.
        if estado["fase"] == "fim":
            return [pygame.event.Event(pygame.QUIT)]
        for ativo in estado["produtos_ativos"]:
            produto = ativo["produto"]
            diferenca = produto["faixa"] - estado["faixa_inspetor"]
            if diferenca:
                tecla = pygame.K_RIGHT if diferenca > 0 else pygame.K_LEFT
            else:
                decisao = funcoes.resposta_correta(produto)
                if concluidas:  
                    decisao = "rejeitar" if decisao == "aprovar" else "aprovar"
                tecla = pygame.K_a if decisao == "aprovar" else pygame.K_r
            return [pygame.event.Event(pygame.KEYDOWN, key=tecla)]
        return []

    monkeypatch.setattr(jogo, "desenhar_jogo", observar)
    monkeypatch.setattr(jogo.pygame.event, "get", teclado)
    jogo.executar_jogo()
    assert fases_vistas == ["menu", "jogando", FASE_CONCLUIDA, "jogando", "fim"]
    assert quadros[-1]["desfecho"] == "derrota"
    assert quadros[-1]["fase_numero"] == 2
    assert carregar_recorde(caminho) == 100  
    assert quadros[-1]["recorde"] == 100
    assert "Enter" in quadros[-1]["controles"]