"""Áudio do jogo: música de fundo em loop e efeitos sonoros.

Se o mixer ou algum arquivo não estiver disponível, o jogo continua em silêncio.
"""
from collections import deque
from pathlib import Path
import pygame

from src.config import (
    CAMINHO_MUSICA_FUNDO,
    CAMINHO_SOM_CLIQUE,
    CAMINHO_SOM_CORRETO,
    CAMINHO_SOM_INCORRETO,
    VOLUME_MUSICA,
    VOLUME_EFEITOS,
)

RAIZ = Path(__file__).resolve().parents[1]
CANAL_DECISAO = 0  # canal reservado só para os efeitos de acerto e erro

_sons = {}
_fila_decisao = deque()


def _carregar_som(caminho):
    """Carrega um efeito; devolve None se o arquivo faltar ou não puder ser lido."""
    try:
        som = pygame.mixer.Sound(str(RAIZ / caminho))
        som.set_volume(VOLUME_EFEITOS)
        return som
    except (pygame.error, OSError):
        return None


def _iniciar_musica():
    try:
        pygame.mixer.music.load(str(RAIZ / CAMINHO_MUSICA_FUNDO))
        pygame.mixer.music.set_volume(VOLUME_MUSICA)
        pygame.mixer.music.play(loops=-1)
    except (pygame.error, OSError):
        pass


def iniciar_audio():
    """Inicializa o mixer, carrega os efeitos e começa a música em loop."""
    _sons.clear()
    _fila_decisao.clear()
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        # O canal 0 fica fora da escolha automática: só os efeitos de decisão o usam.
        pygame.mixer.set_reserved(1)
    except pygame.error:
        return False
    _sons["clique"] = _carregar_som(CAMINHO_SOM_CLIQUE)
    _sons["correto"] = _carregar_som(CAMINHO_SOM_CORRETO)
    _sons["incorreto"] = _carregar_som(CAMINHO_SOM_INCORRETO)
    _iniciar_musica()
    return True


def encerrar_audio():
    """Para a música e limpa o estado antes de o Pygame ser encerrado."""
    _fila_decisao.clear()
    _sons.clear()
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()


def _audio_ativo():
    return bool(_sons) and pygame.mixer.get_init() is not None


def tocar_clique():
    """Clique de menu: toca na hora, sem esperar os efeitos de decisão."""
    if not _audio_ativo():
        return
    som = _sons.get("clique")
    if som is not None:
        som.play()


def tocar_decisao(acertou):
    """Efeito de acerto ou erro: nunca interrompe nem sobrepõe o anterior."""
    if not _audio_ativo():
        return
    som = _sons.get("correto" if acertou else "incorreto")
    if som is not None:
        _fila_decisao.append(som)
        atualizar_audio()


def atualizar_audio():
    """Toca o próximo efeito de decisão da fila quando o canal ficar livre."""
    if not _audio_ativo() or not _fila_decisao:
        return
    canal = pygame.mixer.Channel(CANAL_DECISAO)
    if not canal.get_busy():
        canal.play(_fila_decisao.popleft())
