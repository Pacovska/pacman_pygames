import random
import pygame

from constantes import (
    COR_AZUL, COR_BRANCO, COR_FANTASMA_ALEATORIO, COR_FANTASMA_PERSEGUIDOR, COR_VERDE,
    COR_VERMELHO, FRAMES_VULNERAVEL, INTERVALO_FANTASMA_INICIAL, INTERVALO_FANTASMA_MINIMO,
    ALTURA_MAXIMA_TELA, LARGURA_MAXIMA_TELA, PONTOS_POR_FANTASMA, PONTOS_POR_PELLETS, PONTOS_POR_SUPER_PELLETS,
    REDUCAO_INTERVALO_POR_FASE, TAMANHO_CELULA, VIDAS_INICIAIS, ALTURA_HUD,
)

from fantasma_aleatorio import FantasmaAleatorio
from fantasma_perseguidor import FantasmaPerseguidor
from fases import carregar_fases
from pacman import Pacman

class SemVidasError(Exception):
    """Exceção personalizada lançada quando o jogador perde todas as vidas"""

class Jogo:
    """
    Controla o estado de uma partida: fase atual, labirinto, pontuação, vidas e pellets.
    A pontuação e as vidas são "privadas" (self._pontuacao, self._vidas) e só podem
    ser lidas de fora através das propriedades "pontuacao" e "vidas".
    Pontuação e vidas são mantidas ao trocar de fase.
    """

    def __init__(self, numero_fase=1):
        self.fases = carregar_fases()
        self.total_fases = len(self.fases)
        self._pontuacao = 0
        self._vidas = VIDAS_INICIAIS

        self.carregar_fase(numero_fase)

    @property
    def pontuacao(self):
        return self._pontuacao

    @property
    def vidas(self):
        return self._vidas

    def carregar_fase(self, numero_fase):
        self.numero_fase = numero_fase
        fase = self.fases[numero_fase - 1]

        self.labirinto = fase["labirinto"]
        self.linhas = len(self.labirinto)
        self.colunas = len(self.labirinto[0])

        self.tamanho_celula = min(
            TAMANHO_CELULA,
            LARGURA_MAXIMA_TELA // self.colunas,
            (ALTURA_MAXIMA_TELA - ALTURA_HUD) // self.linhas,
        )

        self.pacman = Pacman(*fase["posicao_pacman"])
        self.pellets = self.criar_pellets()
        self.super_pellets = self.criar_super_pellets()
        self.pellets_vida = self.criar_pellets_vida()

        self.fantasmas = []
        for indice, (linha, coluna) in enumerate(fase["posicao_fantasmas"]):
            if indice % 2 == 0:
                self.fantasmas.append(FantasmaAleatorio(linha, coluna, COR_FANTASMA_ALEATORIO))
            else:
                self.fantasmas.append(FantasmaPerseguidor(linha, coluna, COR_FANTASMA_PERSEGUIDOR))

        self.intervalo_fantasma = max(
            INTERVALO_FANTASMA_MINIMO,
            INTERVALO_FANTASMA_INICIAL - (numero_fase - 1) * REDUCAO_INTERVALO_POR_FASE
        )

        self.contador = 0
        self.frames_vulneravel = 0
        self._ultima_pos_pacman = self.pacman.posicao()

    def tem_proxima_fase(self):
        return self.numero_fase < self.total_fases

    def proxima_fase(self):
        self.carregar_fase(self.numero_fase + 1)

    def tamanho_tela(self):
        return (self.colunas * self.tamanho_celula,
                self.linhas * self.tamanho_celula + ALTURA_HUD)

    @property
    def vulneravel(self):
        return self.frames_vulneravel > 0

    def atualizar(self):
        posicao_atual = self.pacman.posicao()
        if posicao_atual in self.pellets:
            self.pellets.remove(posicao_atual)
            self._pontuacao += PONTOS_POR_PELLETS
        elif posicao_atual in self.super_pellets:
            self.super_pellets.remove(posicao_atual)
            self._pontuacao += PONTOS_POR_SUPER_PELLETS
            self.frames_vulneravel = FRAMES_VULNERAVEL
        elif posicao_atual in self.pellets_vida:
            self.pellets_vida.remove(posicao_atual)
            if self._vidas != VIDAS_INICIAIS:
                self._vidas += 1

        if self.frames_vulneravel > 0:
            self.frames_vulneravel -= 1

        self.contador += 1
        posicoes_anteriores = [f.posicao() for f in self.fantasmas]
        if self.contador % self.intervalo_fantasma == 0:
            for fantasma in self.fantasmas:
                fantasma.mover(self.pacman, self.labirinto)

        for fantasma, anterior in zip(self.fantasmas, posicoes_anteriores):
            bateu = fantasma.posicao() == posicao_atual
            atravessou = (fantasma.posicao() == self._ultima_pos_pacman
                          and anterior == posicao_atual)

            if bateu or atravessou:
                if self.vulneravel:
                    fantasma.resetar()
                    self._pontuacao += PONTOS_POR_FANTASMA
                else:
                    self.perde_vida()
                    break

    def desenhar_labirinto(self, tela):
        """Desenha as paredes do labirinto da fase atual."""
        for linha in range(self.linhas):
            for coluna in range(self.colunas):
                if self.labirinto[linha][coluna] == 1:
                    retangulo = pygame.Rect(
                        coluna * self.tamanho_celula,
                        linha * self.tamanho_celula,
                        self.tamanho_celula,
                        self.tamanho_celula
                    )
                    pygame.draw.rect(tela, COR_AZUL, retangulo)

    def _desenhar_bolinhas(self, tela, posicoes, cor, divisor):
        for linha, coluna in posicoes:
            centro_x = coluna * self.tamanho_celula + self.tamanho_celula // 2
            centro_y = linha * self.tamanho_celula + self.tamanho_celula // 2
            pygame.draw.circle(tela, cor, (centro_x, centro_y), self.tamanho_celula // divisor)

    def criar_pellets(self):
        pellets = {
            (linha, coluna)
            for linha in range(self.linhas)
            for coluna in range(self.colunas)
            if self.labirinto[linha][coluna] == 0
        }

        pellets.discard(self.pacman.posicao())

        return pellets

    def criar_super_pellets(self):
        super_pellets = random.sample(sorted(self.pellets), 4)
        for pellet in super_pellets:
            self.pellets.remove(pellet)

        return super_pellets

    def criar_pellets_vida(self):
        pellets_vida = random.sample(sorted(self.pellets), 1)
        for pellet in pellets_vida:
            self.pellets.remove(pellet)

        return pellets_vida

    def desenhar_pellets(self, tela):
        """Desenha os pellets comuns no mapa."""
        self._desenhar_bolinhas(tela, self.pellets, COR_BRANCO, 10)

    def desenha_super_pellets(self, tela):
        """Desenha os super pellets comuns no mapa."""
        self._desenhar_bolinhas(tela, self.super_pellets, COR_VERDE, 6)

    def desenha_pellets_vida(self, tela):
        """Desenha os pellets comuns no mapa."""
        self._desenhar_bolinhas(tela, self.pellets_vida, COR_VERMELHO, 6)

    def perde_vida(self):
        self._vidas -= 1
        self.pacman.linha, self.pacman.coluna = self.fases[self.numero_fase - 1]["posicao_pacman"]
        for fantasma in self.fantasmas:
            fantasma.resetar()
        self._ultima_pos_pacman = self.pacman.posicao()
        
        if self._vidas == 0:
            raise SemVidasError("O jogador perdeu todas as vidas!")

    def venceu(self):
        """True quando todos os pellets, super pellets e pellets de vida foram coletados."""
        return not self.pellets and not self.super_pellets and not self.pellets_vida