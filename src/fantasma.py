import pygame

from constantes import COR_FANTASMA_ASSUSTADO


class Fantasma:
    def __init__(self, linha, coluna, cor):
        self.linha = linha
        self.coluna = coluna
        self.posicao_inicial = (linha, coluna)
        self.cor = cor
        self._direcoes = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def posicao(self):
        return (self.linha, self.coluna)

    def resetar(self):
        self.linha, self.coluna = self.posicao_inicial

    def mover(self, pacman, labirinto):
        raise NotImplementedError("Subclasse deve implementar mover()")

    def desenhar(self, tela, tamanho_celula, vulneravel=False):
        centro_x = self.coluna * tamanho_celula + tamanho_celula // 2
        centro_y = self.linha * tamanho_celula + tamanho_celula // 2
        cor = COR_FANTASMA_ASSUSTADO if vulneravel else self.cor
        pygame.draw.circle(tela, cor, (centro_x, centro_y), tamanho_celula // 4)
