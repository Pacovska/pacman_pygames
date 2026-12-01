import pygame
from constantes import COR_AMARELO
from utilitario import eh_parede


class Pacman:
    """Representa o jogador. Guarda a posição e sabe se mover no labirinto"""
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna

    def posicao(self):
        return (self.linha, self.coluna)

    def desenhar(self, tela, tamanho_celula):
        centro_x = self.coluna * tamanho_celula + tamanho_celula // 2
        centro_y = self.linha * tamanho_celula + tamanho_celula // 2
        pygame.draw.circle(tela, COR_AMARELO, (centro_x, centro_y), tamanho_celula // 4)

    def mover(self, direcao, labirinto):
        delta = {
            "cima": (-1, 0),
            "baixo": (1, 0),
            "esquerda": (0, -1),
            "direita": (0, 1)
        }

        d_linha, d_coluna = delta[direcao]
        nova_linha = self.linha + d_linha
        nova_coluna = self.coluna + d_coluna

        if not eh_parede(labirinto, nova_linha, nova_coluna):
            self.linha = nova_linha
            self.coluna = nova_coluna
