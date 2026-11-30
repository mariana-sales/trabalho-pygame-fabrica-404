"""Áudio: arquivos, fila dos efeitos de decisão e pontos de acionamento no jogo."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from pathlib import Path
import pygame
import pytest
from src import audio, config, funcoes, jogo
from src.interface import MENU_OPCOES


class SomFalso:
    def __init__(self, caminho):
        if not os.path.exists(caminho):
            raise FileNotFoundError(caminho)
        self.nome = Path(caminho).name

    def set_volume(self, volume):
        pass

    def play(self):
        MixerFalso.log.append(("efeito", self.nome))


class CanalFalso:
    ocupado = False

    def get_busy(self):
        return CanalFalso.ocupado

    def play(self, som):
        CanalFalso.ocupado = True
        MixerFalso.log.append(("canal", som.nome))


class MusicaFalsa:
    @staticmethod
    def load(caminho):
        if not os.path.exists(caminho):
            raise FileNotFoundError(caminho)
        MixerFalso.log.append(("musica", Path(caminho).name))

    @staticmethod
    def set_volume(volume):
        pass

    @staticmethod
    def play(loops=0):
        MixerFalso.log.append(("loops", loops))

    @staticmethod
    def stop():
        MixerFalso.log.append(("parou",))


class MixerFalso:
    """Mixer simulado: não precisa de placa de som e permite observar o que tocou."""
    log = []
    iniciado = None
    falha_ao_iniciar = False
    Sound = SomFalso
    music = MusicaFalsa

    @staticmethod
    def get_init():
        return MixerFalso.iniciado

    @staticmethod
    def init():
        if MixerFalso.falha_ao_iniciar:
            raise pygame.error("sem dispositivo de áudio")
        MixerFalso.iniciado = (44100, -16, 2)

    @staticmethod
    def set_reserved(quantidade):
        MixerFalso.log.append(("reservados", quantidade))

    @staticmethod
    def Channel(indice):
        MixerFalso.log.append(("canal_pedido", indice))
        return CanalFalso()


@pytest.fixture
def mixer(monkeypatch):
    MixerFalso.log = []
    MixerFalso.iniciado = None
    MixerFalso.falha_ao_iniciar = False
    CanalFalso.ocupado = False
    monkeypatch.setattr(audio.pygame, "mixer", MixerFalso)
    audio._sons.clear()
    audio._fila_decisao.clear()
    yield MixerFalso
    audio._sons.clear()
    audio._fila_decisao.clear()


def tocados(mixer, tipo):
    return [item[1] for item in mixer.log if item[0] == tipo]


@pytest.mark.parametrize("caminho", [
    config.CAMINHO_MUSICA_FUNDO,
    config.CAMINHO_SOM_CLIQUE,
    config.CAMINHO_SOM_CORRETO,
    config.CAMINHO_SOM_INCORRETO,
])
def test_arquivos_de_audio_existem_e_nao_estao_vazios(caminho):
    arquivo = audio.RAIZ / caminho
    assert arquivo.is_file()
    assert arquivo.stat().st_size > 0


def test_sem_audio_iniciado_nada_toca_e_nada_quebra(mixer):
    audio.tocar_clique()
    audio.tocar_decisao(True)
    audio.tocar_decisao(False)
    audio.atualizar_audio()
    audio.encerrar_audio()
    assert not tocados(mixer, "efeito") and not tocados(mixer, "canal")


def test_iniciar_toca_musica_em_loop_e_reserva_canal_de_decisao(mixer):
    assert audio.iniciar_audio()
    assert tocados(mixer, "musica") == [Path(config.CAMINHO_MUSICA_FUNDO).name]
    assert tocados(mixer, "loops") == [-1]
    assert tocados(mixer, "reservados") == [1]
    assert set(audio._sons) == {"clique", "correto", "incorreto"}
    assert all(audio._sons.values())


def test_mixer_indisponivel_deixa_o_jogo_mudo(mixer):
    mixer.falha_ao_iniciar = True
    assert audio.iniciar_audio() is False
    audio.tocar_clique()
    audio.tocar_decisao(True)
    assert not mixer.log


def test_arquivos_ausentes_nao_derrubam_o_audio(mixer, monkeypatch):
    monkeypatch.setattr(audio, "CAMINHO_MUSICA_FUNDO", "assets/sons/nao_existe.ogg")
    monkeypatch.setattr(audio, "CAMINHO_SOM_CLIQUE", "assets/sons/nao_existe.mp3")
    assert audio.iniciar_audio()
    assert not tocados(mixer, "musica")
    assert audio._sons["clique"] is None
    audio.tocar_clique()
    assert not tocados(mixer, "efeito")
    audio.tocar_decisao(True)
    assert tocados(mixer, "canal") == [Path(config.CAMINHO_SOM_CORRETO).name]


def test_clique_toca_na_hora_mesmo_com_decisao_em_andamento(mixer):
    audio.iniciar_audio()
    audio.tocar_decisao(True)
    assert CanalFalso.ocupado
    audio.tocar_clique()
    audio.tocar_clique()
    assert tocados(mixer, "efeito") == [Path(config.CAMINHO_SOM_CLIQUE).name] * 2


def test_decisao_correta_e_incorreta_usam_os_arquivos_certos(mixer):
    audio.iniciar_audio()
    audio.tocar_decisao(True)
    CanalFalso.ocupado = False
    audio.tocar_decisao(False)
    assert tocados(mixer, "canal") == [Path(config.CAMINHO_SOM_CORRETO).name,
                                       Path(config.CAMINHO_SOM_INCORRETO).name]


def test_decisao_nova_espera_a_anterior_terminar(mixer):
    audio.iniciar_audio()
    audio.tocar_decisao(False)
    audio.tocar_decisao(True)
    audio.atualizar_audio()
    assert tocados(mixer, "canal") == [Path(config.CAMINHO_SOM_INCORRETO).name]
    assert len(audio._fila_decisao) == 1
    CanalFalso.ocupado = False  # o primeiro efeito terminou
    audio.atualizar_audio()
    assert tocados(mixer, "canal") == [Path(config.CAMINHO_SOM_INCORRETO).name,
                                       Path(config.CAMINHO_SOM_CORRETO).name]
    assert not audio._fila_decisao


def test_rajada_de_tres_decisoes_toca_uma_por_vez_na_ordem(mixer):
    audio.iniciar_audio()
    for acertou in (False, True, False):
        audio.tocar_decisao(acertou)
    esperado = [Path(config.CAMINHO_SOM_INCORRETO).name, Path(config.CAMINHO_SOM_CORRETO).name,
                Path(config.CAMINHO_SOM_INCORRETO).name]
    for tocados_ate_agora in range(1, 4):
        assert tocados(mixer, "canal") == esperado[:tocados_ate_agora]
        CanalFalso.ocupado = False
        audio.atualizar_audio()
    assert tocados(mixer, "canal") == esperado
    CanalFalso.ocupado = False
    audio.atualizar_audio()
    assert len(tocados(mixer, "canal")) == 3  # fila vazia: nada novo


def test_encerrar_para_a_musica_e_descarta_a_fila(mixer):
    audio.iniciar_audio()
    audio.tocar_decisao(True)
    audio.tocar_decisao(False)
    audio.encerrar_audio()
    assert ("parou",) in mixer.log
    assert not audio._fila_decisao and not audio._sons
    antes = list(mixer.log)
    audio.tocar_clique()
    audio.tocar_decisao(True)
    assert mixer.log == antes


# --- Pontos de acionamento em jogo.py ---

@pytest.fixture
def eventos(monkeypatch):
    fila = []
    monkeypatch.setattr(pygame.event, "get", lambda: list(fila))
    return fila


@pytest.fixture
def chamadas(monkeypatch):
    registro = []
    monkeypatch.setattr(jogo, "tocar_clique", lambda: registro.append("clique"))
    monkeypatch.setattr(jogo, "tocar_decisao", lambda acertou: registro.append(acertou))
    return registro


def tecla(codigo):
    return pygame.event.Event(pygame.KEYDOWN, key=codigo)


def clique_no_centro(indice):
    centro = pygame.Rect(MENU_OPCOES[indice][3]).center
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=centro)


@pytest.mark.parametrize("codigo", [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_l, pygame.K_RETURN])
def test_clique_ao_ativar_opcao_do_menu_por_teclado(codigo, eventos, chamadas):
    estado = funcoes.criar_estado_menu(0)
    eventos[:] = [tecla(codigo)]
    assert jogo.processar_eventos(estado, jogo.criar_zona())
    assert chamadas == ["clique"]


@pytest.mark.parametrize("indice", range(len(MENU_OPCOES)))
def test_clique_ao_clicar_em_cada_painel_do_menu(indice, eventos, chamadas):
    estado = funcoes.criar_estado_menu(0)
    eventos[:] = [clique_no_centro(indice)]
    jogo.processar_eventos(estado, jogo.criar_zona())
    assert chamadas == ["clique"]


def test_navegar_no_menu_ou_clicar_fora_dos_paineis_nao_toca(eventos, chamadas):
    estado = funcoes.criar_estado_menu(0)
    eventos[:] = [tecla(pygame.K_LEFT), tecla(pygame.K_RIGHT), tecla(pygame.K_UP), tecla(pygame.K_DOWN),
                  pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(5, 5)),
                  pygame.event.Event(pygame.MOUSEMOTION, pos=(100, 300), rel=(0, 0), buttons=(0, 0, 0))]
    jogo.processar_eventos(estado, jogo.criar_zona())
    assert chamadas == []
    assert estado["fase"] == "menu"


def test_dentro_da_loja_nao_toca_clique(eventos, chamadas):
    estado = funcoes.criar_estado_menu(0)
    jogo.ativar_opcao_menu(estado, 2)  # abrir a loja é a única ação com clique
    assert estado["fase"] == "loja"
    assert chamadas == ["clique"]
    chamadas.clear()
    for codigo in (pygame.K_RIGHT, pygame.K_LEFT, pygame.K_PAGEDOWN, pygame.K_PAGEUP, pygame.K_RETURN):
        eventos[:] = [tecla(codigo)]
        jogo.processar_eventos(estado, jogo.criar_zona())
    eventos[:] = [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(120, 300))]
    jogo.processar_eventos(estado, jogo.criar_zona())
    assert chamadas == []


def _estado_com_produto():
    estado = funcoes.criar_estado(0)
    funcoes.iniciar_fluxo_produtos(estado)
    ativo = estado["produtos_ativos"][0]
    return estado, ativo, ativo["produto"]


def test_decisao_correta_toca_som_de_acerto(chamadas):
    estado, ativo, produto = _estado_com_produto()
    certa = funcoes.resposta_correta(produto)
    jogo.finalizar_produto(estado, ativo, funcoes.avaliar_decisao(produto, certa))
    assert chamadas == [True]


def test_decisao_incorreta_toca_som_de_erro(chamadas):
    estado, ativo, produto = _estado_com_produto()
    errada = "rejeitar" if funcoes.resposta_correta(produto) == "aprovar" else "aprovar"
    jogo.finalizar_produto(estado, ativo, funcoes.avaliar_decisao(produto, errada))
    assert chamadas == [False]


def test_prazo_expirado_toca_som_de_erro(chamadas):
    estado, ativo, produto = _estado_com_produto()
    jogo.finalizar_produto(estado, ativo, funcoes.avaliar_decisao(produto, None))
    assert chamadas == [False]


def test_produto_ja_finalizado_nao_toca_som_duas_vezes(chamadas):
    estado, ativo, produto = _estado_com_produto()
    resultado = funcoes.avaliar_decisao(produto, funcoes.resposta_correta(produto))
    jogo.finalizar_produto(estado, ativo, resultado)
    jogo.finalizar_produto(estado, ativo, resultado)
    assert chamadas == [True]


def test_loop_inicia_atualiza_e_encerra_o_audio(monkeypatch):
    ordem = []
    lotes = iter([[], [pygame.event.Event(pygame.QUIT)]])
    monkeypatch.setattr(jogo.pygame.event, "get", lambda: next(lotes))
    monkeypatch.setattr(jogo, "carregar_recorde", lambda _: 0)
    monkeypatch.setattr(jogo, "persistir_carteira", lambda estado: True)
    monkeypatch.setattr(jogo, "iniciar_audio", lambda: ordem.append("iniciar"))
    monkeypatch.setattr(jogo, "atualizar_audio", lambda: ordem.append("atualizar"))
    monkeypatch.setattr(jogo, "encerrar_audio", lambda: ordem.append("encerrar"))
    jogo.executar_jogo()
    assert ordem == ["iniciar", "atualizar", "encerrar"]
